"""Lot AM: finalistele „ochi noi" (22 dec. 2026, trader-lab/lab3.py + finals.py) pe universul NEVAZUT A.
Regulile sunt copiate exact din lab3.entries / lab3.simulate (indicatori din lab.ind): semnal pe bara inchisa,
intrare la open-ul barei urmatoare, stop k*ATR14 (Wilder), TP rr*k*ATR, iesire la inchidere dupa tx bare,
stopul verificat inaintea TP-ului in aceeasi bara, tranzactii fara suprapunere pe moneda.
Barele 4h/1d se construiesc din 1h Binance (doar bare complete, aliniate UTC). Costuri/funding/lichiditate: evkit.
Selectia originala: 27.648 variante pe 10 monede (BTC ETH SOL XRP DOGE BNB ADA LINK AVAX SUI), 2024-2026 —
niciuna din universul A. Reguli: preinregistrare-lotAM.md."""
import os, sys, math, random, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa

# nume, tf, familie, p, trend, stop (xATR), tp (xR), max bare, directie — identic cu trader-lab/finals.py
FIN = [
    ("F1", "4h", "rsi_pb", 40, "e100", 1.5, 1.5, 12, "short"),
    ("F2", "4h", "sweep", 12, "e100", 3.0, 1.5, 12, "short"),
    ("F3", "4h", "breakout", 40, "stack", 2.0, 0.75, 42, "short"),
    ("F4", "4h", "rsi_pb", 35, "e200", 2.0, 1.0, 12, "both"),
    ("F5", "1d", "breakout", 20, "stack", 1.5, 0.5, 10, "short"),
    ("F7", "1d", "breakout", 55, "stack", 3.0, 2.0, 10, "both"),
    ("F8", "4h", "bb_revert", 0, "e200", 1.5, 1.0, 12, "both"),
]
# F5 si F7 (zilnice) SARITE inainte de rezultate: MDE (mde.json) >= efectul pretins la selectie -> fara putere.
SKIP = {"F5", "F7"}
FIN_ALL = FIN
NAMES = [f[0] for f in FIN]
BAR = {"4h": 4 * H, "1d": DAY}
WARM = 210
NNULL = 200
WEEK = 7 * DAY
week_key = lambda e: e["t"] // WEEK


