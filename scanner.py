"""
Confluence Engine — Background Scanner
═══════════════════════════════════════
Rulează non-stop, scanează watchlist.txt la fiecare 5 minute,
calculează Confluence Score (aceeași logică ca dashboard-ul HTML)
și trimite alerte pe Telegram pentru monedele cu CS >= prag.

Nu necesită telefonul sau dashboard-ul deschis — rulează pe server.
"""

import os
import time
import json
import math
import logging
from datetime import datetime, timezone
import requests

from fmt import fmt_price  # zecimale adaptate la mărimea prețului (vezi fmt.py)
import sfp  # Playbook 1: Sweep & Reclaim — alerte SETUP (execuție discreționară)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
log = logging.getLogger("confluence")

# ─────────────────────────────────────────────
# CONFIG — citit din variabile de mediu (Railway Settings → Variables)
# ─────────────────────────────────────────────
TG_TOKEN = os.environ.get("TG_TOKEN", "")
# Alertele lane-uri + Smart Money merg în grupul Telegram „Crypto Intel"
# (decizia lui Mihai, 2026-12-28): TG_GROUP_CHAT_ID are prioritate;
# fallback TG_CHAT_ID. Alarmele personale de preț sunt separate (Netlify).
TG_CHAT_ID = os.environ.get("TG_GROUP_CHAT_ID", "") or os.environ.get("TG_CHAT_ID", "")
MIN_SCORE = int(os.environ.get("MIN_SCORE", "80"))  # prag pe scara nouă post-Markov (7a)
# Timeframe de EXECUȚIE. Implicit 4h: costul per trade e 0.03 R vs 0.16 R pe 15m,
# singura schimbare cu efect măsurat asupra rentabilității. 15m rămâne opțiune
# (EXEC_TF=15m), dar NU e testat-profitabil. Contextul (EMA) rămâne 1h + 4h.
EXEC_TF = os.environ.get("EXEC_TF", "4h")
# Costuri de execuție, pentru ajustarea scorului la costul real al monedei (7c).
FEE_PER_SIDE = float(os.environ.get("FEE_PER_SIDE", "0.0005"))
SCAN_INTERVAL_SEC = int(os.environ.get("SCAN_INTERVAL_SEC", "300"))  # 5 min
WATCHLIST_FILE = os.environ.get("WATCHLIST_FILE", "watchlist.txt")
# SFP doar pe perechile cu edge demonstrat în backtest (DOGE clar, SOL marginal).
# NU adăuga BTC — backtestul a arătat expectancy negativ acolo.
SFP_SYMBOLS = [
    s.strip().upper()
    for s in os.environ.get("SFP_SYMBOLS", "DOGEUSDT,SOLUSDT").split(",")
    if s.strip()
]
# Alertele SFP (Playbook 1) sunt OPRITE implicit din 14 decembrie 2026:
# backtestul PB1X (12 simboluri x 36 luni, costuri complete) a contrazis
# validarea originala (DOGE -0,484R vs +0,29R) - decizia lui Mihai.
# Jurnalul PB1 din v2 e oprit implicit din 27 decembrie 2026 (V2_PB1,
# decizia lui Mihai, dupa PB1X); istoricul ramane, randurile deschise se
# rezolva silentios. Reactivare alerte: SFP_ALERTS=1 (doar la decizia lui).
SFP_ALERTS = os.environ.get("SFP_ALERTS", "0") == "1"
# RUN_ONCE=1 → o singură trecere apoi ieși (pentru cron / GitHub Actions).
# Gol/0 → bucla clasică while-True (pentru rulare pe server always-on / local).
RUN_ONCE = os.environ.get("RUN_ONCE", "") == "1"
# Alerte de preț definite de user din UI, stocate în Netlify Blobs.
# ALERTS_URL = https://<site>.netlify.app/api/alerts ; ALERTS_KEY = CI_ALERT_KEY.
# Goale → funcția e sărită (nimic nu se strică dacă nu sunt setate).
ALERTS_URL = os.environ.get("ALERTS_URL", "")
ALERTS_KEY = os.environ.get("ALERTS_KEY", "")
# Watchlist din cloud (Netlify Blobs) — listă de {sym, cat, strat} scrisă din UI.
# Gol → fallback la watchlist.txt (toate pe strategia 'conf').
WATCHLIST_URL = os.environ.get("WATCHLIST_URL", "")
# Jurnal de semnale (forward test) — https://<site>.netlify.app/api/signals.
# Gol → scanul de univers nu logheaza nimic (dar tot ruleaza).
SIGNALS_URL = os.environ.get("SIGNALS_URL", "")
# Cate monede intra in universul scanat pentru forward test (0 = dezactivat).
# 200 nu e ales estetic: la ~4.5 semnale/zi, ~400 de tranzactii (minimul ca sa
# distingi edge de zgomot) se aduna in ~3 luni. Pe 4 monede ar dura ~12 ani.
UNIVERSE_SIZE = int(os.environ.get("UNIVERSE_SIZE", "200"))
# Pragul de LOGARE, separat de cel de alertare (MIN_SCORE). Deliberat mai jos:
# logam si semnale mediocre ca sa putem testa daca scorul SEPARA in general
# (un 85 chiar bate un 62?). Daca nu separa, niciun prag nu conteaza — si asta
# e mai important de aflat decat "bucket-ul de 80+ bate null-ul?".
# Ales INAINTE de a vedea orice rezultat; nu se modifica dupa.
LOG_MIN_SCORE = int(os.environ.get("LOG_MIN_SCORE", "60"))
# Cate semnale se trimit pe Telegram per bara. Jurnalul le primeste pe TOATE;
# limita e doar ca o bara aglomerata sa nu trimita 10 mesaje deodata.
TG_MAX_PER_BAR = int(os.environ.get("TG_MAX_PER_BAR", "3"))
# Prag de scor pentru alertele Liquidity Sweep 4h. Fără el, orice sweep
# confirmat (inclusiv unul slab, doar evenimentul de 40p) alerta la fel ca
# unul complet — alertele slabe diluau atenția pentru cele bune.
SWEEP_MIN_SCORE = int(os.environ.get("SWEEP_MIN_SCORE", "65"))
# Fișier de stare persistat între rulări (anti-spam). Pe GitHub Actions e
# restaurat/salvat prin actions/cache; local e doar un fișier lângă scanner.
STATE_FILE = os.environ.get("STATE_FILE", "scan_state.json")
# P1a: calendar de știri pentru blackout-ul de alerte (Forex Factory săptămânal,
# verificat live 200). Doar alertele Telegram sunt suprimate în fereastră —
# jurnalul și resolverul merg normal (măsurarea rămâne oarbă și completă).
NEWS_CALENDAR_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"


def _env_float(name, default):
    """Float din mediu, tolerant la valori invalide (cade pe implicit)."""
    try:
        return float(os.environ.get(name, default))
    except (TypeError, ValueError):
        return float(default)

