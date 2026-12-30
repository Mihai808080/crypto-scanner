"""Colector Smart Money / Dumb Money pe Hyperliquid (brief docs/briefs/SMART-MONEY-collector.md).

Ce face, pe scurt:
1. Descarcă leaderboard-ul PUBLIC Hyperliquid (stats-data) și lista publică de vault-uri.
2. Clasifică portofelele în două tabere cu PRAGURILE NOASTRE (profit total + constanță):
   „smart" (câștigători constanți) și „dumb" (pierzători constanți). Vault-urile și
   market maker-ii (rulaj uriaș față de capital) sunt excluși din ambele.
3. La fiecare iterație citește pozițiile deschise ale taberelor (clearinghouseState,
   cont principal + subconturi) și publică:
     smartmoney/positioning.json — long/short în $ pe fiecare monedă, pe tabere
     smartmoney/traders.json     — clasamentul după profit
     smartmoney/positions.json   — pozițiile deschise ale fiecărui portofel clasificat
     smartmoney/moves.json       — mișcările mari (deschideri/închideri/măriri/reduceri)
     smartmoney/meta.json        — praguri, contoare, maturitatea istoricului
4. Trimite pe Telegram (botul scannerului) mișcările FOARTE mari, cu dedupe și plafon.

Sursa e exclusiv API-ul public Hyperliquid (api.hyperliquid.xyz/info + stats-data).
Nu se folosesc date sau API-uri ale altor site-uri.

Clasificarea e CONTEXT, nu semnal: studiul nostru din nov. 2026 (3000 de conturi,
2 ferestre) n-a găsit persistență a performanței pe Hyperliquid. Eticheta din aplicație
spune asta explicit.

Rulare:
  python smart_money.py                       # buclă (producție, GitHub Actions)
  RUN_ONCE=1 SM_PUBLISH=none SM_ALERTS=0 python smart_money.py   # o trecere uscată
Variabile: vezi CONFIG mai jos. Secretele (TG_TOKEN, TG_CHAT_ID) doar din env.
"""
import gzip
import json
import logging
import os
import subprocess
import sys
import threading
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import requests

log = logging.getLogger("smart_money")

INFO_URL = "https://api.hyperliquid.xyz/info"
LB_URL = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
VAULTS_URL = "https://stats-data.hyperliquid.xyz/Mainnet/vaults"

# ── Praguri (alese pe distribuția leaderboard-ului din 22 dec. 2026; motivele în brief) ──
SMART_MIN_PNL = 500_000        # profit total minim, $ — exclude norocul pe conturi mici
SMART_MIN_ROI = 0.20           # randament total minim (ROI-ul raportat de Hyperliquid)
SMART_MAX_GIVEBACK = 0.10      # luna curentă nu poate șterge >10% din profitul total
DUMB_MAX_PNL = -100_000        # pierdere totală minimă, $ (asimetric: pierzătorii își golesc contul)
DUMB_MAX_ROI = -0.30           # au pierdut cel puțin 30% din capital
ACTIVE_MIN_MONTH_VLM = 1_000_000   # activ = rulaj ≥ 1 mil. $ în ultima lună
MM_TURNOVER = 300              # rulaj lunar ≥ 300× capitalul = market maker / HFT → exclus
MM_ALLTIME_VLM = 5e10          # sau rulaj total ≥ 50 mld. $ → exclus
# Constanța din istoricul propriu (se aplică după ce colectorul are destule zile)
CONSIST_MIN_DAYS = 14          # sub atât, clasificarea e „provizorie"
CONSIST_WINDOW = 90            # zile de istoric luate în calcul
SMART_MIN_UP_SHARE = 0.50      # smart: cel puțin jumătate din zilele cu schimbare sunt pe plus
DUMB_MIN_DOWN_SHARE = 0.50     # dumb: cel puțin jumătate pe minus
# Mișcări
FEED_MIN_NTL = 250_000         # pragul pentru feed-ul din aplicație
FEED_MIN_REL = 0.10            # mărire/reducere: cel puțin 10% din poziția anterioară
TG_MIN_NTL_OPEN = 3_000_000    # Telegram: deschidere / închidere / întoarcere ≥ 3 mil. $
TG_MIN_NTL_RESIZE = 5_000_000  # Telegram: mărire / reducere ≥ 5 mil. $ ...
TG_MIN_REL_RESIZE = 0.25       # ... și ≥ 25% din poziția anterioară
TG_MAX_LINES = 8               # cel mult 8 mișcări într-un mesaj (cele mai mari), restul „și încă N"
TG_MIN_GAP_SEC = 30 * 60       # cel mult un mesaj la 30 min; între timp mișcările se adună
TG_PENDING_MAX_SEC = 90 * 60   # o mișcare care n-a apucat să plece în 90 min se renunță
TG_DEDUPE_SEC = 3 * 3600       # aceeași mișcare (portofel+monedă+tip) nu se repetă 3h
MOVES_KEEP_SEC = 48 * 3600
MOVES_MAX = 600