def resample(rows, ms):
    need = ms // H; g = {}
    for r in rows:
        g.setdefault(r[0] // ms, []).append(r)
    out = []
    for k in sorted(g):
        b = g[k]
        if len(b) != need or any(x[1] <= 0 for x in b): continue
        out.append((k * ms, b[0][1], max(x[2] for x in b), min(x[3] for x in b), b[-1][4]))
    a = np.array(out, dtype=float) if out else np.zeros((0, 5))
    return {"t": a[:, 0].astype(np.int64), "o": a[:, 1], "h": a[:, 2], "l": a[:, 3], "c": a[:, 4]}


def rma(x, n): return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().values


def prep(d):
    o, h, l, c = d["o"], d["h"], d["l"], d["c"]
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    d["atr"] = rma(tr, 14)
    ch = np.diff(c, prepend=c[0])
    up, dn = rma(np.maximum(ch, 0), 14), rma(np.maximum(-ch, 0), 14)
    d["rsi"] = 100 - 100 / (1 + up / np.where(dn == 0, 1e-12, dn))
    for n in (20, 50, 100, 200): d[f"e{n}"] = pd.Series(c).ewm(span=n, adjust=False).mean().values
    H_, L_ = pd.Series(h), pd.Series(l)
    for n in (12, 20, 40, 55):
        d[f"hi{n}"] = H_.rolling(n).max().shift(1).values; d[f"lo{n}"] = L_.rolling(n).min().shift(1).values
    m, s = pd.Series(c).rolling(20).mean(), pd.Series(c).rolling(20).std()
    d["bbu"], d["bbl"] = (m + 2 * s).values, (m - 2 * s).values
    return d


def xup(a, b): return (a > b) & (np.roll(a, 1) <= np.roll(b, 1))
def xdn(a, b): return (a < b) & (np.roll(a, 1) >= np.roll(b, 1))


def trend(d, T):
    c = d["c"]
    if T == "e200": return c > d["e200"], c < d["e200"]
    if T == "e100": return c > d["e100"], c < d["e100"]
    if T == "stack": return (d["e50"] > d["e200"]) & (c > d["e200"]), (d["e50"] < d["e200"]) & (c < d["e200"])


def entries(d, fam, p, T):
    up, dn = trend(d, T)
    c, o, h, l, r = d["c"], d["o"], d["h"], d["l"], d["rsi"]
    with np.errstate(invalid="ignore"):
        if fam == "rsi_pb":
            Lv = np.full(len(c), float(p)); return up & xup(r, Lv), dn & xdn(r, 100 - Lv)
        if fam == "breakout":
            return up & (c > d[f"hi{p}"]), dn & (c < d[f"lo{p}"])
        if fam == "sweep":
            return up & (l < d[f"lo{p}"]) & (c > d[f"lo{p}"]) & (c > o), dn & (h > d[f"hi{p}"]) & (c < d[f"hi{p}"]) & (c < o)
        if fam == "bb_revert":
            return up & xup(c, d["bbl"]), dn & xdn(c, d["bbu"])


def sim_one(d, i, dr, k, rr, tx):
    """(randament brut pe pret, indexul barei de iesire). Identic cu lab3.simulate pentru o tranzactie."""
    o, h, l, a = d["o"], d["h"], d["l"], d["atr"]; n = len(o)
    e = o[i + 1]; risk = k * a[i]; sl = e - dr * risk; tp = e + dr * rr * risk
    j1 = min(i + 1 + tx, n)
    hh, ll = h[i + 1:j1], l[i + 1:j1]
    hs = np.flatnonzero(ll <= sl) if dr == 1 else np.flatnonzero(hh >= sl)
    ht = np.flatnonzero(hh >= tp) if dr == 1 else np.flatnonzero(ll <= tp)
    fs = hs[0] if len(hs) else 10 ** 9; ft = ht[0] if len(ht) else 10 ** 9
    if fs <= ft and fs < 10 ** 9: x, jj = sl, fs
    elif ft < 10 ** 9: x, jj = tp, ft
    else: jj = j1 - i - 2; x = d["c"][i + 1 + jj]
    return dr * (x - e) / e, i + 1 + jj


class Ctx:
    def __init__(self, coin):
        self.coin = coin; self._lq = {}

    def liq(self, t):
        k = t // DAY
        if k not in self._lq: self._lq[k] = self.coin.liq(t)
        return self._lq[k]


def net_of(ctx, d, i, dr, k, rr, tx, ms):
    """randament net (pret + funding - cost) pentru intrarea la open-ul barei i+1; None daca lichiditate insuficienta."""
    t0 = int(d["t"][i + 1]); lq = ctx.liq(t0)
    if lq is None or lq < MIN_LIQ or not np.isfinite(d["atr"][i]) or d["atr"][i] <= 0: return None
    g, j = sim_one(d, i, dr, k, rr, tx)
    t1 = int(d["t"][j]) + ms
    f = dr * ctx.coin.fund_long(t0, t1); cost = 2 * FEE + 2 * slip_for(lq)
    return {"gross": g, "fund": f, "cost": cost, "net": g + f - cost, "j": j, "t0": t0, "liq": lq}


def coin_run(sym, mode="run", seed="AM"):
    """mode='mde': doar numarari + dispersie simetrica (fara semn). mode='run': tranzactii + null A/B pe moneda."""
    try:
        coin = Coin(sym)
    except Exception:
        return {}
    if len(coin.rows) < 24 * 60: return {}
    ctx = Ctx(coin); res = {}
    bars = {}
    for tf, ms in BAR.items():
        d = resample(coin.rows, ms)
        if len(d["t"]) > WARM + 20: bars[tf] = prep(d)
    for name, tf, fam, p, T, k, rr, tx, dirs in FIN:
        if mode == "run" and name in SKIP: continue  # sarite fara putere: nu li se calculeaza niciodata randamentul
        if tf not in bars: continue
        d = bars[tf]; ms = BAR[tf]; n = len(d["o"])
        Lb, Sb = entries(d, fam, p, T)
        sig = np.zeros(n, np.int8)
        if dirs in ("long", "both"): sig[Lb] = 1
        if dirs in ("short", "both"): sig[Sb & (sig == 0)] = -1
        idx = np.flatnonzero(sig[WARM:n - 1]) + WARM
        busy = -1; trades = []
        for i in idx:
            if i <= busy: continue
            dr = int(sig[i]); r = net_of(ctx, d, i, dr, k, rr, tx, ms)
            if r is None: continue
            busy = r["j"]
            # aceeasi intrare in directia opusa (pentru null A si pentru dispersia simetrica)
            ro = net_of(ctx, d, i, -dr, k, rr, tx, ms)
            trades.append({"symbol": sym, "t": r["t0"], "dir": dr, "net": r["net"], "gross": r["gross"], "fund": r["fund"],
                           "cost": r["cost"], "liq": r["liq"], "i": int(i), "opp_net": ro["net"], "opp_gross": ro["gross"],
                           "bars": r["j"] - i})
        if mode == "mde":
            res[name] = [{"t": x["t"], "sq": (x["gross"] ** 2 + x["opp_gross"] ** 2) / 2, "dir": x["dir"], "cost": x["cost"]} for x in trades]
            continue
        # null B: aceeasi directie, moment aleatoriu in ACELASI regim de trend (filtrul strategiei), acelasi an, aceeasi moneda
        up, dn = trend(d, T)
        yr = np.array([datetime.fromtimestamp(int(t) / 1000, timezone.utc).year for t in d["t"]])
        valid = np.zeros(n, bool); valid[WARM:n - 1] = True
        valid &= np.isfinite(d["atr"]) & (d["atr"] > 0)
        pools = {}
        rng = random.Random(f"{seed}-{name}-{sym}")
        sumsB = np.zeros(NNULL); cntB = np.zeros(NNULL)
        for x in trades:
            y = datetime.fromtimestamp(x["t"] / 1000, timezone.utc).year
            key = (x["dir"], y)
            if key not in pools:
                m = valid & (up if x["dir"] == 1 else dn) & (yr == y)
                pools[key] = np.flatnonzero(m)
            pool = pools[key]
            if len(pool) == 0: continue
            for r_ in range(NNULL):
                for _try in range(4):
                    j = int(pool[rng.randrange(len(pool))])
                    rb = net_of(ctx, d, j, x["dir"], k, rr, tx, ms)
                    if rb is not None:
                        sumsB[r_] += rb["net"]; cntB[r_] += 1; break
        res[name] = {"trades": trades, "nullB_sum": sumsB.tolist(), "nullB_cnt": cntB.tolist()}
    return res


def coin_mde(sym): return coin_run(sym, "mde")
def coin_full(sym): return coin_run(sym, "run")


def pool_map(fn, half, procs=4):
    from multiprocessing import Pool
    with Pool(procs) as p: return p.map(fn, universe(half), chunksize=4)
