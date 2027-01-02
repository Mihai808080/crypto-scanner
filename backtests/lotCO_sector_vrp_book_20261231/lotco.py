"""Lot CO (2026-12-31): (H1) rotatie sectoriala Meme/AI/DeFi/L1; (H2) prima de varianta BVOL - RV30 pe BTC;
(H3-H6) dezechilibrul persistent al registrului de ordine Binance (bookDepth +-1%) pe BTC/ETH. Reguli: preinregistrare-lotCO.md.
Date gratuite: CoinGecko /coins/markets pe categorii (componenta de azi), cache-ul compact din lotCL (Binance USDT-M),
BVOL Binance (cache lotCB), bookDepth Binance (data.binance.vision). Bani pe capitalul total alocat."""
import json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sigcore as S  # noqa
sys.path.insert(1, os.path.join(HERE, "..", "lotCL_dominanta_breadth_20261231"))
import lotcl as CL  # noqa  (foloseste sigcore-ul deja incarcat, al lotului CO)
K = S.K; H, DAY = S.H, S.DAY
S.HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; S.PRIM = "24"
S.PRIMS.update({"H1": "72", "H2": "24", "H3": "24", "H4": "24", "H5": "24", "H6": "24"})
M_LOT, M_CUM = 6, 230
RUN_HYPS = ("H1", "H2", "H3", "H4", "H5", "H6")
CO = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCO")
CATS = ["meme-token", "artificial-intelligence", "decentralized-finance-defi", "layer-1"]  # ordinea = prioritatea la suprapunere
NAMES = {"meme-token": "Meme", "artificial-intelligence": "AI", "decentralized-finance-defi": "DeFi", "layer-1": "L1"}
START1 = S.ms("2021-01-01"); MINSEC = 3


# ---------- H1: rotatie sectoriala ----------
def sectors():
    best = {}  # simbol CoinGecko -> (capitalizare, id) ; o singura moneda pe simbol: cea mai mare capitalizare
    mem = {}
    for c in CATS:
        for p in (1, 2):
            for x in json.load(open(os.path.join(CO, "cg", f"{c}_{p}.json"), encoding="utf-8")):
                sym, cap = (x.get("symbol") or "").upper(), x.get("market_cap") or 0
                mem.setdefault(x["id"], set()).add(c)
                if cap > best.get(sym, (-1, None))[0]: best[sym] = (cap, x["id"])
    out = {}
    for s in CL.load()["alts"]:
        b = CL.base(s)
        if b not in best: continue
        cs = mem[best[b][1]]
        for c in CATS:
            if c in cs: out[s] = c; break
    return out


def leg(x, D, h, l):  # intrare la 06:00 a zilei D, iesire la 06:00 dupa h
    a, b = x["o06"].get(D), x["o06"].get(D + h)
    if not a or not b: return None
    f = -(x["fc06"].get(D + h, 0.0) - x["fc06"].get(D, 0.0))
    return b / a - 1 + f, 2 * K.FEE + 2 * K.slip_for(l)


def formation(D, sec):
    cm = CL.load()["cmp"]; groups = {c: [] for c in CATS}
    for s, c in sec.items():
        x = cm[s]; l = CL.liq(x, D - DAY)
        if not l or l < CL.MINLIQ: continue
        a, b = x["o00"].get(D - 7 * DAY), x["o00"].get(D)
        a2, b2 = x["o00"].get(D - 35 * DAY), x["o00"].get(D - 28 * DAY)
        legs = {nm: leg(x, D, h, l) for nm, h in S.HZ.items()}
        if not a or not b or any(v is None for v in legs.values()): continue
        groups[c].append({"s": s, "r7": b / a - 1, "r7old": (b2 / a2 - 1) if a2 and b2 else None, "legs": legs})
    if any(len(v) < MINSEC for v in groups.values()): return None
    sc = {c: sum(m["r7"] for m in v) / len(v) for c, v in groups.items()}
    old = {c: [m["r7old"] for m in v if m["r7old"] is not None] for c, v in groups.items()}
    sco = {c: sum(v) / len(v) for c, v in old.items() if len(v) >= MINSEC}
    return groups, sc, sco


def ls(groups, lo, sh):
    out = {}
    for nm in S.HZ:
        L = [m["legs"][nm] for m in groups[lo]]; Sh = [m["legs"][nm] for m in groups[sh]]
        out["u" + nm] = 0.5 * sum(v[0] for v in L) / len(L) - 0.5 * sum(v[0] for v in Sh) / len(Sh)
    out["cost"] = 0.5 * sum(v[1] for v in (m["legs"]["24"] for m in groups[lo])) / len(groups[lo]) + \
        0.5 * sum(v[1] for v in (m["legs"]["24"] for m in groups[sh])) / len(groups[sh])
    return out