SUB_CHECK_SEC = 24 * 3600      # subconturile unui portofel se reverifică o dată pe zi
SUB_PER_ITER = 120             # cel mult atâtea căutări de subconturi pe iterație (greutate 20 fiecare)
LB_REFRESH_SEC = 6 * 3600      # leaderboard-ul se reîmprospătează la 6h
WEIGHT_PER_MIN = 900           # sub limita Hyperliquid de 1200/min/IP, cu marjă
WORKERS = 6                    # citiri în paralel (latența ~0,3s/cerere ar face 1100 portofele în 6 min)

CONFIG = {
    "dir": os.environ.get("SM_DIR", "sm_data"),
    "publish": os.environ.get("SM_PUBLISH", "git"),       # git | none
    "alerts": os.environ.get("SM_ALERTS", "1") == "1",
    "run_once": os.environ.get("RUN_ONCE", "") == "1",
    "interval": int(os.environ.get("SM_LOOP_INTERVAL_SEC", "600")),
    "max_runtime": int(os.environ.get("SM_MAX_RUNTIME_SEC", "20700")),
    "test_ping": os.environ.get("SM_TEST_PING", "") in ("1", "true"),
    "branch": os.environ.get("SM_BRANCH", "smartmoney-data"),
}
TG_TOKEN = os.environ.get("TG_TOKEN", "")
# Alertele lane-uri + Smart Money merg în grupul Telegram „Crypto Intel"
# (decizia lui Mihai, 2026-12-28): TG_GROUP_CHAT_ID are prioritate;
# fallback TG_CHAT_ID. Alarmele personale de preț sunt separate (Netlify).
TG_CHAT_ID = os.environ.get("TG_GROUP_CHAT_ID", "") or os.environ.get("TG_CHAT_ID", "")

S = requests.Session()
S.headers["User-Agent"] = "crypto-scanner-smart-money/1.0"


# ═══ HTTP cu limitare de greutate ═══════════════════════════════════════
class Limiter:
    """Fereastră glisantă de 60s pe greutatea cererilor (regula Hyperliquid)."""

    def __init__(self, per_min=WEIGHT_PER_MIN, clock=time.monotonic, sleep=time.sleep):
        self.per_min, self.clock, self.sleep = per_min, clock, sleep
        self.q = deque()
        self.lock = threading.Lock()  # citirile rulează pe mai multe fire

    def take(self, w):
        while True:
            with self.lock:
                now = self.clock()
                while self.q and now - self.q[0][0] >= 60:
                    self.q.popleft()
                used = sum(x[1] for x in self.q)
                if used + w <= self.per_min:
                    self.q.append((now, w))
                    return
                wait = max(0.05, 60 - (now - self.q[0][0]))
            self.sleep(wait)


LIM = Limiter()
# greutățile documentate de Hyperliquid: clearinghouseState = 2, restul info = 20
WEIGHTS = {"clearinghouseState": 2}


FAIL = object()  # cerere eșuată — diferit de un răspuns `null` valid (ex. fără subconturi)


def info(body, tries=5):
    """Răspunsul JSON (poate fi None = `null` valid) sau FAIL după reîncercări."""
    LIM.take(WEIGHTS.get(body.get("type"), 20))
    for i in range(tries):
        try:
            r = S.post(INFO_URL, json=body, timeout=20)
            if r.status_code == 429:
                time.sleep(5 * (i + 1))
                continue
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            log.warning("info %s: %s", body.get("type"), e)
            time.sleep(2 * (i + 1))
    return FAIL


def get_json(url):
    for i in range(3):
        try:
            r = S.get(url, timeout=120)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            log.warning("GET %s: %s", url, e)
            time.sleep(5 * (i + 1))
    return None


