"""Lot AN: pozitivele din runda 1 „ochi noi" (22 dec. 2026, trader-lab/lab.py), pe universul NEVAZUT A.
S2 Fib 1h: dupa un pivot nou (3 bare stanga/dreapta) cu impuls > 2 ATR(1h) fata de pivotul opus anterior,
ordin LIMITA la retragerea 0,618; stop dincolo de pivotul opus (0,1 ATR), TP la pivotul nou; limita valabila 24 bare;
filtru de trend = EMA200 pe 4h (DOAR bara 4h inchisa — in lab.py era copiata pe barele 1h ale aceluiasi 4h,
adica vedea inchiderea viitoare). Testul primar: doar SHORT (partea raportata pozitiva pe 22 dec.).
L1 Trend D: inchidere sub minimul de 55 zile si sub EMA100 -> short (simetric long), stop 3 ATR care urmareste
inchiderea la 3 ATR, fara TP. Iesirile si umplerile: identic cu lab.run. Costuri/funding/lichiditate: evkit.
Reguli: preinregistrare-lotAN.md."""
import os, sys, random, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotAM_ochinoi_20261229"))
from lotam import resample, rma, Ctx, BAR, WARM, NNULL, WEEK, week_key  # noqa
from evkit import *  # noqa

NAMES = ["S2", "L1"]


def ind(d):
    o, h, l, c = d["o"], d["h"], d["l"], d["c"]
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    d["atr"] = rma(tr, 14)
    for n in (100, 200): d[f"e{n}"] = pd.Series(c).ewm(span=n, adjust=False).mean().values
    H_, L_ = pd.Series(h), pd.Series(l)
    d["hi55"] = H_.rolling(55).max().shift(1).values; d["lo55"] = L_.rolling(55).min().shift(1).values
    return d


def s2_signals(d, t4, e4):
    """lista (i, dr, sl, tp, limit). e200 pe 4h: valoarea ultimei bare 4h INCHISE inainte de inchiderea barei 1h i."""
    h, l, c, a, t = d["h"], d["l"], d["c"], d["atr"], d["t"]; n = len(c)
    ph = np.full(n, np.nan); pl = np.full(n, np.nan)
    for j in range(3, n - 3):
        if h[j] == h[j - 3:j + 4].max() and h[j] > h[j - 3:j].max(): ph[j + 3] = h[j]
        if l[j] == l[j - 3:j + 4].min() and l[j] < l[j - 3:j].min(): pl[j + 3] = l[j]
    lastPH = pd.Series(ph).ffill().values; lastPL = pd.Series(pl).ffill().values
    # bara 4h inchisa: cea cu t4 + 4H <= t1h + H (inchiderea barei 1h)
    k = np.searchsorted(t4 + 4 * H, t + H, side="right") - 1
    tr4 = np.where(k >= 0, e4[np.clip(k, 0, None)], np.nan)
    sig = {}
    d["_tr4"] = tr4
    for i in range(1, n):
        if not np.isfinite(tr4[i]) or not np.isfinite(a[i]): continue
        if not np.isnan(ph[i]) and not np.isnan(lastPL[i - 1]) and c[i] > tr4[i] and ph[i] - lastPL[i - 1] > 2 * a[i]:
            P, L = ph[i], lastPL[i - 1]; sig[i] = (1, L - 0.1 * a[i], P, P - 0.618 * (P - L))
        elif not np.isnan(pl[i]) and not np.isnan(lastPH[i - 1]) and c[i] < tr4[i] and lastPH[i - 1] - pl[i] > 2 * a[i]:
            P, Hh = pl[i], lastPH[i - 1]; sig[i] = (-1, Hh + 0.1 * a[i], P, P + 0.618 * (Hh - P))
    return sig


def manage(d, i0, dr, e, sl, tp, trail=None):
    """pozitie deschisa la bara i0 la pretul e; intoarce (pret_iesire, bara_iesire). Identic cu lab.run."""
    o, h, l, c, a = d["o"], d["h"], d["l"], d["c"], d["atr"]; n = len(c)
    for i in range(i0, n):
        x = None
        if dr == 1:
            if l[i] <= sl: x = min(o[i], sl) if i > i0 else sl
            elif tp is not None and h[i] >= tp: x = max(o[i], tp) if i > i0 else tp
        else:
            if h[i] >= sl: x = max(o[i], sl) if i > i0 else sl
            elif tp is not None and l[i] <= tp: x = min(o[i], tp) if i > i0 else tp
        if x is None and i == n - 1: x = c[i]
        if x is not None: return x, i
        if trail: sl = max(sl, c[i] - trail * a[i]) if dr == 1 else min(sl, c[i] + trail * a[i])
    return c[-1], n - 1