# Sursa de date. ATENȚIE: fapi.binance.com ȘI api.binance.com răspund cu
# 451 (Unavailable For Legal Reasons) de pe runnerele GitHub Actions — de aceea
# scannerul din cloud nu trimitea nimic. data-api.binance.vision e mirror-ul
# public de date Binance (spot) și e accesibil de acolo; are aceeași formă de
# răspuns (inclusiv taker-buy volume la index 9, deci CVD-ul rămâne real).
BINANCE_BASE = os.environ.get("BINANCE_BASE", "https://data-api.binance.vision/api/v3")
# Fallback pentru monedele care nu există pe spot Binance (perp-only: HYPE,
# ASTER, 1000BONK, MOCA, POPCAT etc.) — futures MEXC, accesibil din Actions.
MEXC_BASE = "https://contract.mexc.com/api/v1/contract"
MEXC_SPOT_BASE = "https://api.mexc.com/api/v3"
_src = {}  # symbol -> "binance" | "mexc_spot" | "mexc_fut" (rezolvat o singură dată)
_MEXC_IV = {
    "1m": "Min1", "5m": "Min5", "15m": "Min15", "30m": "Min30",
    "1h": "Min60", "4h": "Hour4", "8h": "Hour8", "1d": "Day1",
}
_IV_SEC = {"1m": 60, "5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "4h": 14400, "8h": 28800, "1d": 86400}
# Oprire curată înainte de limita de 6h a unui job GitHub Actions (0 = fără limită).
MAX_RUNTIME_SEC = int(os.environ.get("MAX_RUNTIME_SEC", "0"))

# Anti-spam: ultima direcție/alertă trimisă per simbol
state = {}  # { "BTCUSDT": {"prev_dir": 0, "last_alert_ts": 0} }
sweep_state = {}  # anti-spam separat pentru alertele de Liquidity Sweep
uni_state = {}    # {"last_bar": n} — scanul de univers ruleaza o data per bara
# P1a A3: registru comun de dedupe între calea watchlist și calea univers.
# Cheie f"{symbol}|{bar_ts}|{dir}" -> bar_ts (pt pruning). Prefixele "news|"
# și "cost|" sunt doar pentru logare o dată per (simbol, bară) — NU blochează
# trimiterea ulterioară (verificarea de blackout/cost se face înaintea dedupe-ului).
alert_registry = {}
# P1a A4: coada de rânduri de jurnal nelivrate (persistată în fișierul de stare).
pending_rows = []
# P1a A5: cache calendar știri (1h), persistat în stare ca să nu refetch-uim
# la fiecare rulare RUN_ONCE.
_news_cache = {"fetched_at": 0, "events": []}


# ─────────────────────────────────────────────
# STARE PERSISTATĂ (pentru modul RUN_ONCE pe cron)
# ─────────────────────────────────────────────
def load_state():
    """Încarcă starea anti-spam din STATE_FILE (confluence + SFP)."""
    if not os.path.exists(STATE_FILE):
        return
    try:
        with open(STATE_FILE) as f:
            data = json.load(f)
        state.update(data.get("confluence", {}))
        sweep_state.update(data.get("sweep", {}))
        uni_state.update(data.get("universe", {}))
        sfp._alerted.update(data.get("sfp", {}))
        alert_registry.clear()
        for k, v in (data.get("alert_registry") or {}).items():
            try:
                alert_registry[str(k)] = int(v)
            except (TypeError, ValueError):
                pass
        _prune_alert_registry()
        pending_rows.clear()
        pending_rows.extend(r for r in (data.get("pending_rows") or []) if isinstance(r, dict))
        nc = data.get("news_cache") or {}
        if isinstance(nc, dict):
            _news_cache["fetched_at"] = int(nc.get("fetched_at") or 0)
            _news_cache["events"] = [e for e in (nc.get("events") or []) if isinstance(e, dict)]
        log.info(f"Stare încărcată din {STATE_FILE}")
    except Exception as e:
        log.warning(f"Nu am putut încărca starea ({e}) — pornesc curat")


def save_state():
    """Salvează starea anti-spam în STATE_FILE."""
    try:
        _prune_alert_registry()
        with open(STATE_FILE, "w") as f:
            json.dump({"confluence": state, "sweep": sweep_state,
                       "universe": uni_state, "sfp": sfp._alerted,
                       "alert_registry": alert_registry,
                       "pending_rows": pending_rows,
                       "news_cache": _news_cache}, f)
    except Exception as e:
        log.error(f"Nu am putut salva starea: {e}")


# ─────────────────────────────────────────────
# WATCHLIST
# ─────────────────────────────────────────────
def load_watchlist():
    """Citește watchlist.txt — un simbol pe linie, ex: BTCUSDT"""
    if not os.path.exists(WATCHLIST_FILE):
        default = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
        with open(WATCHLIST_FILE, "w") as f:
            f.write("\n".join(default) + "\n")
        return default
    with open(WATCHLIST_FILE) as f:
        syms = [l.strip().upper() for l in f if l.strip() and not l.strip().startswith("#")]
    return syms


# ─────────────────────────────────────────────
# BINANCE DATA
# ─────────────────────────────────────────────
def _get(url, params=None, timeout=15, tries=3):
    """GET cu retry + backoff pe 429/418/5xx. Ridică ultima eroare dacă nu reușește."""
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code in (418, 429) or r.status_code >= 500:
                wait = 3 * (2 ** i)
                log.warning(f"HTTP {r.status_code} de la {url} — reîncerc în {wait}s")
                last = requests.HTTPError(f"{r.status_code} de la {url}")
                time.sleep(wait)
                continue
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            last = e
            status = getattr(getattr(e, "response", None), "status_code", None)
            # Simbol inexistent / blocat geografic — n-are rost să reîncerc.
            if status in (400, 404, 451):
                raise
            time.sleep(2 ** i)
    raise last


def _mexc_sym(symbol):
    s = symbol.upper()
    return f"{s[:-4]}_USDT" if s.endswith("USDT") else s


def _mexc_data(path, params=None, tries=3):
    """GET pe MEXC + validare payload ({'success':true,'data':...}).
    MEXC returnează ocazional success=false / data goală sub rafală — reîncearcă."""
    last = None
    for i in range(tries):
        j = _get(f"{MEXC_BASE}/{path}", params).json() or {}
        data = j.get("data")
        if j.get("success") and data:
            return data
        last = j.get("message") or j.get("code")
        time.sleep(1 + i)
    raise ValueError(f"MEXC fără date pentru {path} ({last})")


def _mexc_klines(symbol, interval, limit):
    iv = _MEXC_IV.get(interval)
    sec = _IV_SEC.get(interval, 900)
    if not iv:
        raise ValueError(f"interval nesuportat pe MEXC: {interval}")
    start = int(time.time()) - (limit + 2) * sec
    d = _mexc_data(f"kline/{_mexc_sym(symbol)}", {"interval": iv, "start": start})
    ts = d.get("time") or []
    out = []
    for i in range(len(ts)):
        v = float(d["vol"][i])
        out.append({
            "t": int(ts[i]) * 1000, "o": float(d["open"][i]), "h": float(d["high"][i]),
            "l": float(d["low"][i]), "c": float(d["close"][i]), "v": v,
            # MEXC nu expune taker-buy volume → delta neutră (CVD nu inventează direcție).
            "tb": v / 2,
        })
    if not out:
        raise ValueError(f"MEXC n-a returnat lumânări pentru {symbol} {interval}")
    return out[-limit:]


# Spot MEXC folosește "60m" în loc de "1h" (restul intervalelor coincid cu Binance).
_MEXC_SPOT_IV = {"1m": "1m", "5m": "5m", "15m": "15m", "30m": "30m",
                 "1h": "60m", "4h": "4h", "1d": "1d"}


def _mexc_spot_klines(symbol, interval, limit):
    """Klines de pe spot MEXC (format compatibil Binance, dar fără taker-buy)."""
    raw = _get(f"{MEXC_SPOT_BASE}/klines",
               {"symbol": symbol.upper(), "interval": _MEXC_SPOT_IV.get(interval, interval),
                "limit": limit}).json()
    if not raw:
        raise ValueError(f"MEXC spot fără lumânări pentru {symbol}")
    return [
        {
            "t": int(k[0]), "o": float(k[1]), "h": float(k[2]), "l": float(k[3]),
            "c": float(k[4]), "v": float(k[5]), "tb": float(k[5]) / 2,
        }
        for k in raw
    ]


def _resolve_src(symbol):
    """Alege sursa pentru un simbol, o dată, și o memorează:
    binance (mirror spot) → mexc spot → mexc futures.

    ATENȚIE la coliziunile de ticker: contractul futures MEXC poate fi cu totul
    alt activ decât tokenul cu același ticker (ex. EWT_USDT futures = 98.98 vs
    EWT spot = 0.2775). De aceea spot-ul MEXC are prioritate față de futures,
    iar futures se acceptă doar dacă spot-ul nu listează deloc simbolul.
    """
    if symbol in _src:
        return _src[symbol]
    try:
        _get(f"{BINANCE_BASE}/klines", {"symbol": symbol, "interval": "15m", "limit": 1})
        _src[symbol] = "binance"
    except Exception as e:
        try:
            _get(f"{MEXC_SPOT_BASE}/klines", {"symbol": symbol.upper(), "interval": "15m", "limit": 1})
            _src[symbol] = "mexc_spot"
            log.info(f"{symbol}: nu e pe spot Binance ({e}) — folosesc spot MEXC")
        except Exception as e2:
            _src[symbol] = "mexc_fut"
            log.info(f"{symbol}: nici pe spot MEXC ({e2}) — folosesc futures MEXC")
    return _src[symbol]


def get_klines(symbol, interval, limit):
    src = _resolve_src(symbol)
    if src == "binance":
        r = _get(f"{BINANCE_BASE}/klines",
                 {"symbol": symbol, "interval": interval, "limit": limit})
        # k[9] = taker buy base volume — permite delta de agresiune REALĂ, nu estimată
        return [
            {
                "t": int(k[0]), "o": float(k[1]), "h": float(k[2]), "l": float(k[3]),
                "c": float(k[4]), "v": float(k[5]), "tb": float(k[9]),
            }
            for k in r.json()
        ]
    if src == "mexc_spot":
        return _mexc_spot_klines(symbol, interval, limit)
    return _mexc_klines(symbol, interval, limit)


def closed_bars(kl, interval):
    """Taie lumânarea în formare — port 1:1 din closedBars() (confluence.js).

    Exchange-ul întoarce ca ULTIMĂ lumânare pe cea neterminată. Calculând
    scorul pe ea, un semnal apărea la minutul 3 dintr-o lumânare de 15 și
    putea dispărea până la închidere — alerta pleca pentru un setup care nu
    s-a confirmat niciodată. În plus, backtestul lucra pe bare închise, deci
    măsura cu totul altceva decât făcea scanner-ul.
    """
    if not kl or len(kl) < 2:
        return kl or []
    step = _IV_SEC.get(interval, 0) * 1000 or (kl[-1]["t"] - kl[-2]["t"])
    if not step:
        return kl
    now_ms = time.time() * 1000
    return kl[:-1] if kl[-1]["t"] + step > now_ms else kl


def get_closed_klines(symbol, interval, limit):
    """Lumânări ÎNCHISE, garantat `limit` bucăți (cerem una în plus)."""
    kl = closed_bars(get_klines(symbol, interval, limit + 1), interval)
    return kl[-limit:]


def get_ticker(symbol):
    src = _resolve_src(symbol)
    if src == "binance":
        d = _get(f"{BINANCE_BASE}/ticker/24hr", {"symbol": symbol}).json()
        return float(d["lastPrice"]), float(d["priceChangePercent"])
    if src == "mexc_spot":
        d = _get(f"{MEXC_SPOT_BASE}/ticker/24hr", {"symbol": symbol.upper()}).json()
        return float(d["lastPrice"]), float(d.get("priceChangePercent", 0))
    d = _mexc_data("ticker", {"symbol": _mexc_sym(symbol)})
    return float(d["lastPrice"]), float(d.get("riseFallRate", 0)) * 100


# Funding + Open Interest: futures. fapi.binance.com dă 451 de pe GitHub
# Actions, așa că le luăm de la Bybit (public, accesibil de acolo). Best-effort:
# dacă simbolul nu există pe Bybit linear sau API-ul pică, întoarcem None și
# mesajul pur și simplu omite liniile — nimic nu se strică.
BYBIT_BASE = "https://api.bybit.com/v5/market"


def bybit_funding_oi(symbol):
    """{'funding': fracție, 'oi_delta': fracție pe ~6h} sau None."""
    try:
        t = _get(f"{BYBIT_BASE}/tickers", {"category": "linear", "symbol": symbol.upper()}).json()
        lst = (t.get("result") or {}).get("list") or []
        if not lst:
            return None
        funding = float(lst[0].get("fundingRate")) if lst[0].get("fundingRate") not in (None, "") else None
        oi_delta = None
        try:
            o = _get(f"{BYBIT_BASE}/open-interest",
                     {"category": "linear", "symbol": symbol.upper(),
                      "intervalTime": "1h", "limit": 7}).json()
            pts = (o.get("result") or {}).get("list") or []
            # Bybit întoarce cel mai recent primul; delta = (nou - vechi)/vechi.
            if len(pts) >= 2:
                new = float(pts[0]["openInterest"])
                old = float(pts[-1]["openInterest"])
                if old > 0:
                    oi_delta = (new - old) / old
        except Exception:
            pass
        if funding is None and oi_delta is None:
            return None
        return {"funding": funding, "oi_delta": oi_delta}
    except Exception as e:
        log.info(f"{symbol}: funding/OI Bybit indisponibil ({e})")
        return None


def mexc_funding_current(symbol):
    """Funding-ul curent MEXC futures (fracție) sau None. Best-effort, o
    singură încercare cu timeout scurt: MEXC poate da 403 (Akamai) de pe
    unele rețele — orice eșec întoarce None și linia se omite din mesaj,
    fără retry agresiv și fără să blocheze alerta."""
    try:
        r = requests.get(f"{MEXC_BASE}/funding_rate/{_mexc_sym(symbol)}", timeout=5)
        if r.status_code != 200:
            log.info(f"{symbol}: funding MEXC indisponibil (HTTP {r.status_code})")
            return None
        fr = (r.json().get("data") or {}).get("fundingRate")
        return float(fr) if fr is not None else None
    except Exception as e:
        log.info(f"{symbol}: funding MEXC indisponibil ({e})")
        return None


# ─────────────────────────────────────────────
# P1a A5/A3/A6 — blackout știri, registru dedupe, prag de cost
# ─────────────────────────────────────────────
def _prune_alert_registry(now_ms=None):
    """Taie intrările mai vechi de ~2 zile (după bar_ts stocat ca valoare)."""
    now_ms = int(now_ms if now_ms is not None else time.time() * 1000)
    cutoff = now_ms - 2 * 86_400_000
    for k in [k for k, v in alert_registry.items() if v < cutoff]:
        del alert_registry[k]


def _alert_key(symbol, bar_ts, direction):
    return f"{symbol}|{bar_ts}|{direction}"


def _log_news_suppression(symbol, bar_ts, title):
    """Loghează suprimarea de blackout o dată per (simbol, bară). Cheia
    "news|" e doar pentru logare — nu e consultată ca dedupe, deci după
    fereastră alerta poate pleca normal."""
    key = f"news|{symbol}|{bar_ts}"
    if key not in alert_registry:
        alert_registry[key] = int(bar_ts)
        log.info(f"Blackout știri: alertă suprimată pentru {symbol} "
                 f"(eveniment High: {title}) — jurnalul continuă normal")


def _log_cost_skip(symbol, bar_ts, cost_r, threshold):
    """Loghează skip-ul de cost o dată per (simbol, bară), fără marcarea
    dedupe/anti-spam: o trecere ulterioară cu cost mai mic poate alerta."""
    key = f"cost|{symbol}|{bar_ts}"
    if key not in alert_registry:
        alert_registry[key] = int(bar_ts)
        log.info(f"Cost prea mare: alertă suprimată pentru {symbol} "
                 f"(cost {cost_r:.2f}R > prag {threshold:.2f}R) — rândul rămâne în jurnal")


def _max_cost_r():
    return _env_float("ALERT_MAX_COST_R", 0.25)


def _news_events(now_ms):
    """Evenimentele calendarului Faireconomy, cu cache de 1h (memorie +
    stare). Eșec de fetch → fail-open: întoarce cache-ul vechi (sau gol) și
    loghează avertisment; fetched_at se actualizează și la eșec ca să nu
    lovim sursa la fiecare simbol din aceeași trecere."""
    if _news_cache["fetched_at"] and now_ms - _news_cache["fetched_at"] < 3_600_000:
        return _news_cache["events"]
    try:
        r = requests.get(NEWS_CALENDAR_URL, timeout=10)
        r.raise_for_status()
        raw = r.json()
        events = []
        for ev in raw if isinstance(raw, list) else []:
            try:
                dt = datetime.fromisoformat(str(ev.get("date", "")).replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                events.append({"title": str(ev.get("title", "")),
                               "country": str(ev.get("country", "")).upper(),
                               "impact": str(ev.get("impact", "")),
                               "ts_ms": int(dt.timestamp() * 1000)})
            except (TypeError, ValueError):
                continue
        _news_cache["events"] = events
        _news_cache["fetched_at"] = now_ms
        return events
    except Exception as e:
        log.warning(f"Calendar știri indisponibil ({e}) — blackout fail-open (alerte normale)")
        _news_cache["fetched_at"] = now_ms
        return _news_cache["events"]


def news_blackout_active(now_ms=None):
    """(True, titlu) dacă suntem în fereastra ±NEWS_BLACKOUT_MIN minute a
    unui eveniment High pe valutele din NEWS_CURRENCIES (implicit USD).
    NEWS_BLACKOUT=0 dezactivează complet. Doar alertele Telegram sunt
    suprimate — jurnalul și resolverul nu trec pe aici."""
    if os.environ.get("NEWS_BLACKOUT", "1") == "0":
        return (False, None)
    now_ms = int(now_ms if now_ms is not None else time.time() * 1000)
    currencies = {c.strip().upper() for c in os.environ.get("NEWS_CURRENCIES", "USD").split(",") if c.strip()}
    window_ms = int(_env_float("NEWS_BLACKOUT_MIN", 30) * 60_000)
    for ev in _news_events(now_ms):
        if ev.get("impact") != "High" or ev.get("country") not in currencies:
            continue
        if abs(now_ms - int(ev.get("ts_ms") or 0)) <= window_ms:
            return (True, ev.get("title") or "eveniment High")
    return (False, None)


# ─────────────────────────────────────────────
# BYBIT — sursă unică pentru scanul de UNIVERS (forward test)
# Un singur apel /tickers dă, pentru toate cele ~700 de perps: turnover 24h
# (pt clasare), bid/ask (pt cost real), funding și open interest. Klines-urile
# vin tot de la Bybit, deci prețul, costul și funding-ul sunt de pe ACELAȘI
# venue — cel pe care s-ar executa efectiv un trade cu levier.
# ─────────────────────────────────────────────


# Perechi de stablecoin/wrapped — volum uriaș, dar nu au ce semnal să dea.
_UNI_SKIP = ("USDCUSDT", "FDUSDUSDT", "TUSDUSDT", "BUSDUSDT", "DAIUSDT",
             "USDPUSDT", "EURUSDT", "AEURUSDT", "USD1USDT", "PAXGUSDT",
             "WBTCUSDT", "WBETHUSDT", "BETHUSDT")


def build_universe(top_n=200, min_turnover=1e6):
    """Top-N perechi USDT după volum 24h, din mirror-ul Binance + spread real.

    ATENȚIE — de ce NU Bybit aici: `api.bybit.com` întoarce **403 Forbidden** de
    pe runnerele GitHub Actions (exact ca `api.binance.com` → 451). Local merge,
    deci un test de pe laptop NU dovedește nimic. `data-api.binance.vision` e
    singura sursă de piață completă accesibilă de acolo, iar klines-urile vin tot
    prin lanțul obișnuit (mirror → MEXC spot → MEXC futures), care s-a dovedit
    functional pe Actions.

    Două apeluri pentru toată piața: /ticker/24hr (volum) + /ticker/bookTicker
    (bid/ask pentru cost). Funding-ul rămâne best-effort prin Bybit — lipsa lui
    omite doar o linie din alertă.
    """
    vols = _get(f"{BINANCE_BASE}/ticker/24hr", timeout=30).json()
    try:
        books = {b["symbol"]: b for b in _get(f"{BINANCE_BASE}/ticker/bookTicker", timeout=30).json()}
    except Exception as e:
        log.warning(f"bookTicker indisponibil ({e}) — folosesc 0.10% slippage estimat")
        books = {}

    out = []
    for x in vols:
        sym = x.get("symbol", "")
        if not sym.endswith("USDT") or sym in _UNI_SKIP:
            continue
        try:
            turnover = float(x.get("quoteVolume") or 0)
        except (TypeError, ValueError):
            continue
        if turnover < min_turnover:
            continue
        slip = 0.0010
        b = books.get(sym)
        if b:
            try:
                bid, ask = float(b["bidPrice"]), float(b["askPrice"])
                mid = (bid + ask) / 2
                if mid > 0 and ask >= bid:
                    slip = (ask - bid) / mid / 2   # slippage pe un leg
            except (TypeError, ValueError, KeyError):
                pass
        out.append({"sym": sym, "turnover": turnover, "slip": slip, "funding": None})
    out.sort(key=lambda d: d["turnover"], reverse=True)
    return out[:top_n]


# NU adăuga aici klines de la Bybit: `api.bybit.com` e 403 de pe runnerele
# GitHub Actions. Klines-urile trec prin get_closed_klines (mirror Binance →
# MEXC spot → MEXC futures), singurul lanț dovedit functional acolo.


_slip_cache = {}  # symbol -> (ts, slip) — spread-ul nu se schimbă de la minut la minut


def estimate_slippage(symbol, ttl=900):
    """Slippage estimat pe un leg, ca fracțiune — jumătate din spread-ul real
    bid/ask. Costul de 0.03 R a fost măsurat pe BTC/ETH/SOL/XRP; pe alt-urile
    mici e semnificativ mai mare, deci trebuie măsurat per monedă, nu presupus.
    Fallback conservator 0.0010 (0.1%) dacă orderbook-ul nu e disponibil.

    Rezultatul se memorează `ttl` secunde: la 200 de monede scanate la 5 minute,
    un apel în plus per monedă per trecere ar însemna ~57k cereri/zi degeaba.
    """
    hit = _slip_cache.get(symbol)
    if hit and time.time() - hit[0] < ttl:
        return hit[1]
    src = _resolve_src(symbol)
    try:
        if src == "binance":
            d = _get(f"{BINANCE_BASE}/ticker/bookTicker", {"symbol": symbol}).json()
            bid, ask = float(d["bidPrice"]), float(d["askPrice"])
        elif src == "mexc_spot":
            d = _get(f"{MEXC_SPOT_BASE}/ticker/bookTicker", {"symbol": symbol.upper()}).json()
            bid, ask = float(d["bidPrice"]), float(d["askPrice"])
        else:
            d = _mexc_data("ticker", {"symbol": _mexc_sym(symbol)})
            bid, ask = float(d["bid1"]), float(d["ask1"])
        mid = (bid + ask) / 2
        if mid > 0 and ask >= bid:
            slip = (ask - bid) / mid / 2
            _slip_cache[symbol] = (time.time(), slip)
            return slip
    except Exception as e:
        log.info(f"{symbol}: spread indisponibil ({e}) — folosesc 0.10% estimat")
    _slip_cache[symbol] = (time.time(), 0.0010)
    return 0.0010


def cost_adjust(score, sl_pct, slip_est):
    """Ajustează scorul la costul real de execuție al monedei (7c).

    O monedă cu scor 85 și cost 0.4 R e mai proastă decât una cu scor 72 și cost
    0.05 R — de aceea clasarea și alertarea se fac pe score_adj, nu pe score.
    """
    if not sl_pct:
        return score, 0.0
    cost_r = (FEE_PER_SIDE * 2 + slip_est) / sl_pct
    return score * (1 - min(cost_r, 0.9)), cost_r


_btc_trend_cache = {"ts": 0, "dir": 0}


def btc_trend_dir():
    """Direcția trendului BTC pe 4h (EMA21), memorată 10 min — pentru
    'BTC Shield Alignment'. Refolosește sursa spot (nu e blocată)."""
    now = time.time()
    if now - _btc_trend_cache["ts"] < 600:
        return _btc_trend_cache["dir"]
    try:
        # 200 de bare, ca semănarea EMA21 să nu mai depindă de lungimea seriei
        # (30 de bare dădeau altă valoare decât cele 200 din instrumentul
        # jurnalului). Aici e doar context afișat în alertă — nu intră în
        # jurnal, deci creșterea nu schimbă instrumentul de măsură.
        kl4h = get_closed_klines("BTCUSDT", "4h", 200)
        d = htf_trend_dir(kl4h)
    except Exception:
        d = 0
    _btc_trend_cache.update({"ts": now, "dir": d})
    return d


def get_price(symbol):
    """Doar ultimul preț — pentru alertele de preț ale userului."""
    src = _resolve_src(symbol)
    if src == "binance":
        return float(_get(f"{BINANCE_BASE}/ticker/price", {"symbol": symbol}).json()["price"])
    if src == "mexc_spot":
        return float(_get(f"{MEXC_SPOT_BASE}/ticker/price", {"symbol": symbol.upper()}).json()["price"])
    d = _mexc_data("ticker", {"symbol": _mexc_sym(symbol)})
    return float(d["lastPrice"])


# ─────────────────────────────────────────────
# INDICATORS (port 1:1 din dashboard JS)
# ─────────────────────────────────────────────
def ema(values, span):
    k = 2 / (span + 1)
    out = []
    e = values[0]
    for v in values:
        e = v * k + e * (1 - k)
        out.append(e)
    return out


def rsi(closes, period=14):
    deltas = [0] + [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    avg_gain = sum(d for d in deltas[1:period + 1] if d > 0) / period
    avg_loss = sum(-d for d in deltas[1:period + 1] if d < 0) / period
    out = [50] * (period + 1)
    for i in range(period + 1, len(closes)):
        d = deltas[i]
        avg_gain = (avg_gain * (period - 1) + max(d, 0)) / period
        avg_loss = (avg_loss * (period - 1) + max(-d, 0)) / period
        out.append(100 if avg_loss == 0 else 100 - 100 / (1 + avg_gain / avg_loss))
    return out


def calc_cvd(klines):
    """Delta reală de agresiune: taker buy - taker sell = 2*takerBuy - volum.
    Binance o dă gratis în klines (câmpul 9); estimarea din poziția close-ului
    în range rămâne doar ca fallback."""
    cum = 0
    out = []
    for k in klines:
        if "tb" in k and k["v"] > 0:
            delta = 2 * k["tb"] - k["v"]
        else:
            rng = (k["h"] - k["l"]) or 1
            delta = ((k["c"] - k["l"]) / rng - (k["h"] - k["c"]) / rng) * k["v"]
        cum += delta
        out.append(cum)
    return out


def calc_fib(klines, lookback=100):
    recent = klines[-lookback:]
    high = max(k["h"] for k in recent)
    low = min(k["l"] for k in recent)
    diff = high - low
    return {
        "high": high, "low": low,
        "f236": high - diff * 0.236, "f382": high - diff * 0.382,
        "f500": high - diff * 0.500, "f618": high - diff * 0.618,
        "f786": high - diff * 0.786, "f886": high - diff * 0.886,
    }


def calc_atr(klines, period=14):
    """True Range mediat — bază pentru SL/TP dinamice."""
    if len(klines) < 2:
        return [0] * len(klines)
    tr = []
    for i, k in enumerate(klines):
        if i == 0:
            tr.append(k["h"] - k["l"])
        else:
            pc = klines[i - 1]["c"]
            tr.append(max(k["h"] - k["l"], abs(k["h"] - pc), abs(k["l"] - pc)))
    out = [tr[0]]
    for i in range(1, len(tr)):
        if i < period:
            out.append((out[i - 1] * i + tr[i]) / (i + 1))
        else:
            out.append((out[i - 1] * (period - 1) + tr[i]) / period)
    return out


def calc_adx(klines, period=14):
    """Putere de trend (0-100). >25 = trend valid, <20 = choppy — filtru anti-fals-semnal."""
    n = len(klines)
    if n < period * 2:
        return [0] * n
    plus_dm, minus_dm, tr = [0], [0], [klines[0]["h"] - klines[0]["l"]]
    for i in range(1, n):
        up_move = klines[i]["h"] - klines[i - 1]["h"]
        down_move = klines[i - 1]["l"] - klines[i]["l"]
        plus_dm.append(up_move if (up_move > down_move and up_move > 0) else 0)
        minus_dm.append(down_move if (down_move > up_move and down_move > 0) else 0)
        pc = klines[i - 1]["c"]
        tr.append(max(klines[i]["h"] - klines[i]["l"], abs(klines[i]["h"] - pc), abs(klines[i]["l"] - pc)))

    def smooth(arr):
        out = [sum(arr[:period])]
        for i in range(period, len(arr)):
            out.append(out[-1] - out[-1] / period + arr[i])
        return out

    sm_tr, sm_plus, sm_minus = smooth(tr), smooth(plus_dm), smooth(minus_dm)
    di_plus = [100 * p / t if t else 0 for t, p in zip(sm_tr, sm_plus)]
    di_minus = [100 * m / t if t else 0 for t, m in zip(sm_tr, sm_minus)]
    dx = [(100 * abs(p - m) / (p + m)) if (p + m) else 0 for p, m in zip(di_plus, di_minus)]
    if len(dx) < period:
        return [0] * n
    adx = [sum(dx[:period]) / period]
    for i in range(period, len(dx)):
        adx.append((adx[-1] * (period - 1) + dx[i]) / period)
    pad = n - len(adx)
    return ([adx[0]] * max(0, pad)) + adx


def is_good_session_at(ts_ms):
    # Londra + New York (8-22 UTC) — scris ca un singur interval
    h = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).hour
    return 8 <= h < 22


# ─────────────────────────────────────────────
# DETALII STIL "APEX" — toate din klines-urile pe care le avem deja (gratis)
# Nu ating scorul: sunt straturi informative pentru mesajul de alertă.
# ─────────────────────────────────────────────
def rvol(kl, win=30):
    """Volum relativ: ultima bară față de media ultimelor `win` (fără ea)."""
    if len(kl) < win + 2:
        return None
    vols = [k["v"] for k in kl[-(win + 1):-1]]
    avg = sum(vols) / len(vols) if vols else 0
    return kl[-1]["v"] / avg if avg else None


def volume_zscore(kl, win=30):
    """Cât de statistic-anormal e volumul ultimei bare (în deviații standard)."""
    if len(kl) < win + 2:
        return None
    vols = [k["v"] for k in kl[-(win + 1):-1]]
    n = len(vols)
    mean = sum(vols) / n
    var = sum((v - mean) ** 2 for v in vols) / n
    sd = var ** 0.5
    return (kl[-1]["v"] - mean) / sd if sd else None


def volume_poc(kl, lookback=100, bins=40):
    """Point of Control: prețul cu cel mai mult volum tranzacționat (aprox.
    din klines — distribuie volumul fiecărei bare la prețul ei tipic)."""
    recent = kl[-lookback:]
    if len(recent) < 5:
        return None
    hi = max(k["h"] for k in recent)
    lo = min(k["l"] for k in recent)
    if hi <= lo:
        return None
    step = (hi - lo) / bins
    buckets = [0.0] * bins
    for k in recent:
        tp = (k["h"] + k["l"] + k["c"]) / 3
        b = min(bins - 1, max(0, int((tp - lo) / step)))
        buckets[b] += k["v"]
    top = max(range(bins), key=lambda b: buckets[b])
    return lo + (top + 0.5) * step


def buy_vol_pct(kl, bars=1):
    """Procent de volum de cumpărare (taker buy) pe ultimele `bars` bare.
    Doar unde avem taker-buy real (Binance); pe MEXC 'tb' e neutru → ~50%."""
    seg = kl[-bars:]
    tot = sum(k["v"] for k in seg)
    buy = sum(k.get("tb", k["v"] / 2) for k in seg)
    return 100 * buy / tot if tot else None


def cvd_word(kl, win=20):
    """Direcția presiunii de agresiune pe ultima fereastră, în cuvinte."""
    cvd = calc_cvd(kl[-win:])
    if len(cvd) < 5:
        return None, 0
    d = cvd[-1] - cvd[-5]
    if d > 0:
        return "acumulare 🟢", 1
    if d < 0:
        return "distribuție 🔴", -1
    return "neutru", 0


def setup_label(direction, rsi_val, rvol_val, near_fib):
    """Nume de setup ales din stare (echivalentul etichetei Apex)."""
    long = direction == 1
    if rsi_val is not None and ((long and rsi_val < 40) or (not long and rsi_val > 60)):
        return "Oversold Rebound" if long else "Overbought Rejection"
    if rvol_val is not None and rvol_val >= 2:
        return "Momentum Breakout" if long else "Momentum Breakdown"
    if near_fib:
        return "Fib Support Bounce" if long else "Fib Resistance Reject"
    return "Bullish Confluence" if long else "Bearish Confluence"


# ─────────────────────────────────────────────
# CONFLUENCE SCORE — port 1:1 din dashboard
# ─────────────────────────────────────────────
def compute_confluence_score(price, cls15, kl15, kl1h, kl4h, bar_ts=None):
    factors = []
    total = 0

    # (Markov ELIMINAT: 0 puncte în 100% din cazuri pe date reale, corelație cu
    #  randamentul următoarelor 12 bare +0.015 (t=0.81) — factor mort. achievable
    #  scade de la 58 la 50, deci scorurile cresc ~16%; pragurile recalibrate.)

    # 1) MTF EMA Trend — max 20
    ema_pts, ema_dir = 0, 0
    cls1h = [k["c"] for k in kl1h]
    cls4h = [k["c"] for k in kl4h]
    if len(cls15) >= 50:
        e9, e21, e50 = ema(cls15, 9), ema(cls15, 21), ema(cls15, 50)
        l9, l21, l50 = e9[-1], e21[-1], e50[-1]
        bull15 = l9 > l21 > l50 and price > l50
        bear15 = l9 < l21 < l50 and price < l50
        if bull15:
            ema_pts += 8; ema_dir += 1
        if bear15:
            ema_pts += 8; ema_dir -= 1
        if len(cls1h) >= 21:
            e21_1h, e50_1h = ema(cls1h, 21), ema(cls1h, 50)
            bull1h = price > e21_1h[-1] > e50_1h[-1]
            bear1h = price < e21_1h[-1] < e50_1h[-1]
            # aliniere 1h — puncte DOAR dacă întărește direcția 15m (ema_dir)
            if bull1h and ema_dir > 0:
                ema_pts += 6
            if bear1h and ema_dir < 0:
                ema_pts += 6
        if len(cls4h) >= 21:
            e21_4h = ema(cls4h, 21)
            bull4h = price > e21_4h[-1]
            if bull4h and ema_dir > 0:
                ema_pts += 6
            elif not bull4h and ema_dir < 0:
                ema_pts += 6
        ema_pts = min(20, ema_pts)
    total += ema_pts
    factors.append(("MTF EMA Trend", ema_pts, 20, 1 if ema_dir > 0 else -1 if ema_dir < 0 else 0))

    # 3) RSI Momentum — max 10
    rsi_pts, rsi_dir = 0, 0
    if len(cls15) >= 20:
        r = rsi(cls15, 14)
        lr, pr = r[-1], r[-2] if len(r) > 1 else r[-1]
        if lr > 55 and pr < 55:
            rsi_pts, rsi_dir = 10, 1
        elif lr < 45 and pr > 45:
            rsi_pts, rsi_dir = 10, -1
        elif lr > 55:
            rsi_pts, rsi_dir = 5, 1
        elif lr < 45:
            rsi_pts, rsi_dir = 5, -1
    total += rsi_pts
    factors.append(("RSI Momentum", rsi_pts, 10, rsi_dir))

    # 4) Volume + CVD — max 10
    vol_pts, vol_dir = 0, 0
    if len(kl15) >= 20:
        vols = [k["v"] for k in kl15]
        avg_v = sum(vols[-20:-1]) / 19
        last_v = vols[-1]
        ratio = last_v / avg_v if avg_v else 1
        if ratio >= 2:
            vol_pts += 5
        elif ratio >= 1.3:
            vol_pts += 3
        cvd = calc_cvd(kl15[-20:])
        if cvd[-1] > cvd[-5 if len(cvd) >= 5 else 0]:
            vol_pts += 5; vol_dir = 1
        elif cvd[-1] < cvd[-5 if len(cvd) >= 5 else 0]:
            vol_pts += 5; vol_dir = -1
        vol_pts = min(10, vol_pts)
    total += vol_pts
    factors.append(("Volume + CVD", vol_pts, 10, vol_dir))

    # 5) Fibonacci — max 10
    fib_pts = 0
    if len(kl15) >= 50:
        fib = calc_fib(kl15, 100)
        tol = price * 0.002
        if abs(price - fib["f618"]) < tol * 2 or abs(price - fib["f786"]) < tol * 2 or abs(price - fib["f886"]) < tol * 2:
            fib_pts = 10
        elif abs(price - fib["f382"]) < tol * 2:
            fib_pts = 7
    total += fib_pts
    factors.append(("Fibonacci", fib_pts, 10, 0))

    # 6) OI + Funding — omis în server (necesită endpoint suplimentar; opțional de extins)
    # 7) Liquidity Sweep — omis în server (necesită istoric de swing-uri; opțional de extins)
    # Factorii omiși NU mai apar cu max>0: scorul se normalizează la ce e
    # implementat efectiv, altfel pragul MIN_SCORE devine imposibil de atins.
    factors.append(("OI + Funding", 0, 0, 0))
    factors.append(("Liq Sweep", 0, 0, 0))

    # Normalizare: 0-100 raportat la punctajul maxim REALIZABIL aici
    achievable = sum(mx for _, _, mx, _ in factors)  # 20+10+10+10 = 50 (era 58 cu Markov)
    total = round(100 * total / achievable) if achievable else 0

    dir_scores = {-1: 0, 0: 0, 1: 0}
    for name, pts, mx, d in factors:
        if d != 0:
            dir_scores[d] += pts
    final_dir = 1 if dir_scores[1] > dir_scores[-1] else -1 if dir_scores[-1] > dir_scores[1] else 0

    # 8) ADX — filtru de putere de trend (multiplicator, nu doar factor aditiv).
    # Cele mai multe semnale false vin din piață choppy; ADX<20 taie scorul drastic.
    adx_val, adx_mult = 0, 1.0
    if len(kl15) >= 30:
        adx_arr = calc_adx(kl15, 14)
        adx_val = adx_arr[-1] if adx_arr else 0
        if adx_val >= 35:
            adx_mult = 1.10
        elif adx_val >= 25:
            adx_mult = 1.0
        elif adx_val >= 20:
            adx_mult = 0.80
        else:
            adx_mult = 0.55
    factors.append(("ADX Trend Filter", 0, 0, 0))  # informativ, nu contribuie la dir_scores

    sess_ok = is_good_session_at(bar_ts) if bar_ts else True
    if not sess_ok:
        total = round(total * 0.7)
    total = round(total * adx_mult)
    total = max(0, min(100, total))

    # ATR pentru SL/TP dinamice
    atr14, atr_pct = None, None
    if len(kl15) >= 20:
        atr_arr = calc_atr(kl15, 14)
        atr14 = atr_arr[-1]
        atr_pct = atr14 / price if price else None

    return {
        "score": total, "dir": final_dir, "factors": factors, "sess_ok": sess_ok,
        "adx": adx_val, "adx_mult": adx_mult, "atr": atr14, "atr_pct": atr_pct,
    }


# ─────────────────────────────────────────────
# TELEGRAM
# ─────────────────────────────────────────────
def _log_delivered(kind, data):
    """Urmă în log pentru fiecare mesaj confirmat de Telegram (30 dec. 2026).

    Până acum doar eșecurile apăreau în log, așa că din log nu se putea
    dovedi că o alertă a plecat. Scriem doar tipul și message_id-ul întors de
    Telegram — niciodată tokenul, id-ul chatului sau textul mesajului.
    """
    mid = (data.get("result") or {}).get("message_id")
    log.info(f"Telegram: mesaj {kind} livrat (message_id={mid})")


def send_telegram_photo(png_bytes, caption):
    """Trimite o poză Telegram cu caption HTML. True doar la confirmare.

    Aceeași disciplină ca send_telegram: o reîncercare, 429 respectat
    (plafon 10s). Caption-ul Telegram e limitat la 1024 de caractere —
    peste limită trimitem doar textul, ca alerta să nu se piardă.
    """
    if not TG_TOKEN or not TG_CHAT_ID:
        log.warning("Telegram nu este configurat (TG_TOKEN / TG_CHAT_ID lipsesc)")
        return False
    if not png_bytes or len(caption or "") > 1024:
        return send_telegram(caption)
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendPhoto"
    for attempt in range(2):
        try:
            r = requests.post(
                url,
                data={"chat_id": TG_CHAT_ID, "caption": caption, "parse_mode": "HTML"},
                files={"photo": ("pb6.png", png_bytes, "image/png")},
                timeout=20,
            )
            data = r.json()
            if data.get("ok", False):
                _log_delivered("foto", data)
                return True
            log.error(f"Telegram photo error: {r.text}")
            if attempt == 0:
                wait = 2.0
                if r.status_code == 429:
                    wait = min(float(data.get("parameters", {}).get("retry_after", 2)), 10.0)
                time.sleep(wait)
        except Exception as e:
            log.error(f"Telegram photo send failed: {e}")
            if attempt == 0:
                time.sleep(2)
    return False


def send_telegram(text):
    """Trimite un mesaj Telegram. Returnează True doar dacă Telegram confirmă.

    O singură reîncercare, cu pauză scurtă: un eșec trecător (rețea, rate-limit)
    nu trebuie să piardă alerta. La 429 respectăm retry_after din răspuns,
    plafonat la 10s. Apelanții marchează starea anti-spam DOAR pe True.
    """
    if not TG_TOKEN or not TG_CHAT_ID:
        log.warning("Telegram nu este configurat (TG_TOKEN / TG_CHAT_ID lipsesc)")
        return False
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    for attempt in range(2):
        try:
            r = requests.post(url, json={"chat_id": TG_CHAT_ID, "text": text, "parse_mode": "HTML"}, timeout=10)
            data = r.json()
            if data.get("ok", False):
                _log_delivered("text", data)
                return True
            log.error(f"Telegram error: {r.text}")
            if attempt == 0:
                wait = 2.0
                if r.status_code == 429:
                    wait = min(float(data.get("parameters", {}).get("retry_after", 2)), 10.0)
                time.sleep(wait)
        except Exception as e:
            log.error(f"Telegram send failed: {e}")
            if attempt == 0:
                time.sleep(2.0)
    return False


def build_alert_message(symbol, cs, price, kl15=None, live_price=None, extras=None):
    """Mesaj în stil «Apex» — straturi de detaliu peste scorul de confluență.
    Toate nivelurile în PROCENTE (fără sume $, la cererea userului). Câmpurile
    de futures (funding/OI/BTC) vin prin `extras`; lipsa lor omite doar liniile."""
    is_long = cs["dir"] == 1
    extras = extras or {}
    atr_pct = cs.get("atr_pct") or 0.0035
    # Podea de 0.4%: sub asta, taxele round-trip (~0.1%) + slippage devin
    # o fracțiune prea mare din distanța de stop și edge-ul dispare.
    sl_pct = max(0.004, atr_pct * 1.2)
    # Politica de ieșire afișată = EXACT politica măsurată de resolver
    # (TP1 1,5R închide 50%; restul TP2 3R / SL original / time-stop 6 bare,
    # fără SL→BE). Fără TP3, fără ladder DCA, fără levier sugerat pe tiere
    # de scor — mesajul nu promite o strategie pe care jurnalul n-o măsoară.
    tp1_pct, tp2_pct = sl_pct * 1.5, sl_pct * 3
    sl = price * (1 - sl_pct) if is_long else price * (1 + sl_pct)

    def tgt(pct):
        return price * (1 + pct) if is_long else price * (1 - pct)

    tp1, tp2 = tgt(tp1_pct), tgt(tp2_pct)
    # Risc afișat ca framing (scannerul nu calculează poziții): levierul
    # rezultă din distanța până la stop, nu din scor.
    risk_pct = _env_float("RISK_PCT_MSG", 0.5)
    risk_str = f"{risk_pct:g}".replace(".", ",")

    # --- Detalii de order-flow / volum (din klines) ---
    detail_lines = ""
    setup = ""
    if kl15:
        rv = rvol(kl15)
        vz = volume_zscore(kl15)
        poc = volume_poc(kl15)
        bp = buy_vol_pct(kl15, bars=1)
        cvd_txt, _ = cvd_word(kl15)
        r_series = rsi([k["c"] for k in kl15], 14)
        rsi_val = r_series[-1] if r_series else None
        near_fib = any(n == "Fibonacci" and p > 0 for n, p, m, d in cs["factors"])
        setup = setup_label(cs["dir"], rsi_val, rv, near_fib)
        vol_bits = []
        if rv is not None:
            vol_bits.append(f"RVOL {rv:.1f}×")
        if vz is not None:
            vol_bits.append(f"Vol Z {vz:+.1f}σ")
        if vol_bits:
            detail_lines += "📊 " + " · ".join(vol_bits) + "\n"
        flow_bits = []
        if cvd_txt:
            flow_bits.append(f"CVD {cvd_txt}")
        if bp is not None:
            flow_bits.append(f"buy {bp:.0f}%")
        if flow_bits:
            detail_lines += "🌊 " + " · ".join(flow_bits) + "\n"
        if poc:
            detail_lines += f"🧲 POC: ${fmt_price(poc)}\n"

    # --- Funding curent (MEXC best-effort) / OI ---
    fund_bits = []
    if extras.get("funding") is not None:
        fund_bits.append(f"funding {extras['funding']*100:+.3f}%")
    if extras.get("oi_delta") is not None:
        arrow = "🟢" if extras["oi_delta"] >= 0 else "🔴"
        fund_bits.append(f"OI ~6h {extras['oi_delta']*100:+.1f}% {arrow}")
    fund_line = ("💸 " + " · ".join(fund_bits) + "\n") if fund_bits else ""

    # --- BTC Shield Alignment ---
    btc_line = ""
    bd = extras.get("btc_dir")
    if bd is not None:
        if bd == 0:
            btc_line = "🛡 BTC: neutru\n"
        else:
            aligned = bd == cs["dir"]
            word = "urcă" if bd == 1 else "coboară"
            btc_line = f"🛡 BTC: {'aliniat 🟢' if aligned else 'contra ⚠️'} ({word})\n"

    # --- Clasare în univers (7b): un scor singur nu spune nimic ---
    uni_line = ""
    if extras.get("uni_total"):
        uni_line = (f"🏁 Rang: <b>{extras['uni_rank']}/{extras['uni_total']}</b>"
                    f" · percentila {extras['uni_pct']:.0f}"
                    f" · mediana univers {extras['uni_median']:.0f}\n")
    # --- Cost real de execuție (7c) ---
    cost_line = ""
    if extras.get("cost_r") is not None:
        cost_line = (f"🧾 Cost: <b>{extras['cost_r']:.2f} R</b>"
                     f" · scor ajustat <b>{extras.get('score_adj', 0):.0f}</b>\n")
    # --- Avertisment de corelare: ≥2 alerte cu aceeași direcție în bara asta ---
    corr_line = ""
    if extras.get("corr_count", 0) >= 2:
        corr_line = (f"⚠️ expunere corelată: {extras['corr_count']} alerte "
                     f"{'LONG' if is_long else 'SHORT'} în bara asta\n")

    factor_lines = "\n".join(
        f"{'✅' if pts >= mx * 0.6 else '⚠️'} {name}: {pts}/{mx}"
        for name, pts, mx, d in cs["factors"] if mx > 0
    )
    adx_line = f"📈 ADX: {cs.get('adx', 0):.0f} (×{cs.get('adx_mult', 1):.2f})\n"
    # Cât s-a mișcat prețul de la închiderea barei de semnal până acum — asta e
    # slippage-ul pe care îl plătești dacă intri în clipa asta.
    slip_line = ""
    if live_price and price:
        d = (live_price - price) / price * 100
        if abs(d) >= 0.05:
            slip_line = f"📍 Preț acum:  ${fmt_price(live_price)}  ({d:+.2f}% față de semnal)\n"
    sym_disp = symbol.replace("USDT", "/USDT")
    setup_txt = f"  ·  Setup: {setup}" if setup else ""
    return (
        f"📊 <b>{sym_disp} · {'LONG ▲' if is_long else 'SHORT ▼'} · {EXEC_TF}</b>\n"
        f"🧠 Score: <b>{cs['score']}/100</b>{setup_txt}\n"
        f"{uni_line}"
        f"{cost_line}"
        f"{corr_line}"
        f"ℹ️ <i>Informativ (backtest: fără edge de intrare mecanică) — nu e semnal de execuție.</i>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"💰 Entry:    <b>${fmt_price(price)}</b>  <i>(close bară închisă)</i>\n"
        f"{slip_line}"
        f"🛑 Invalidare — SL (ATR {sl_pct*100:.1f}%): ${fmt_price(sl)}\n"
        f"🎯 TP1 (+{tp1_pct*100:.1f}%): ${fmt_price(tp1)} — închide 50% (1,5R)\n"
        f"🎯 TP2 (+{tp2_pct*100:.1f}%): ${fmt_price(tp2)} — restul (3R)\n"
        f"📏 Politică măsurată: TP1 1,5R închide 50%; restul la TP2 3R / SL original / time-stop 6 bare (fără SL→BE).\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⚖️ risc sugerat {risk_str}% din cont; levierul rezultă din stop\n"
        f"{fund_line}"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"{detail_lines}"
        f"{btc_line}"
        f"{adx_line}"
        f"🕐 {datetime.now(timezone.utc).strftime('%H:%M:%S')} UTC\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<b>Factori:</b>\n{factor_lines}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ Nu e sfat financiar. Verifică manual."
    )


# ─────────────────────────────────────────────
# SCAN LOOP
# ─────────────────────────────────────────────
def evaluate_symbol(symbol):
    """Faza 1: calculează scorul, FĂRĂ să alerteze. Întoarce dict sau None.

    Alertarea e separată fiindcă un scor n-are sens singur: într-un scan de 200
    de monede, maximul e maximul a 200 de trageri dintr-o distribuție fără edge
    (în medie 3.3 SE peste zero). Trebuie clasat față de univers — vezi scan_pass.
    """
    try:
        # DOAR lumânări închise — semnalul trebuie să fie confirmat, nu în curs.
        # kl_exec = timeframe-ul de EXECUȚIE (implicit 4h); contextul rămâne 1h+4h.
        kl_exec = get_closed_klines(symbol, EXEC_TF, 200)
        # Contextul oglindește EXACT instrumentul jurnalului din scan_universe:
        # pe 4h seria proprie (200 de bare) E contextul de 4h; altfel 30 de
        # bare 4h și 60 de 1h, ca acolo. Înainte, calea de alertă cerea mereu
        # 30 de bare 4h → același setup primea alt scor în alertă decât în
        # jurnal (EMA semănată diferit). Instrumentul forward testului rămâne
        # înghețat pentru testul de separare pre-înregistrat: upgrade-ul
        # contextului 1h la 200 de bare în AMBELE căi e P1 și cere era-split,
        # altfel am amesteca două instrumente în același jurnal.
        kl4h = kl_exec if EXEC_TF == "4h" else get_closed_klines(symbol, "4h", 30)
        kl1h = kl_exec if EXEC_TF == "1h" else get_closed_klines(symbol, "1h", 60)
        if not kl_exec:
            log.warning(f"{symbol}: nicio lumânare închisă — sar peste")
            return None
        bar_ts = kl_exec[-1]["t"]
        # Prețul pentru scor = close-ul ultimei bare ÎNCHISE (ca în backtest).
        # Prețul live se ia separat, doar ca să arătăm cât s-a mișcat între timp.
        price = kl_exec[-1]["c"]
        try:
            live_price, _chg = get_ticker(symbol)
        except Exception:
            live_price = price
        cls = [k["c"] for k in kl_exec]
        cs = compute_confluence_score(price, cls, kl_exec, kl1h, kl4h, bar_ts=bar_ts)

        sl_pct = max(0.004, (cs.get("atr_pct") or 0.0035) * 1.2)
        slip_est = estimate_slippage(symbol)
        score_adj, cost_r = cost_adjust(cs["score"], sl_pct, slip_est)

        log.info(f"{symbol:12s} price=${fmt_price(price)}  CS={cs['score']}/100  "
                 f"adj={score_adj:.0f}  cost={cost_r:.2f}R  dir={cs['dir']}")
        return {"symbol": symbol, "cs": cs, "price": price, "live_price": live_price,
                "kl": kl_exec, "bar_ts": bar_ts, "score_adj": score_adj,
                "cost_r": cost_r, "slip_est": slip_est}
    except Exception as e:
        log.error(f"Eroare la scanarea {symbol}: {e}")
        return None


def alert_symbol(ev, uni):
    """Faza 2: alertează pentru o evaluare, dacă trece pragul și anti-spam-ul.
    `uni` = statisticile universului din bara curentă (rang, percentilă, mediană)."""
    symbol, cs, bar_ts = ev["symbol"], ev["cs"], ev["bar_ts"]
    st = state.setdefault(symbol, {"prev_dir": 0, "last_alert_ts": 0, "last_bar_ts": 0})
    now = time.time()
    if cs["dir"] == 0:
        st["prev_dir"] = 0
        return
    # Pragul se aplică pe scorul AJUSTAT LA COST, nu pe cel brut (7c).
    if not (
        ev["score_adj"] >= MIN_SCORE
        and cs["dir"] != st["prev_dir"]
        # O bară închisă e evaluată de mai multe ori (scanăm mai des decât
        # durează bara). Fără asta, aceeași lumânare putea alerta de 3 ori.
        and bar_ts != st.get("last_bar_ts")
        and now - st["last_alert_ts"] > 5 * 60
    ):
        return
    # P1a A5: blackout de știri — verificat ÎNAINTEA dedupe-ului; cheia
    # "news|" e doar pentru logare, deci după fereastră alerta poate pleca.
    _nb, _nb_title = news_blackout_active()
    if _nb:
        _log_news_suppression(symbol, bar_ts, _nb_title)
        return
    # P1a A6: cost peste prag → suprimat fără marcarea dedupe/anti-spam
    # (o trecere ulterioară cu cost mai mic poate alerta). Jurnalul nu e
    # atins de calea asta oricum (watchlist-ul nu loghează).
    if ev["cost_r"] > _max_cost_r():
        _log_cost_skip(symbol, bar_ts, ev["cost_r"], _max_cost_r())
        return
    # P1a A3: dedupe comun cu calea univers — aceeași (simbol, bară, direcție)
    # nu alertează de două ori, indiferent de calea care a trimis prima.
    _dkey = _alert_key(symbol, bar_ts, cs["dir"])
    if _dkey in alert_registry:
        log.info(f"  → Alertă duplicat suprimată pentru {symbol} (deja trimisă pe bara asta)")
        return
    # Marcarea anti-spam se face DOAR după trimitere reușită (mai jos):
    # marcând înainte, un eșec Telegram pierdea alerta definitiv pentru
    # bara aceea — anti-spam-ul bloca reîncercarea.
    # Datele de futures (Bybit) + BTC se cer DOAR acum, la alertă — nu
    # la fiecare scanare a fiecărui simbol (rare = puține cereri în plus).
    extras = {"btc_dir": btc_trend_dir()}
    fo = bybit_funding_oi(symbol)
    if fo:
        extras.update(fo)
    # Funding-ul curent MEXC are prioritate (Bybit dă 403 de pe Actions);
    # eșecul lui omite doar linia din mesaj.
    _mfund = mexc_funding_current(symbol)
    if _mfund is not None:
        extras["funding"] = _mfund
    extras.update(uni)
    extras["score_adj"] = ev["score_adj"]
    extras["cost_r"] = ev["cost_r"]
    msg = build_alert_message(symbol, cs, ev["price"], kl15=ev["kl"],
                              live_price=ev["live_price"], extras=extras)
    if send_telegram(msg):
        st["prev_dir"] = cs["dir"]
        st["last_alert_ts"] = time.time()
        st["last_bar_ts"] = bar_ts
        alert_registry[_dkey] = int(bar_ts)
        log.info(f"  → Alertă trimisă pentru {symbol}")
    else:
        log.warning(f"  → Alertă NETRIMISĂ pentru {symbol} — starea rămâne nemarcată, reîncerc la trecerea următoare")


# ─────────────────────────────────────────────
# LIQUIDITY SWEEP (SFP) — port 1:1 din src/lib/confluence.js (sweepSignal)
# Aceeași logică ca în browser (Watchlist), ca semnalul să fie identic.
# ─────────────────────────────────────────────
def htf_trend_dir(kl4h):
    if not kl4h or len(kl4h) < 21:
        return 0
    closes = [k["c"] for k in kl4h]
    e21 = ema(closes, 21)[-1]
    price = closes[-1]
    return 1 if price > e21 else -1 if price < e21 else 0


def find_pivots(kl, k=3):
    """Pivoturi confirmate: extremă strictă pe j±k."""
    lows, highs = [], []
    for j in range(k, len(kl) - k):
        is_low = is_high = True
        for m in range(j - k, j + k + 1):
            if m == j:
                continue
            if kl[m]["l"] <= kl[j]["l"]:
                is_low = False
            if kl[m]["h"] >= kl[j]["h"]:
                is_high = False
            if not is_low and not is_high:
                break
        if is_low:
            lows.append({"idx": j, "level": kl[j]["l"]})
        if is_high:
            highs.append({"idx": j, "level": kl[j]["h"]})
    return lows, highs


def detect_sweep(kl, pivot_k=3, lookback=80, confirm_window=8, recent_bars=0):
    """Sweep confirmat fără lookahead (vezi comentariile din confluence.js)."""
    n = len(kl)
    i = n - 1
    if n < lookback + pivot_k * 2 + 5:
        return None
    frm = max(0, i - lookback - recent_bars)
    lows, highs = find_pivots(kl[frm:i + 1], pivot_k)
    for p in lows:
        p["idx"] += frm
    for p in highs:
        p["idx"] += frm

    def scan_at(direction, f):
        pivots = lows if direction == 1 else highs
        s = f - 1
        while s >= f - confirm_window and s > frm:
            for p in range(len(pivots) - 1, -1, -1):
                j, level = pivots[p]["idx"], pivots[p]["level"]
                if j + pivot_k >= s:
                    continue
                if f - j > lookback:
                    break
                bs = kl[s]
                swept = (bs["l"] < level and bs["c"] > level) if direction == 1 \
                    else (bs["h"] > level and bs["c"] < level)
                if not swept:
                    continue
                spent = False
                for m in range(j + 1, s):
                    if (kl[m]["c"] < level) if direction == 1 else (kl[m]["c"] > level):
                        spent = True
                        break
                if spent:
                    continue
                holds, first = True, True
                for m in range(s + 1, f + 1):
                    if (kl[m]["l"] < bs["l"]) if direction == 1 else (kl[m]["h"] > bs["h"]):
                        holds = False
                        break
                    if m < f and ((kl[m]["c"] > bs["h"]) if direction == 1 else (kl[m]["c"] < bs["l"])):
                        first = False
                        break
                if not holds or not first:
                    continue
                confirmed = (kl[f]["c"] > bs["h"]) if direction == 1 else (kl[f]["c"] < bs["l"])
                if not confirmed:
                    continue
                return {
                    "dir": direction, "level": level, "sweepIdx": s,
                    "sweepExtreme": bs["l"] if direction == 1 else bs["h"],
                }
            s -= 1
        return None

    f = i
    while f >= i - recent_bars and f > 0:
        sw = scan_at(1, f) or scan_at(-1, f)
        if sw:
            alive = True
            for m in range(f + 1, i + 1):
                if sw["dir"] == 1:
                    ok = kl[m]["l"] >= sw["sweepExtreme"] and kl[m]["c"] > sw["level"]
                else:
                    ok = kl[m]["h"] <= sw["sweepExtreme"] and kl[m]["c"] < sw["level"]
                if not ok:
                    alive = False
                    break
            if alive:
                return sw
        f -= 1
    return None


def prev_month_dir(kl4h, ts):
    if not kl4h:
        return 0
    d = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
    m_start = datetime(d.year, d.month, 1, tzinfo=timezone.utc).timestamp() * 1000
    py, pm = (d.year - 1, 12) if d.month == 1 else (d.year, d.month - 1)
    p_start = datetime(py, pm, 1, tzinfo=timezone.utc).timestamp() * 1000
    prev = [k for k in kl4h if p_start <= k["t"] < m_start]
    if len(prev) < 100:
        return 0
    o, c = prev[0]["o"], prev[-1]["c"]
    return 1 if c > o else -1 if c < o else 0


def sweep_signal(kl, kl4h, bar_ts=None):
    """Scor 0-100 pentru un sweep confirmat la ultima bară, sau None."""
    sw = detect_sweep(kl)
    if not sw:
        return None
    direction, level = sw["dir"], sw["level"]
    sweep_idx, sweep_extreme = sw["sweepIdx"], sw["sweepExtreme"]
    price = kl[-1]["c"]
    total = 40  # evenimentul în sine

    atr_arr = calc_atr(kl, 14)
    atr_abs = (atr_arr[sweep_idx] if sweep_idx < len(atr_arr) else 0) or (atr_arr[-1] if atr_arr else 0)
    depth = (level - sweep_extreme) if direction == 1 else (sweep_extreme - level)
    if atr_abs > 0 and depth >= 0.5 * atr_abs:
        total += 10

    if sweep_idx >= 21:
        vols = [k["v"] for k in kl[sweep_idx - 20:sweep_idx]]
        avg_v = sum(vols) / len(vols) if vols else 0
        if avg_v and kl[sweep_idx]["v"] >= 1.3 * avg_v:
            total += 10

    r = rsi([k["c"] for k in kl[:sweep_idx + 1]], 14)[-1]
    if (direction == 1 and r < 35) or (direction == -1 and r > 65):
        total += 10

    if htf_trend_dir(kl4h) == direction:
        total += 15

    if bar_ts:
        dom = datetime.fromtimestamp(bar_ts / 1000, tz=timezone.utc).day
        pm = prev_month_dir(kl4h, bar_ts)
        # redus de la 15 la 5: pm == -direction etichetează toate sweep-urile unei
        # luni la fel → ~30 observații independente în 2,5 ani, iar 52% vs 39% e
        # la ~1.6 SE. Boost mic, nu factor dominant.
        if dom <= 12 and pm != 0 and pm == -direction:
            total += 5

    return {"score": min(100, total), "dir": direction}


def build_sweep_message(symbol, sig, price):
    is_long = sig["dir"] == 1
    disp = symbol.replace("USDT", "/USDT")
    return (
        f"🧲 <b>SWEEP 4H</b>\n"
        f"⚡ <b>{disp}</b> · {EXEC_TF}\n\n"
        f"{'▲' if is_long else '▼'} <b>{'LONG' if is_long else 'SHORT'}</b> · sweep + reclaim confirmat\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"💰 Preț: <b>${fmt_price(price)}</b>\n"
        f"📊 Scor sweep: <b>{sig['score']}/100</b>\n"
        f"🕐 {datetime.now(timezone.utc).strftime('%H:%M:%S')} UTC\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ Nu e sfat financiar. Verifică manual."
    )


def scan_symbol_sweep(symbol):
    """Rulează Liquidity Sweep pe un simbol și alertează la sweep confirmat nou."""
    try:
        # Și sweep-ul doar pe bare închise: un „reclaim" la mijlocul barei se
        # poate anula până la închidere. Timeframe-ul de execuție = EXEC_TF (4h),
        # ca măsurătoarea (Sweep pooled pe 4h) și scanner-ul să vadă același lucru.
        kl15 = get_closed_klines(symbol, EXEC_TF, 200)
        # 200 de bare 4h: prev_month_dir cere >=100 de bare din luna
        # precedentă, iar cu 30 de bare componenta sezonieră (+5) era moartă
        # (returna mereu 0). Pe EXEC_TF=4h seria de execuție e deja cea de
        # 200 de bare; altfel o cerem explicit. 200 de bare 4h acoperă
        # >=100 de bare din luna precedentă pentru dom<=12: 200 de bare 4h
        # înseamnă ~33 de zile, deci în ziua 12 rămân în serie cel puțin
        # ~128 de bare din luna precedentă (verificat prin test).
        kl4h = kl15 if EXEC_TF == "4h" else get_closed_klines(symbol, "4h", 200)
        if not kl15:
            return
        bar_ts = kl15[-1]["t"]
        sig = sweep_signal(kl15, kl4h, bar_ts)
        st = sweep_state.setdefault(symbol, {"prev_dir": 0, "last_alert_ts": 0, "last_bar_ts": 0})
        if not sig or sig["dir"] == 0:
            st["prev_dir"] = 0
            return
        price = kl15[-1]["c"]
        log.info(f"{symbol:12s} SWEEP score={sig['score']}/100  dir={sig['dir']}")
        # Prag de scor: sub el semnalul e suprimat FĂRĂ marcarea anti-spam
        # (prev_dir/last_bar_ts neatinse), ca o bară următoare peste prag să
        # poată alerta. Logăm o singură dată per bară (cheie separată).
        if sig["score"] < SWEEP_MIN_SCORE:
            if st.get("suppressed_bar_ts") != bar_ts:
                st["suppressed_bar_ts"] = bar_ts
                log.info(f"  → SWEEP suprimat sub prag ({sig['score']} < {SWEEP_MIN_SCORE}) pentru {symbol}")
            return
        now = time.time()
        if (
            sig["dir"] != st["prev_dir"]
            and bar_ts != st.get("last_bar_ts")
            and now - st.get("last_alert_ts", 0) > 5 * 60
        ):
            # P1a A5: blackout de știri suprimă și alertele sweep (fără
            # marcarea anti-spam — după fereastră, bara următoare poate alerta).
            _nb, _nb_title = news_blackout_active()
            if _nb:
                _log_news_suppression(symbol, bar_ts, _nb_title)
                return
            # Marcarea doar după trimitere reușită — vezi alert_symbol.
            if send_telegram(build_sweep_message(symbol, sig, price)):
                st["prev_dir"] = sig["dir"]
                st["last_alert_ts"] = time.time()
                st["last_bar_ts"] = bar_ts
                log.info(f"  → Alertă SWEEP trimisă pentru {symbol}")
            else:
                log.warning(f"  → Alertă SWEEP NETRIMISĂ pentru {symbol} — starea rămâne nemarcată")
    except Exception as e:
        log.error(f"Eroare la sweep {symbol}: {e}")


# ─────────────────────────────────────────────
# ALERTE DE PREȚ (user, din UI → Netlify Blobs)
# ─────────────────────────────────────────────
def check_price_alerts():
    """Citește alertele de preț ale userului din cloud, verifică prețul curent
    și trimite Telegram la declanșare — 24/7, fără browser deschis.
    Marchează alerta ca inactivă și scrie lista înapoi în cloud (anti-repeat)."""
    if not ALERTS_URL or not ALERTS_KEY:
        return
    try:
        r = requests.get(ALERTS_URL, headers={"x-ci-key": ALERTS_KEY}, timeout=10)
        r.raise_for_status()
        alerts = r.json()
    except Exception as e:
        log.warning(f"Nu am putut citi alertele de preț din cloud: {e}")
        return
    if not isinstance(alerts, list) or not alerts:
        return

    # Un singur fetch de preț per simbol, doar pentru alertele active.
    syms = sorted({a["sym"] for a in alerts if a.get("active") and a.get("sym")})
    prices = {}
    for s in syms:
        try:
            prices[s] = get_price(s)
        except Exception as e:
            log.warning(f"Preț indisponibil pentru {s}: {e}")

    changed = False
    for a in alerts:
        if not a.get("active"):
            continue
        p = prices.get(a.get("sym"))
        if p is None:
            continue
        target = float(a["price"])
        hit = p >= target if a.get("cond") == "above" else p <= target
        if hit:
            a["active"] = False
            a["triggeredAt"] = int(time.time() * 1000)
            a["triggeredPrice"] = p
            changed = True
            disp = a["sym"].replace("USDT", "/USDT")
            verb = "a trecut PESTE" if a.get("cond") == "above" else "a coborât SUB"
            send_telegram(
                f"🔔 <b>ALERTĂ DE PREȚ</b>\n"
                f"<b>{disp}</b> {verb} <b>{fmt_price(target)}</b>\n"
                f"💰 Preț curent: <b>{fmt_price(p)}</b>\n"
                f"🕐 {datetime.now().strftime('%H:%M:%S')}"
            )
            log.info(f"  → Alertă de preț declanșată: {a['sym']} @ {p}")

    if changed:
        try:
            requests.post(
                ALERTS_URL,
                headers={"x-ci-key": ALERTS_KEY, "Content-Type": "application/json"},
                json=alerts, timeout=10,
            )
        except Exception as e:
            log.error(f"Nu am putut actualiza alertele în cloud: {e}")


# ─────────────────────────────────────────────
# JURNAL DE SEMNALE + SCAN DE UNIVERS (forward test)
# Scopul e MĂSURAREA, nu tranzacționarea: logăm orb fiecare semnal, cu toți
# parametrii de intrare, ca peste luni să putem calcula PF/WR pe date pe care
# nu le-am ales retroactiv. Fără asta, orice concluzie e selecție post-hoc.
# ─────────────────────────────────────────────
_PUSH_BACKOFF = (2, 4, 8)   # pauze între încercări (s); 3 încercări în total
_PENDING_MAX = 5000         # plafon coadă de livrare (rânduri)


def _dedupe_rows_by_id(rows):
    """Deduplică pe id, păstrează primul rând (coada veche are prioritate)."""
    seen, out = set(), []
    for r in rows:
        rid = r.get("id") if isinstance(r, dict) else None
        if rid is not None:
            if rid in seen:
                continue
            seen.add(rid)
        out.append(r)
    return out


def push_signals(rows, replace=False):
    """Adaugă (sau înlocuiește) intrări în jurnalul din cloud.

    Livrare garantată (P1a A4): 3 încercări cu backoff 2/4/8s. La eșec,
    rândurile (coada veche + cele noi, deduplicate pe id) rămân în coada
    persistentă pending_rows; la chemarea următoare coada pleacă întâi,
    împreună cu rândurile noi, într-un singur POST deduplicat pe id.
    Succesul golește coada. Deduplicarea pe id protejează și la răspuns
    pierdut (POST reușit, răspuns pierdut → re-trimiterea nu dublează
    logic; analysis/separation_test.py deduplică la fel pe id).
    Modul replace nu folosește coada (semantica lui e înlocuire totală).
    """
    if not SIGNALS_URL or not ALERTS_KEY:
        return False
    rows = rows or []
    if replace:
        payload, url = rows, SIGNALS_URL
        if not payload:
            return False
    else:
        payload = _dedupe_rows_by_id(list(pending_rows) + list(rows))
        url = SIGNALS_URL + "?mode=append"
        if not payload:
            return False
    last_err = None
    for attempt in range(3):
        try:
            r = requests.post(url, headers={"x-ci-key": ALERTS_KEY, "Content-Type": "application/json"},
                              json=payload, timeout=20)
            r.raise_for_status()
            if not replace:
                pending_rows.clear()
            return True
        except Exception as e:
            last_err = e
            if attempt < 2:
                time.sleep(_PUSH_BACKOFF[attempt])
    log.error(f"Nu am putut scrie in jurnalul de semnale după 3 încercări: {last_err}")
    if not replace:
        if len(payload) > _PENDING_MAX:
            log.warning(f"Coadă jurnal la plafon ({_PENDING_MAX} rânduri) — "
                        f"{len(payload) - _PENDING_MAX} rânduri noi nu încap în coadă")
            payload = payload[:_PENDING_MAX]
        pending_rows[:] = payload
        log.warning(f"Jurnal: {len(pending_rows)} rânduri rămân în coada de livrare (pending_rows)")
    return False


def load_signals(pending_only=False):
    """Citește jurnalul de semnale din cloud.
    pending_only → doar cele nerezolvate (jurnalul întreg ajunge la MB)."""
    if not SIGNALS_URL or not ALERTS_KEY:
        return []
    try:
        url = SIGNALS_URL + ("?pending=1" if pending_only else "")
        r = requests.get(url, headers={"x-ci-key": ALERTS_KEY}, timeout=25)
        r.raise_for_status()
        data = r.json()
        return data if isinstance(data, list) else []
    except Exception as e:
        log.warning(f"Nu am putut citi jurnalul de semnale: {e}")
        return []


def patch_signals(rows):
    """Actualizează DOAR rezultatele, după id — nu reîncarcă tot jurnalul."""
    if not SIGNALS_URL or not ALERTS_KEY or not rows:
        return False
    try:
        r = requests.post(SIGNALS_URL + "?mode=patch",
                          headers={"x-ci-key": ALERTS_KEY, "Content-Type": "application/json"},
                          json=rows, timeout=25)
        r.raise_for_status()
        return True
    except Exception as e:
        log.error(f"Nu am putut actualiza rezultatele in jurnal: {e}")
        return False


def scan_universe():
    """O trecere peste tot universul, o singură dată per bară EXEC_TF.

    Nu se rulează la fiecare 5 minute: pe bare de 4h ar fi de 48 de ori degeaba
    (și ~19k cereri inutile pe zi). Bara curentă se deduce din ceas.
    """
    if not UNIVERSE_SIZE:
        return
    step = _IV_SEC.get(EXEC_TF, 14400)
    cur_bar = int(time.time() // step)
    if uni_state.get("last_bar") == cur_bar:
        return
    # ATENȚIE: bara se marchează ca scanată DOAR după ce scanul chiar reușește.
    # Marcând-o înainte, o eroare trecătoare (rate-limit, 403, retea) pierdea
    # bara definitiv — nicio rulare ulterioară nu mai reincerca pana la ora
    # urmatoare. Exact asa s-a pierdut bara de 16:00 la primul deploy.
    try:
        uni = build_universe(UNIVERSE_SIZE)
    except Exception as e:
        log.error(f"Nu am putut construi universul: {e} — reincerc la trecerea urmatoare")
        return
    uni_state["last_bar"] = cur_bar
    log.info(f"UNIVERS: scanez {len(uni)} monede pe {EXEC_TF}...")

    evals = []
    for d in uni:
        sym = d["sym"]
        try:
            # get_closed_klines = lantul mirror Binance → MEXC spot → MEXC futures,
            # singurul care functioneaza de pe runnerele GitHub (Bybit dă 403).
            kl = get_closed_klines(sym, EXEC_TF, 200)
            if len(kl) < 100:
                continue
            # pe 4h seria proprie E contextul de 4h (ca in StrategyLab)
            kl4h = kl if EXEC_TF == "4h" else get_closed_klines(sym, "4h", 30)
            kl1h = kl if EXEC_TF == "1h" else get_closed_klines(sym, "1h", 60)
            price, bar_ts = kl[-1]["c"], kl[-1]["t"]
            cs = compute_confluence_score(price, [k["c"] for k in kl], kl, kl1h, kl4h, bar_ts=bar_ts)
            if cs["dir"] == 0:
                continue
            sl_pct = max(0.004, (cs.get("atr_pct") or 0.0035) * 1.2)
            score_adj, cost_r = cost_adjust(cs["score"], sl_pct, d["slip"])
            evals.append({"sym": sym, "cs": cs, "price": price, "bar_ts": bar_ts,
                          "sl_pct": sl_pct, "score_adj": score_adj, "cost_r": cost_r,
                          "slip": d["slip"], "funding": d["funding"], "kl": kl})
        except Exception as e:
            log.info(f"  {sym}: sarit ({e})")
        time.sleep(0.15)   # politicos cu API-ul; Bybit permite mult mai mult

    if not evals:
        log.info("UNIVERS: nicio moneda cu directie — trecere goala")
        return

    evals.sort(key=lambda e: e["score_adj"], reverse=True)
    adj = sorted(e["score_adj"] for e in evals)
    n = len(adj)
    median = adj[n // 2] if n % 2 else (adj[n // 2 - 1] + adj[n // 2]) / 2
    top5 = ", ".join("{}={:.0f}".format(e["sym"], e["score_adj"]) for e in evals[:5])
    log.info(f"UNIVERS: {n} evaluate | mediana adj={median:.0f} | top: {top5}")

    rows, alerted = [], 0
    _sent_by_dir = {1: 0, -1: 0}   # P1a A1: alerte trimise în bara asta, pe direcție
    for rank, ev in enumerate(evals, start=1):
        # Logam de la LOG_MIN_SCORE in sus (date pentru testul de separare);
        # pe Telegram trimitem doar de la MIN_SCORE in sus.
        if ev["score_adj"] < LOG_MIN_SCORE:
            break                                  # sortat desc — restul sunt sub prag
        below = sum(1 for a in adj if a < ev["score_adj"])
        cs, d = ev["cs"], ev["cs"]["dir"]
        rows.append({
            "id": f"{ev['sym']}-{ev['bar_ts']}-conf",
            "sym": ev["sym"], "ts": int(time.time() * 1000), "barTs": ev["bar_ts"],
            "tf": EXEC_TF, "strat": "conf", "dir": d,
            "score": cs["score"], "scoreAdj": round(ev["score_adj"], 2),
            "costR": round(ev["cost_r"], 4), "slipEst": round(ev["slip"], 6),
            "entry": ev["price"], "slPct": round(ev["sl_pct"], 6),
            "tp1Pct": round(ev["sl_pct"] * 1.5, 6), "tp2Pct": round(ev["sl_pct"] * 3, 6),
            "tp3Pct": round(ev["sl_pct"] * 5, 6),
            "rank": rank, "uniTotal": n, "uniPct": round(100.0 * below / n, 1),
            "uniMedian": round(median, 1),
        })
        # Telegram doar pentru cele peste MIN_SCORE și doar primele
        # TG_MAX_PER_BAR, ca o bară aglomerată să nu trimită 10 mesaje deodată.
        # Jurnalul primește tot ce e peste LOG_MIN_SCORE.
        if ev["score_adj"] >= MIN_SCORE and alerted < TG_MAX_PER_BAR:
            # P1a A5/A6/A3: gardurile ating DOAR trimiterea Telegram —
            # rândul de jurnal de mai sus e deja scris, indiferent de garduri.
            _nb, _nb_title = news_blackout_active()
            if _nb:
                _log_news_suppression(ev["sym"], ev["bar_ts"], _nb_title)
                continue
            if ev["cost_r"] > _max_cost_r():
                _log_cost_skip(ev["sym"], ev["bar_ts"], ev["cost_r"], _max_cost_r())
                continue
            _dkey = _alert_key(ev["sym"], ev["bar_ts"], d)
            if _dkey in alert_registry:
                log.info(f"  → Alertă duplicat suprimată pentru {ev['sym']} (deja trimisă pe bara asta)")
                continue
            uni_info = {"uni_rank": rank, "uni_total": n,
                        "uni_pct": 100.0 * below / n, "uni_median": median,
                        "score_adj": ev["score_adj"], "cost_r": ev["cost_r"],
                        "btc_dir": btc_trend_dir(),
                        "corr_count": _sent_by_dir[d] + 1}
            if ev["funding"] is not None:
                uni_info["funding"] = ev["funding"]
            # Funding curent MEXC best-effort, doar pentru candidații de
            # alertă (puține cereri); eșecul omite doar linia din mesaj.
            _mfund = mexc_funding_current(ev["sym"])
            if _mfund is not None:
                uni_info["funding"] = _mfund
            msg = build_alert_message(ev["sym"], cs, ev["price"], kl15=ev["kl"], extras=uni_info)
            if send_telegram(msg):
                alerted += 1
                _sent_by_dir[d] += 1
                alert_registry[_dkey] = int(ev["bar_ts"])

    if rows:
        push_signals(rows)
        log.info(f"UNIVERS: {len(rows)} semnale logate (prag {LOG_MIN_SCORE}), "
                 f"{alerted} trimise pe Telegram (prag {MIN_SCORE})")
    else:
        log.info(f"UNIVERS: niciun semnal peste pragul de logare {LOG_MIN_SCORE} "
                 f"(max adj={adj[-1]:.0f})")


def resolve_open_signals():
    """Stabilește rezultatul semnalelor logate care s-au încheiat între timp.

    Folosește EXACT modelul din backtest_reference.py — altfel cifrele n-ar fi
    comparabile cu distribuția null măsurată acolo:
      • managementul începe pe PRIMA bară de după intrare (fără bară sărită)
      • TP1 închide 50%; restul merge la SL / TP2 / time-stop
      • worst-case: dacă o bară atinge și SL, și TP → iese pe SL cu tot
      • fees + slippage pe fiecare leg
    Rezultatul e exprimat în R (unități de risc), net de costuri.
    """
    if not SIGNALS_URL or not ALERTS_KEY:
        return
    pending = load_signals(pending_only=True)
    # Gardă v2: rândurile jurnalului v2 (v=2) au altă schemă (entryExec,
    # invalidare, playbook) și propriul resolver (journal2). Resolverul
    # v1 le sare — altfel ar căuta câmpuri v1 (entry/slPct) și ar eșua.
    # Rândurile v1 nu au câmpul v, deci comportamentul pe ele e neschimbat.
    pending = [s for s in pending if s.get("v") != 2]
    if not pending:
        return

    step = _IV_SEC.get(EXEC_TF, 14400) * 1000
    # Același time-stop ca în backtest: max(6, round(16/sqrt(tf/15)))
    tf_min = _IV_SEC.get(EXEC_TF, 14400) / 60
    time_stop = max(6, round(16 / math.sqrt(tf_min / 15)))

    resolved = []
    by_sym = {}
    for s in pending:
        by_sym.setdefault(s["sym"], []).append(s)

    for sym, sigs in by_sym.items():
        # Nu cerem klines decât dacă măcar un semnal poate fi deja încheiat.
        oldest = min(s["barTs"] for s in sigs)
        if time.time() * 1000 - oldest < step * 1.5:
            continue
        try:
            kl = get_closed_klines(sym, EXEC_TF, 200)
        except Exception as e:
            log.info(f"  resolve {sym}: klines indisponibile ({e})")
            continue
        for s in sigs:
            after = [k for k in kl if k["t"] > s["barTs"]]
            if not after:
                continue
            d = s["dir"]
            entry, sl_pct = s["entry"], s["slPct"]
            tp1_pct, tp2_pct = s["tp1Pct"], s["tp2Pct"]
            cost = FEE_PER_SIDE + (s.get("slipEst") or 0)
            sl = entry * (1 - sl_pct) if d == 1 else entry * (1 + sl_pct)
            tp1 = entry * (1 + tp1_pct) if d == 1 else entry * (1 - tp1_pct)
            tp2 = entry * (1 + tp2_pct) if d == 1 else entry * (1 - tp2_pct)

            tp1hit, banked, rem = False, 0.0, 1.0
            res = exit_px = exit_ts = None
            for i, bar in enumerate(after, start=1):
                is_l = d == 1
                hit_sl = (bar["l"] <= sl) if is_l else (bar["h"] >= sl)
                hit_tp1 = (bar["h"] >= tp1) if is_l else (bar["l"] <= tp1)
                hit_tp2 = (bar["h"] >= tp2) if is_l else (bar["l"] <= tp2)
                if (not tp1hit) and hit_tp1 and (not hit_sl):
                    tp1hit = True
                    banked = 0.5 * (tp1_pct - cost) / sl_pct   # în R
                    rem = 0.5
                if hit_sl:
                    res, exit_px, exit_ts = "SL", sl, bar["t"]
                elif hit_tp2:
                    res, exit_px, exit_ts = "TP2", tp2, bar["t"]
                elif i >= time_stop:
                    res, exit_px, exit_ts = "TIME", bar["c"], bar["t"]
                if res:
                    break
            if not res:
                continue   # încă în desfășurare
            move = ((exit_px - entry) / entry) * d
            # R net: profit parțial + restul, minus costul intrării (full) și al ieșirii (rest)
            r_mult = round(banked + rem * move / sl_pct - cost / sl_pct - rem * cost / sl_pct, 4)
            resolved.append({"id": s["id"], "res": res, "exitPx": exit_px,
                             "exitTs": exit_ts, "rMultiple": r_mult})

    if resolved:
        patch_signals(resolved)
        wins = [s for s in resolved if s["rMultiple"] > 0]
        log.info(f"JURNAL: {len(resolved)} semnale rezolvate"
                 f" | WR in lotul asta {100*len(wins)/len(resolved):.0f}%"
                 f" | suma {sum(s['rMultiple'] for s in resolved):+.2f} R")


def load_watchlist_cloud():
    """Watchlist din cloud (Netlify Blobs) — listă de {sym, strat}.
    Fallback la watchlist.txt (toate pe 'conf') dacă nu e configurat/gol."""
    if WATCHLIST_URL and ALERTS_KEY:
        try:
            r = requests.get(WATCHLIST_URL, headers={"x-ci-key": ALERTS_KEY}, timeout=10)
            r.raise_for_status()
            data = r.json()
            if isinstance(data, list) and data:
                return [
                    {"sym": w["sym"].upper(), "strat": w.get("strat", "conf")}
                    for w in data if w.get("sym")
                ]
        except Exception as e:
            log.warning(f"Watchlist cloud indisponibil ({e}) — folosesc watchlist.txt")
    return [{"sym": s, "strat": "conf"} for s in load_watchlist()]


def _make_sfp_send(symbol):
    """Send gardat pentru SFP (P1a A5): în blackout loghează suprimarea și
    returnează False, deci sfp.scan_sfp NU marchează bara ca alertată și
    poate reîncerca la trecerea următoare, după fereastră."""
    def _send(text):
        _nb, _nb_title = news_blackout_active()
        if _nb:
            _bar5m = int(time.time() * 1000) // 300_000 * 300_000
            _log_news_suppression(symbol, _bar5m, _nb_title)
            return False
        return send_telegram(text)
    return _send


def scan_pass():
    """O singură trecere: alerte de preț + watchlist (conf/sweep per monedă) + SFP."""
    # Alertele de preț ale userului (rapid, un fetch de preț per simbol).
    check_price_alerts()
    wl = load_watchlist_cloud()
    log.info(f"Scanez {len(wl)} simboluri ({EXEC_TF}): {', '.join(w['sym'] for w in wl)}")

    # ── Faza 1: evaluăm TOT universul, fără să alertăm ──
    evals = []
    for w in wl:
        sym, strat = w["sym"], w.get("strat", "conf")
        if strat in ("conf", "both"):
            ev = evaluate_symbol(sym)
            if ev:
                evals.append(ev)
        if strat in ("sweep", "both"):
            scan_symbol_sweep(sym)  # Liquidity Sweep (independent de clasare)
        time.sleep(1)  # mic delay între simboluri, să nu lovim rate-limit Binance

    # ── Faza 2: clasare pe univers, apoi alertare de la cel mai bun în jos ──
    # Un scor de 82 nu înseamnă nimic singur: trebuie raportat la ce a scos tot
    # universul în aceeași bară (7b). Ordonăm pe score_adj, nu pe score brut (7c).
    if evals:
        evals.sort(key=lambda e: e["score_adj"], reverse=True)
        adj = sorted(e["score_adj"] for e in evals)
        n = len(adj)
        median = adj[n // 2] if n % 2 else (adj[n // 2 - 1] + adj[n // 2]) / 2
        for rank, ev in enumerate(evals, start=1):
            # percentila = % din univers pe care îl depășește scorul ăsta
            below = sum(1 for a in adj if a < ev["score_adj"])
            uni = {"uni_rank": rank, "uni_total": n,
                   "uni_pct": 100.0 * below / n, "uni_median": median}
            alert_symbol(ev, uni)
    # SFP dedicat (Playbook 1) — rulează doar în ferestrele Londra/NY open;
    # în afara lor, scan_sfp iese imediat, fără apeluri API.
    # Alertele SFP sunt oprite implicit (SFP_ALERTS=0, decizia 2026-12-14
    # după PB1X); jurnalizarea SFP continuă în v2, nu aici.
    if SFP_ALERTS:
        for sym in SFP_SYMBOLS:
            sfp.scan_sfp(sym, _make_sfp_send(sym))
            time.sleep(1)

    # Forward test: scanul universului (o dată per bară) + evaluarea semnalelor
    # deja logate. Ambele sunt izolate în try — o problemă aici nu trebuie să
    # oprească alertele de preț sau watchlist-ul userului.
    try:
        scan_universe()
    except Exception as e:
        log.error(f"scan_universe a esuat: {e}")
    try:
        resolve_open_signals()
    except Exception as e:
        log.error(f"resolve_open_signals a esuat: {e}")


def main():
    log.info("═" * 50)
    log.info(f"Confluence + SFP Scanner — pornit ({'RUN_ONCE' if RUN_ONCE else 'loop'})")
    log.info(f"Min CS Score: {MIN_SCORE} | SFP: {', '.join(SFP_SYMBOLS)} | "
             f"alerte SFP: {'ACTIVE' if SFP_ALERTS else 'OPRITE (PB1X 2026-12-14)'}")
    log.info("═" * 50)

    if not TG_TOKEN or not TG_CHAT_ID:
        log.warning("⚠ TG_TOKEN sau TG_CHAT_ID nu sunt setate — alertele nu vor fi trimise!")

    # TEST_PING=1 → trimite un mesaj de test și ieși (verificare livrare Telegram).
    if os.environ.get("TEST_PING", "").lower() in ("1", "true"):
        ok = send_telegram(
            "✅ <b>Test crypto-scanner</b>\n"
            "Scannerul e conectat și rulează pe GitHub Actions.\n"
            + ("Vei primi: 📊 alerte CONTEXT (confluence) și 🎯 alerte SETUP (SFP)."
               if SFP_ALERTS else
               "Vei primi: 📊 alerte CONTEXT (confluence). Alertele SFP sunt oprite.")
        )
        log.info(f"Mesaj de test trimis: {ok}")
        return

    if RUN_ONCE:
        # Cron / GitHub Actions: încarcă starea, o trecere, salvează, ieși.
        load_state()
        scan_pass()
        save_state()
        log.info("Trecere unică completă (RUN_ONCE).")
        return

    # Buclă continuă: server always-on, local SAU job lung pe GitHub Actions.
    # Cu MAX_RUNTIME_SEC setat, iese curat înainte de limita de 6h a jobului;
    # starea anti-spam e salvată după fiecare trecere (o preia cache-ul Actions).
    started = time.time()
    load_state()
    while True:
        scan_pass()
        save_state()
        if MAX_RUNTIME_SEC and time.time() - started + SCAN_INTERVAL_SEC > MAX_RUNTIME_SEC:
            log.info(f"Am atins MAX_RUNTIME_SEC ({MAX_RUNTIME_SEC}s) — ies curat.")
            return
        log.info(f"Scan complet. Următorul scan în {SCAN_INTERVAL_SEC}s.\n")
        time.sleep(SCAN_INTERVAL_SEC)


if __name__ == "__main__":
    main()