# ═══ Clasificare ═══════════════════════════════════════════════════════
def windows(row):
    """windowPerformances → {day/week/month/allTime: {pnl, roi, vlm}} ca float."""
    out = {}
    for k, v in row.get("windowPerformances", []):
        out[k] = {kk: float(vv or 0) for kk, vv in v.items()}
    for k in ("day", "week", "month", "allTime"):
        out.setdefault(k, {"pnl": 0.0, "roi": 0.0, "vlm": 0.0})
    return out


def clean_name(n):
    """Numele public din leaderboard, fără adrese de e-mail / linkuri (pot fi date personale)."""
    if not n:
        return None
    n = str(n).strip()
    low = n.lower()
    if "@" in n or "http" in low or "www." in low or "t.me" in low or ".com" in low:
        return None
    return n[:24] or None


def consistency(series, window=CONSIST_WINDOW):
    """Din istoricul propriu [[ziua, profit_total], ...] (sortat): ponderea zilelor
    pe plus / pe minus printre zilele cu schimbare, și schimbarea pe fereastră.
    Întoarce None dacă sunt prea puține zile."""
    pts = series[-(window + 1):]
    if len(pts) < CONSIST_MIN_DAYS + 1:
        return None
    up = down = 0
    for (d0, p0), (d1, p1) in zip(pts, pts[1:]):
        if p1 > p0:
            up += 1
        elif p1 < p0:
            down += 1
    ch = up + down
    return {
        "days": len(pts) - 1,
        "up": up / ch if ch else 0.0,
        "down": down / ch if ch else 0.0,
        "change": pts[-1][1] - pts[0][1],
    }


def classify_row(row, vaults, hist):
    """Întoarce (tabăra, motiv) — tabăra ∈ {"s", "d", None}. Motivul e pentru jurnal/teste."""
    a = row["ethAddress"].lower()
    if a in vaults:
        return None, "vault"
    acct = float(row.get("accountValue") or 0)
    w = windows(row)
    at, m = w["allTime"], w["month"]
    if m["vlm"] >= MM_TURNOVER * max(acct, 1_000) or at["vlm"] >= MM_ALLTIME_VLM:
        return None, "market_maker"
    if m["vlm"] < ACTIVE_MIN_MONTH_VLM:
        return None, "inactiv"
    c = consistency(hist.get(a, []))
    if (at["pnl"] >= SMART_MIN_PNL and at["roi"] >= SMART_MIN_ROI
            and m["pnl"] >= -SMART_MAX_GIVEBACK * at["pnl"]):
        if c and not (c["up"] >= SMART_MIN_UP_SHARE and c["change"] >= 0):
            return None, "smart_neconstant"
        return "s", "smart"
    if at["pnl"] <= DUMB_MAX_PNL and at["roi"] <= DUMB_MAX_ROI and m["pnl"] <= 0:
        if c and not (c["down"] >= DUMB_MIN_DOWN_SHARE and c["change"] <= 0):
            return None, "dumb_neconstant"
        return "d", "dumb"
    return None, "neutru"


def classify(rows, vaults, hist):
    """{adresă: info} pentru portofelele clasificate + contoare de excludere."""
    out, counts = {}, {}
    for row in rows:
        camp, why = classify_row(row, vaults, hist)
        counts[why] = counts.get(why, 0) + 1
        if not camp:
            continue
        a = row["ethAddress"].lower()
        w = windows(row)
        out[a] = {
            "c": camp,
            "n": clean_name(row.get("displayName")),
            "acct": float(row.get("accountValue") or 0),
            "pnl": w["allTime"]["pnl"], "roi": w["allTime"]["roi"],
            "m": w["month"]["pnl"], "w": w["week"]["pnl"], "d": w["day"]["pnl"],
            "vlm": w["month"]["vlm"],
            "prov": consistency(hist.get(a, [])) is None,
        }
    return out, counts


def update_hist(hist, rows, day, keep_days=CONSIST_WINDOW + 30, min_abs=50_000):
    """Adaugă snapshot-ul zilnic al profitului total (o dată pe zi UTC) pentru
    portofelele relevante (|profit| ≥ 50 mii $). Valori rotunjite la dolar."""
    for row in rows:
        p = windows(row)["allTime"]["pnl"]
        a = row["ethAddress"].lower()
        if abs(p) < min_abs and a not in hist:
            continue
        s = hist.setdefault(a, [])
        if s and s[-1][0] == day:
            s[-1][1] = round(p)
        else:
            s.append([day, round(p)])
        del s[:-keep_days]
    return hist