def fill_s2(d, i, s):
    """ordinul limita pus dupa bara i; intoarce (bara_umplere, pret) sau None."""
    dr, sl, tp, lim = s; o, h, l = d["o"], d["h"], d["l"]; n = len(o)
    for j in range(i + 1, min(i + 25, n)):
        if (dr == 1 and l[j] <= lim) or (dr == -1 and h[j] >= lim):
            return j, (min(o[j], lim) if dr == 1 else max(o[j], lim))
    return None


def finish(ctx, d, j, e, dr, x, jx, ms, liq):
    t0 = int(d["t"][j]); t1 = int(d["t"][jx]) + ms
    g = dr * (x - e) / e; f = dr * ctx.coin.fund_long(t0, t1); cost = 2 * FEE + 2 * slip_for(liq)
    return {"gross": g, "fund": f, "cost": cost, "net": g + f - cost, "jx": jx, "t0": t0, "liq": liq}


def mirror_s2(s, cc):
    dr, sl, tp, lim = s
    return (-dr, 2 * cc - sl, 2 * cc - tp, 2 * cc - lim)


def run_s2(ctx, d, sig, only_short=True):
    """tranzactii fara suprapunere; pentru fiecare: si rezultatul oglindit (null A) la acelasi moment."""
    out = []; busy = -1
    for i in sorted(sig):
        if i <= busy: continue
        s = sig[i]
        if only_short and s[0] != -1: continue
        f = fill_s2(d, i, s)
        if f is None: busy = min(i + 24, len(d["o"]) - 1); continue
        j, e = f; lq = ctx.liq(int(d["t"][j]))
        if lq is None or lq < MIN_LIQ: busy = j; continue
        x, jx = manage(d, j, s[0], e, s[1], s[2])
        r = finish(ctx, d, j, e, s[0], x, jx, H, lq)
        busy = jx
        so = mirror_s2(s, d["c"][i]); fo = fill_s2(d, i, so); ro = None
        if fo is not None:
            jo, eo = fo; xo, jxo = manage(d, jo, so[0], eo, so[1], so[2])
            ro = finish(ctx, d, jo, eo, so[0], xo, jxo, H, ctx.liq(int(d["t"][jo])) or lq)
        out.append({"t": r["t0"], "dir": s[0], "net": r["net"], "gross": r["gross"], "fund": r["fund"], "cost": r["cost"],
                    "liq": lq, "bars": jx - j, "opp_net": ro["net"] if ro else 0.0, "opp_gross": ro["gross"] if ro else 0.0,
                    "opp_filled": ro is not None, "i": int(i), "slf": s[1] / e - 1, "tpf": s[2] / e - 1})
    return out


def run_l1(ctx, d):
    c, a = d["c"], d["atr"]; n = len(c); out = []; busy = -1
    for i in range(WARM, n - 1):
        if i <= busy or not np.isfinite(a[i]): continue
        dr = 1 if (c[i] > d["hi55"][i] and c[i] > d["e100"][i]) else (-1 if (c[i] < d["lo55"][i] and c[i] < d["e100"][i]) else 0)
        if not dr: continue
        lq = ctx.liq(int(d["t"][i + 1]))
        if lq is None or lq < MIN_LIQ: continue
        e = d["o"][i + 1]
        x, jx = manage(d, i + 1, dr, e, c[i] - dr * 3 * a[i], None, trail=3)
        r = finish(ctx, d, i + 1, e, dr, x, jx, DAY, lq); busy = jx
        xo, jxo = manage(d, i + 1, -dr, e, c[i] + dr * 3 * a[i], None, trail=3)
        ro = finish(ctx, d, i + 1, e, -dr, xo, jxo, DAY, lq)
        out.append({"t": r["t0"], "dir": dr, "net": r["net"], "gross": r["gross"], "fund": r["fund"], "cost": r["cost"],
                    "liq": lq, "bars": jx - i - 1, "opp_net": ro["net"], "opp_gross": ro["gross"], "opp_filled": True, "i": int(i),
                    "slf": (c[i] - dr * 3 * a[i]) / e - 1})
    return out