def events_h1():
    sec = sectors(); ev = []; n_form = 0
    for D in range(START1, S.LAST - 8 * DAY, 3 * DAY):
        f = formation(D, sec)
        if f is None: continue
        n_form += 1; groups, sc, sco = f
        rk = sorted(CATS, key=lambda c: sc[c]); top, bot = rk[-1], rk[0]
        p = ls(groups, top, bot)
        e = {"symbol": "SECT", "t": D, "e0": D + 6 * H, "dir": 1, "cost": p["cost"], "top": NAMES[top], "bot": NAMES[bot]}
        for nm in S.HZ: e["u" + nm] = p["u" + nm]; e["f" + nm] = 0.0; e["r" + nm] = p["u" + nm]
        rng = random.Random(f"CO-H1-{D}"); e["nullB"] = {nm: [] for nm in S.HZ}
        pairs = [(a, b) for a in CATS for b in CATS if a != b]
        for _ in range(S.NNULL):
            q = ls(groups, *pairs[rng.randrange(len(pairs))])
            for nm in S.HZ: e["nullB"][nm].append(q["u" + nm] - q["cost"])
        e["nullC"] = {nm: [] for nm in S.HZ}
        if len(sco) == len(CATS):  # control: clasamentul vechi (saptamana D-35..D-28) in locul celui proaspat
            ro = sorted(CATS, key=lambda c: sco[c])
            q = ls(groups, ro[-1], ro[0])
            for nm in S.HZ: e["nullC"][nm].append(q["u" + nm] - q["cost"])
        ev.append(e)
    return ev, {"formations": n_form, "events": len(ev), "coins_by_sector": {NAMES[c]: sum(1 for v in sec.values() if v == c) for c in CATS}}


# ---------- H2: prima de varianta ----------
def vrp_score():
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCB", "BTC.json")))
    c, _ = S.btc(); out = {}
    for ds, r in d.items():
        if not r or r[0] <= 0 or r[2] < 3600: continue
        D = S.ms(ds); end = D + DAY
        if end not in c.idx: continue
        i = c.idx[end]
        if i < 721: continue
        lr = [math.log(c.rows[j][1] / c.rows[j - 1][1]) for j in range(i - 719, i + 1)]
        m = sum(lr) / len(lr); rv = math.sqrt(sum((v - m) ** 2 for v in lr) / (len(lr) - 1)) * math.sqrt(24 * 365) * 100
        out[D] = r[0] - rv
    return S.pct_prior(out, 180, 90)


# ---------- H3-H6: registrul de ordine ----------
def book_score(sym):
    d = json.load(open(os.path.join(CO, "book", sym + ".json")))
    x = {S.ms(ds): v[0] for ds, v in d.items() if v[2] >= 1440}  # zi cu cel putin jumatate din instantanee
    return S.pct_prior(x, 180, 90)


_SC = {}
def sc(n, f):
    if n not in _SC: _SC[n] = f()
    return _SC[n]


NORM = lambda p: 0.3 <= p <= 0.7
HYPS = {"H1": events_h1,
        "H2": lambda: S.events(sc("v", vrp_score), lambda p: p >= 0.8, NORM, +1, 1, "CO-H2", 0),
        "H3": lambda: S.events(sc("b", lambda: book_score("BTCUSDT")), lambda p: p >= 0.9, NORM, +1, 1, "CO-H3", 0),
        "H4": lambda: S.events(sc("b", lambda: book_score("BTCUSDT")), lambda p: p <= 0.1, NORM, -1, 1, "CO-H4", 0),
        "H5": lambda: S.events(sc("e", lambda: book_score("ETHUSDT")), lambda p: p >= 0.9, NORM, +1, 1, "CO-H5", 0, sym="ETHUSDT"),
        "H6": lambda: S.events(sc("e", lambda: book_score("ETHUSDT")), lambda p: p <= 0.1, NORM, -1, 1, "CO-H6", 0, sym="ETHUSDT")}

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["check"]:
        sec = sectors(); print({NAMES[c]: sorted(CL.base(s) for s, v in sec.items() if v == c)[:40] for c in CATS})
    elif a[:1] == ["mde"]:
        hy = {h: HYPS[h] for h in (a[1].split(",") if len(a) > 1 else HYPS)}
        S.stage_mde(hy, M_LOT, M_CUM, os.path.join(HERE, "mde_CO%s.json" % ("_" + a[1].replace(",", "") if len(a) > 1 else "")))
    elif a == ["run"]:
        S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCO.json"))