# ═══ Poziții ═══════════════════════════════════════════════════════════
def parse_positions(state):
    """clearinghouseState → {monedă: {szi, entry, lev, upnl, liq, ntl, mpx}}."""
    out = {}
    for ap in (state or {}).get("assetPositions", []) or []:
        p = ap.get("position") or {}
        szi = float(p.get("szi") or 0)
        if not szi:
            continue
        ntl = abs(float(p.get("positionValue") or 0))
        out[p["coin"]] = {
            "szi": szi,
            "entry": float(p.get("entryPx") or 0),
            "lev": (p.get("leverage") or {}).get("value"),
            "upnl": float(p.get("unrealizedPnl") or 0),
            "liq": float(p["liquidationPx"]) if p.get("liquidationPx") else None,
            "ntl": ntl,
            "mpx": ntl / abs(szi) if szi else 0.0,
        }
    return out


def merge_positions(parts):
    """Adună pozițiile din contul principal și subconturi pe aceeași monedă.
    Intrarea = medie ponderată pe mărime; lichidarea/levierul = ale componentei celei mai mari."""
    out = {}
    for pos in parts:
        for coin, p in pos.items():
            if coin not in out:
                out[coin] = dict(p)
                out[coin]["_big"] = abs(p["szi"])
                continue
            o = out[coin]
            tot = o["szi"] + p["szi"]
            if (o["szi"] > 0) == (p["szi"] > 0) and tot:
                o["entry"] = (o["entry"] * abs(o["szi"]) + p["entry"] * abs(p["szi"])) / abs(tot)
            if abs(p["szi"]) > o["_big"]:
                o["liq"], o["lev"], o["_big"] = p["liq"], p["lev"], abs(p["szi"])
            o["szi"] = tot
            o["upnl"] += p["upnl"]
            o["mpx"] = o["mpx"] or p["mpx"]
            o["ntl"] = abs(tot) * o["mpx"]
    for coin in list(out):
        out[coin].pop("_big", None)
        if not out[coin]["szi"]:
            del out[coin]
    return out


def account_positions(addr, subs):
    """Pozițiile portofelului (principal + subconturi active). None = citire eșuată
    (atunci NU se calculează mișcări pentru el — altfel am raporta închideri false)."""
    parts = []
    st = info({"type": "clearinghouseState", "user": addr})
    if st is FAIL or not isinstance(st, dict):
        return None, 0.0
    parts.append(parse_positions(st))
    master_acct = float((st.get("marginSummary") or {}).get("accountValue") or 0)
    for sub in subs:
        s2 = info({"type": "clearinghouseState", "user": sub})
        if s2 is FAIL or not isinstance(s2, dict):
            return None, master_acct
        parts.append(parse_positions(s2))
    return merge_positions(parts), master_acct


def discover_subs(addr):
    """Subconturile cu bani ale unui portofel (o cerere subAccounts)."""
    r = info({"type": "subAccounts", "user": addr})
    if r is FAIL:
        return None
    subs = []
    for s in r or []:
        cs = s.get("clearinghouseState") or {}
        av = float((cs.get("marginSummary") or {}).get("accountValue") or 0)
        if av >= 1_000 or cs.get("assetPositions"):
            subs.append(s["subAccountUser"].lower())
    return subs


def aggregate(traders, positions):
    """Long/short în $ pe monedă și tabără: {coin: {s: [L, S, nL, nS], d: [...]}}."""
    agg = {}
    for a, pos in positions.items():
        t = traders.get(a)
        if not t:
            continue
        for coin, p in pos.items():
            row = agg.setdefault(coin, {"s": [0.0, 0.0, 0, 0], "d": [0.0, 0.0, 0, 0]})[t["c"]]
            if p["szi"] > 0:
                row[0] += p["ntl"]
                row[2] += 1
            else:
                row[1] += p["ntl"]
                row[3] += 1
    for coin in agg:
        for k in ("s", "d"):
            agg[coin][k][0] = round(agg[coin][k][0])
            agg[coin][k][1] = round(agg[coin][k][1])
    return agg


# ═══ Mișcări ═══════════════════════════════════════════════════════════
def comparable(ok, fresh):
    """Portofelele la care diferența față de citirea anterioară e o mișcare reală.
    Când i-am găsit (sau pierdut) subconturi chiar acum, pozițiile subconturilor ar apărea
    fals ca deschideri / închideri — le comparăm abia de la iterația următoare."""
    return [a for a in ok if a not in fresh]