def null_b(ctx, d, trades, regime_up, regime_dn, ms, kind, seed):
    """aceeasi directie si geometrie (stop/TP in % fata de intrare), intrare la piata pe un moment aleatoriu din
    acelasi an si aceeasi moneda, ales doar dintre barele in care filtrul de trend al strategiei e indeplinit."""
    n = len(d["o"]); yr = np.array([datetime.fromtimestamp(int(t) / 1000, timezone.utc).year for t in d["t"]])
    valid = np.zeros(n, bool); valid[WARM:n - 1] = True; valid &= np.isfinite(d["atr"])
    pools = {}; rng = random.Random(seed); sums = np.zeros(NNULL); cnt = np.zeros(NNULL)
    for x in trades:
        y = datetime.fromtimestamp(x["t"] / 1000, timezone.utc).year; key = (x["dir"], y)
        if key not in pools: pools[key] = np.flatnonzero(valid & (regime_up if x["dir"] == 1 else regime_dn) & (yr == y))
        pool = pools[key]
        if len(pool) == 0: continue
        for r_ in range(NNULL):
            for _ in range(4):
                j = int(pool[rng.randrange(len(pool))]); lq = ctx.liq(int(d["t"][j + 1]))
                if lq is None or lq < MIN_LIQ: continue
                e = d["o"][j + 1]; dr = x["dir"]
                if kind == "S2": xx, jx = manage(d, j + 1, dr, e, e * (1 + x["slf"]), e * (1 + x["tpf"]))
                else: xx, jx = manage(d, j + 1, dr, e, e * (1 + x["slf"]), None, trail=3)
                rb = finish(ctx, d, j + 1, e, dr, xx, jx, ms, lq); sums[r_] += rb["net"]; cnt[r_] += 1; break
    return {"nullB_sum": sums.tolist(), "nullB_cnt": cnt.tolist()}


def coin_run(sym, mode="run", seed="AN"):
    try:
        coin = Coin(sym)
    except Exception:
        return {}
    if len(coin.rows) < 24 * 60: return {}
    ctx = Ctx(coin); res = {}
    d1 = {"t": np.array([r[0] for r in coin.rows], dtype=np.int64)}
    arr = np.array([r[1:5] for r in coin.rows], dtype=float)
    ok = arr[:, 0] > 0
    d1 = {"t": d1["t"][ok], "o": arr[ok, 0], "h": arr[ok, 1], "l": arr[ok, 2], "c": arr[ok, 3]}
    d4 = resample(coin.rows, 4 * H)
    if len(d1["t"]) > WARM * 4 and len(d4["t"]) > WARM:
        d1 = ind(d1); e4 = pd.Series(d4["c"]).ewm(span=200, adjust=False).mean().to_numpy(copy=True)
        e4[:WARM] = np.nan
        sig = s2_signals(d1, d4["t"], e4)
        res["S2"] = run_s2(ctx, d1, sig, only_short=True)
        if mode == "run":
            res["S2_both_descr"] = run_s2(ctx, d1, sig, only_short=False)
            tr4 = d1["_tr4"]
            with np.errstate(invalid="ignore"):
                res["S2_nullB"] = null_b(ctx, d1, res["S2"], d1["c"] > tr4, d1["c"] < tr4, H, "S2", f"{seed}-S2-{sym}")
    dd = resample(coin.rows, DAY)
    # L1 SARIT inainte de rezultate (MDE 3-3,5%, coada structurala): in modul 'run' nu i se calculeaza randamentul
    if mode == "mde" and len(dd["t"]) > WARM + 20:
        dd = ind(dd); res["L1"] = run_l1(ctx, dd)
    if mode == "mde":
        return {k: [{"t": x["t"], "sq": (x["gross"] ** 2 + x["opp_gross"] ** 2) / 2, "dir": x["dir"], "cost": x["cost"]} for x in v]
                for k, v in res.items()}
    for k in list(res):
        if isinstance(res[k], list):
            for x in res[k]: x["symbol"] = sym
    return res


def coin_mde(sym): return coin_run(sym, "mde")
def coin_full(sym): return coin_run(sym, "run")


def pool_map(fn, half, procs=4):
    from multiprocessing import Pool
    with Pool(procs) as p: return p.map(fn, universe(half), chunksize=4)