def diff_moves(prev, cur, traders, now_ms, ok_addrs):
    """Compară pozițiile între două iterații. Doar portofelele citite cu succes
    în AMBELE iterații. Notionalul mișcării = |Δmărime| × prețul mark curent."""
    moves = []
    for a in ok_addrs:
        if a not in prev or a not in traders:
            continue
        p0, p1 = prev[a], cur.get(a, {})
        for coin in set(p0) | set(p1):
            s0 = p0.get(coin, {}).get("szi", 0.0)
            s1 = p1.get(coin, {}).get("szi", 0.0)
            if s0 == s1:
                continue
            px = (p1.get(coin) or p0.get(coin))["mpx"]
            if s0 == 0:
                kind, d = "open", abs(s1)
            elif s1 == 0:
                kind, d = "close", abs(s0)
            elif (s0 > 0) != (s1 > 0):
                kind, d = "flip", abs(s1)
            elif abs(s1) > abs(s0):
                kind, d = "inc", abs(s1) - abs(s0)
            else:
                kind, d = "dec", abs(s0) - abs(s1)
            ntl = d * px
            rel = abs(s1 - s0) / abs(s0) if s0 else 1.0
            if ntl < FEED_MIN_NTL or (kind in ("inc", "dec") and rel < FEED_MIN_REL):
                continue
            t = traders[a]
            side = "L" if (s1 if s1 else s0) > 0 else "S"
            moves.append({
                "t": now_ms, "a": a, "c": t["c"], "n": t["n"], "pnl": round(t["pnl"]),
                "coin": coin, "k": kind, "side": side,
                "s0": s0, "s1": s1, "ntl": round(ntl), "px": px,
                "rel": round(rel, 3),
            })
    moves.sort(key=lambda m: -m["ntl"])
    return moves


def alert_worthy(m):
    if m["k"] in ("open", "close", "flip"):
        return m["ntl"] >= TG_MIN_NTL_OPEN
    return m["ntl"] >= TG_MIN_NTL_RESIZE and m["rel"] >= TG_MIN_REL_RESIZE


def pick_alerts(moves, alerted, now_s):
    """Mișcările care pleacă pe Telegram: peste prag, fără dubluri în 3h, max 8
    (cele mai mari); al doilea rezultat = câte au mai rămas peste prag."""
    out, seen = [], set()
    for m in sorted(moves, key=lambda x: -x["ntl"]):
        if not alert_worthy(m):
            continue
        key = f'{m["a"]}|{m["coin"]}|{m["k"]}'
        if key in seen or (key in alerted and now_s - alerted[key] < TG_DEDUPE_SEC):
            continue
        seen.add(key)
        out.append((key, m))
    return out[:TG_MAX_LINES], max(0, len(out) - TG_MAX_LINES)


def alert_step(pending, new_moves, alerted, last_sent, now_s):
    """Coada de alerte: adaugă mișcările noi peste prag, aruncă ce e mai vechi de 90 min
    și decide dacă pleacă un mesaj acum (cel mult unul la 30 min).
    Întoarce (pending_actualizat, de_trimis, rest)."""
    pending = [m for m in pending if now_s - m["t"] / 1000 < TG_PENDING_MAX_SEC]
    pending += [m for m in new_moves if alert_worthy(m)]
    if not pending or now_s - last_sent < TG_MIN_GAP_SEC:
        return pending, [], 0
    picked, extra = pick_alerts(pending, alerted, now_s)
    return pending, picked, extra


def fmt_usd(x):
    x = abs(x)
    if x >= 1e9:
        s = f"${x / 1e9:.2f} mld."
    elif x >= 1e6:
        s = f"${x / 1e6:.1f} mil."
    else:
        s = f"${x / 1e3:.0f} mii"
    return s.replace(".", ",", 1) if "." in s[:-1] else s  # virgulă zecimală (română)


KIND_TXT = {"open": "deschide", "close": "închide", "flip": "întoarce pe",
            "inc": "mărește", "dec": "reduce"}


def build_message(picked, extra, hist_days):
    lines = ["🧠 <b>Smart / Dumb Money — mișcări mari pe Hyperliquid</b>"]
    for _, m in picked:
        camp = "🟢 SMART" if m["c"] == "s" else "🔴 DUMB"
        side = "LONG" if m["side"] == "L" else "SHORT"
        who = m["n"] or (m["a"][:6] + "…" + m["a"][-4:])
        pnl = ("+" if m["pnl"] >= 0 else "−") + fmt_usd(m["pnl"])
        lines.append(f'{camp} · {KIND_TXT[m["k"]]} {side} <b>{m["coin"]}</b> {fmt_usd(m["ntl"])} '
                     f'· {who} (profit total {pnl})')
    if extra:
        lines.append(f"…și încă {extra} mișcări peste prag (vezi aplicația, Smart Money).")
    zile = "1 zi" if hist_days == 1 else f"{hist_days} zile"
    mat = (f"{zile} de istoric propriu" if hist_days >= CONSIST_MIN_DAYS
           else f"Clasificare provizorie — {zile} de istoric propriu din {CONSIST_MIN_DAYS}")
    lines.append(f"<i>Context, nu semnal. {mat}.</i>")
    return "\n".join(lines)


def send_telegram(text):
    """Același tipar ca scanner.py: True doar dacă Telegram confirmă; o reîncercare."""
    if not TG_TOKEN or not TG_CHAT_ID:
        log.warning("Telegram nu este configurat (TG_TOKEN / TG_CHAT_ID lipsesc)")
        return False
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    for attempt in range(2):
        try:
            r = requests.post(url, json={"chat_id": TG_CHAT_ID, "text": text, "parse_mode": "HTML",
                                         "disable_web_page_preview": True}, timeout=10)
            data = r.json()
            if data.get("ok"):
                # urmă de livrare (30 dec. 2026): doar message_id, fără token/chat/text
                log.info("Telegram: mesaj livrat (message_id=%s)", (data.get("result") or {}).get("message_id"))
                return True
            log.error("Telegram a refuzat mesajul (cod %s)", r.status_code)
        except Exception as e:  # noqa: BLE001
            log.error("Telegram: %s", type(e).__name__)
        if attempt == 0:
            time.sleep(2)
    return False


# ═══ Stare + publicare ═════════════════════════════════════════════════
def p_(*parts):
    return os.path.join(CONFIG["dir"], *parts)


def load_state():
    st = {"hist": {}, "prev": {}, "alerted": {}, "subs": {}, "moves": [], "lb_at": 0,
          "pending": [], "last_sent": 0}
    try:
        with gzip.open(p_("state", "pnl_hist.json.gz"), "rt", encoding="utf-8") as f:
            st["hist"] = json.load(f)
    except (OSError, ValueError):
        pass
    for k, fn in (("prev", "prev_pos.json"), ("alerted", "alerted.json"), ("subs", "subs.json")):
        try:
            with open(p_("state", fn), encoding="utf-8") as f:
                st[k] = json.load(f)
        except (OSError, ValueError):
            pass
    try:
        with open(p_("state", "tg_queue.json"), encoding="utf-8") as f:
            q = json.load(f)
            st["pending"], st["last_sent"] = q.get("pending", []), q.get("last_sent", 0)
    except (OSError, ValueError):
        pass
    try:
        with open(p_("smartmoney", "moves.json"), encoding="utf-8") as f:
            st["moves"] = json.load(f).get("moves", [])
    except (OSError, ValueError):
        pass
    return st


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, separators=(",", ":"), ensure_ascii=False)
    for i in range(10):  # pe Windows înlocuirea eșuează cât timp altcineva citește fișierul
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if i == 9:
                raise
            time.sleep(0.2)


def save_state(st):
    os.makedirs(p_("state"), exist_ok=True)
    with gzip.open(p_("state", "pnl_hist.json.gz"), "wt", encoding="utf-8") as f:
        json.dump(st["hist"], f, separators=(",", ":"))
    write_json(p_("state", "prev_pos.json"), st["prev"])
    write_json(p_("state", "alerted.json"), st["alerted"])
    write_json(p_("state", "subs.json"), st["subs"])
    write_json(p_("state", "tg_queue.json"), {"pending": st.get("pending", []), "last_sent": st.get("last_sent", 0)})


def publish_git(n):
    """Un singur commit (orfan) pe branch-ul de date, împins cu --force: istoricul
    branch-ului nu crește la fiecare iterație. Branch-ul main nu se atinge."""
    d = CONFIG["dir"]
    try:
        run = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True)  # noqa: E731
        run("checkout", "-q", "--orphan", f"_sm_{n}_{int(time.time())}")
        run("add", "-A")
        run("-c", "user.name=smart-money-bot", "-c", "user.email=actions@users.noreply.github.com",
            "commit", "-q", "-m", f"date smart money {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
        run("push", "-q", "-f", "origin", f"HEAD:refs/heads/{CONFIG['branch']}")
        return True
    except subprocess.CalledProcessError as e:
        log.error("publicare git eșuată: %s", (e.stderr or b"").decode("utf-8", "replace")[-300:])
        return False


# ═══ O iterație ════════════════════════════════════════════════════════
def iteration(st, n):
    now_s = time.time()
    now_ms = int(now_s * 1000)
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if now_s - st.get("lb_at", 0) >= LB_REFRESH_SEC or not st.get("rows"):
        lb = get_json(LB_URL)
        vl = get_json(VAULTS_URL)
        if lb and vl is not None:
            st["rows"] = lb.get("leaderboardRows", [])
            st["vaults"] = {v["summary"]["vaultAddress"].lower() for v in vl if v.get("summary")}
            st["lb_at"] = now_s
            update_hist(st["hist"], st["rows"], day)
            log.info("leaderboard: %d rânduri, %d vault-uri", len(st["rows"]), len(st["vaults"]))
        elif not st.get("rows"):
            log.error("leaderboard indisponibil — iterația se sare")
            return False
    traders, counts = classify(st["rows"], st["vaults"], st["hist"])
    rows_by = {r["ethAddress"].lower(): r for r in st["rows"]}

    cur, ok, subs_used, want = {}, [], {}, []
    t_read = time.time()

    def read(a):
        sub = st["subs"].get(a)
        return a, sub, *account_positions(a, sub["s"] if sub else [])

    with ThreadPoolExecutor(WORKERS) as ex:
        results = list(ex.map(read, list(traders)))
    for a, sub, pos, master_acct in results:
        subs = sub["s"] if sub else []
        if pos is None:
            continue
        cur[a] = pos
        ok.append(a)
        if subs:
            subs_used[a] = subs
        # leaderboard-ul adună subconturile (și soldurile spot/vault): dacă vede mult mai
        # mulți bani decât contul principal, căutăm subconturile (o dată pe zi pe portofel)
        gap = float(rows_by[a].get("accountValue") or 0) - (master_acct * 1.2 + 10_000)
        if not sub or now_s - sub["t"] >= SUB_CHECK_SEC:
            if gap > 0:
                want.append((gap, a))
            else:
                st["subs"][a] = {"s": [], "t": now_s}
    # căutarea de subconturi e grea → max SUB_PER_ITER pe iterație, întâi diferențele mari
    want.sort(reverse=True)
    fresh = set()  # portofele cu lista de subconturi schimbată acum
    for _, a in want[:SUB_PER_ITER]:
        found = discover_subs(a)
        if found is None:
            continue
        old = st["subs"].get(a, {}).get("s", [])
        st["subs"][a] = {"s": found, "t": now_s}
        if found != old:
            fresh.add(a)
            pos, _ = account_positions(a, found)
            if pos is None:
                ok.remove(a)  # citire parțială → fără mișcări pentru el în iterația asta
                cur.pop(a, None)
                continue
            cur[a] = pos
            if found:
                subs_used[a] = found
            else:
                subs_used.pop(a, None)
    log.info("poziții citite: %d/%d în %.0fs; subconturi căutate: %d (rămase %d)",
             len(ok), len(traders), time.time() - t_read, min(len(want), SUB_PER_ITER),
             max(0, len(want) - SUB_PER_ITER))

    moves = diff_moves(st["prev"], cur, traders, now_ms, comparable(ok, fresh))
    # pozițiile portofelelor necitite acum rămân cele vechi (nu le „închidem" fals)
    for a, pos in st["prev"].items():
        if a in traders and a not in cur:
            cur[a] = pos
    st["prev"] = cur

    keep_after = now_ms - MOVES_KEEP_SEC * 1000
    st["moves"] = (moves + [m for m in st["moves"] if m["t"] >= keep_after])[:MOVES_MAX]

    hist_days = max((len(s) for s in st["hist"].values()), default=0)
    if CONFIG["alerts"]:
        st["pending"], picked, extra = alert_step(st.get("pending", []), moves, st["alerted"],
                                                  st.get("last_sent", 0), now_s)
        if picked and send_telegram(build_message(picked, extra, hist_days)):
            for key, _ in picked:
                st["alerted"][key] = now_s
            st["last_sent"] = now_s
            st["pending"] = []  # ce n-a încăput a fost rezumat în „și încă N"
    st["alerted"] = {k: v for k, v in st["alerted"].items() if now_s - v < TG_DEDUPE_SEC}

    agg = aggregate(traders, cur)
    n_s = sum(1 for t in traders.values() if t["c"] == "s")
    meta = {
        "v": 1, "updated": now_ms, "leaderboardAt": int(st["lb_at"] * 1000),
        "historyDays": hist_days, "matureDays": CONSIST_MIN_DAYS,
        "counts": {"smart": n_s, "dumb": len(traders) - n_s, "read": len(ok),
                   "excluded": {k: v for k, v in counts.items() if k not in ("smart", "dumb")}},
        "thresholds": {
            "smart": {"minPnl": SMART_MIN_PNL, "minRoi": SMART_MIN_ROI, "maxGiveback": SMART_MAX_GIVEBACK},
            "dumb": {"maxPnl": DUMB_MAX_PNL, "maxRoi": DUMB_MAX_ROI},
            "activeMonthVlm": ACTIVE_MIN_MONTH_VLM, "mmTurnover": MM_TURNOVER,
            "consistency": {"minDays": CONSIST_MIN_DAYS, "window": CONSIST_WINDOW},
            "feedMinNtl": FEED_MIN_NTL, "tgMinOpen": TG_MIN_NTL_OPEN, "tgMinResize": TG_MIN_NTL_RESIZE,
            "tgMinGapMin": TG_MIN_GAP_SEC // 60,
        },
        "intervalSec": CONFIG["interval"],
    }
    tr_out = []
    for a, t in traders.items():
        pos = cur.get(a, {})
        tr_out.append([a, t["n"], t["c"], round(t["pnl"]), round(t["roi"], 4), round(t["m"]),
                       round(t["w"]), round(t["d"]), round(t["acct"]), len(pos),
                       round(sum(p["ntl"] for p in pos.values())), 1 if t["prov"] else 0])
    tr_out.sort(key=lambda r: -r[3])
    pos_out = {a: {"p": [[c, p["szi"], round(p["entry"], 6), p["lev"], round(p["upnl"]),
                          p["liq"], round(p["ntl"])] for c, p in sorted(pos.items(), key=lambda kv: -kv[1]["ntl"])],
                   **({"x": subs_used[a]} if a in subs_used else {})}
               for a, pos in cur.items() if a in traders and pos}

    write_json(p_("smartmoney", "meta.json"), meta)
    write_json(p_("smartmoney", "positioning.json"), {"updated": now_ms, "coins": agg})
    write_json(p_("smartmoney", "traders.json"),
               {"updated": now_ms, "cols": ["a", "n", "c", "pnl", "roi", "m", "w", "d", "acct", "np", "ntl", "prov"],
                "rows": tr_out})
    write_json(p_("smartmoney", "positions.json"),
               {"updated": now_ms, "cols": ["coin", "szi", "entry", "lev", "upnl", "liq", "ntl"], "w": pos_out})
    write_json(p_("smartmoney", "moves.json"), {"updated": now_ms, "moves": st["moves"]})
    save_state(st)
    log.info("iterația %d: %d smart, %d dumb, %d citite, %d mișcări, %d monede",
             n, n_s, len(traders) - n_s, len(ok), len(moves), len(agg))
    if CONFIG["publish"] == "git":
        publish_git(n)
    return True


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if CONFIG["test_ping"]:
        ok = send_telegram("🧠 Smart / Dumb Money: test de conexiune de la colector.")
        log.info("test Telegram: %s", "OK" if ok else "EȘUAT")
        return 0
    # Alarme de preț Crypto Intel → Telegram: fir separat, verificare la
    # minut, fără a încetini iterațiile colectorului (vezi price_alerts.py).
    # Pornește doar dacă ALERTS_KEY e în mediul jobului.
    try:
        import price_alerts
        price_alerts.start_background(send_telegram)
    except Exception:  # noqa: BLE001 — colectorul nu cade din cauza alarmelor
        log.exception("verificatorul de alarme nu a pornit")
    st = load_state()
    start = time.time()
    n = 0
    while True:
        t0 = time.time()
        try:
            iteration(st, n)
        except Exception:  # noqa: BLE001 — bucla de producție nu trebuie să moară la o eroare
            log.exception("iterația %d a eșuat", n)
        n += 1
        if CONFIG["run_once"] or time.time() - start + CONFIG["interval"] > CONFIG["max_runtime"]:
            break
        time.sleep(max(5, CONFIG["interval"] - (time.time() - t0)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
