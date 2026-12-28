"""Lot I: perechi cointegrate, market-neutral (idee de la Mihai). Reguli: preinregistrare-lotI.md.
Zilnic UTC din bare 1h. La fiecare 30 de zile: formare pe 90 de zile, monede cu mediana volumului zilnic pe 30 de zile
>= $50 mil (prag din costuri: slippage 0,05%). Perechi: corelatia randamentelor zilnice >= 0,7, regresie
log A = a + b log B (b intre 0,2 si 5), test Dickey-Fuller pe rezidu (t < -3,37); cele mai bune 20 dupa t,
fiecare moneda in cel mult 2 perechi. Tranzactionare in urmatoarele 30 de zile: z = rezidu / sd(formare);
intrare cand |z| >= 2 (la close), executie la open-ul zilei urmatoare; iesire cand z trece prin 0, |z| >= 4 (stop)
sau la sfarsitul ferestrei. Pozitie: $1/(1+b) din A contra $b/(1+b) din B (notional brut 1)."""
import bisect, json, math, os, sys
from datetime import datetime, timezone
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import data  # noqa

DAY = 86400000
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
FORM, TRADE, ZIN, ZSTOP = 90, 30, 2.0, 4.0
NPAIRS, MAXPER, CORR_MIN, DF_CRIT, BMIN, BMAX = 40, 3, 0.6, -2.9, 0.2, 5.0   # relaxat DOAR dupa numar (454 la 20/2/0,7/-3,37/$50M)
MIN_LIQ = 20e6   # relaxat DOAR dupa numar; slippage 0,10% -> cost dus-intors ~0,3%
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def universe(half="A"):
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]


def load(sym):
    d = {}
    for r in data.klines(sym):
        if r[0] >= END_MS: continue
        k = (r[0] // DAY) * DAY
        if k not in d: d[k] = [r[1], r[4], r[5], 1]
        else: x = d[k]; x[1] = r[4]; x[2] += r[5]; x[3] += 1
    f = data.funding(sym)
    return sym, {k: v[:3] for k, v in d.items() if v[3] >= 20}, [x[0] for x in f], [x[1] for x in f]


def build(loaded):
    syms = [s for s, d, _, _ in loaded if d]
    t0 = min(min(d) for _, d, _, _ in loaded if d); T = (END_MS - t0) // DAY
    O = np.full((T, len(syms)), np.nan); C = O.copy(); V = O.copy(); fund = {}
    j = 0
    for s, d, ft, fr in loaded:
        if not d: continue
        for k, (o, c, v) in d.items():
            i = (k - t0) // DAY
            if 0 <= i < T: O[i, j], C[i, j], V[i, j] = o, c, v
        fund[j] = (ft, fr); j += 1
    return syms, t0, O, C, V, fund


def df_t(e):
    de = np.diff(e); x = e[:-1]
    g = (x @ de) / (x @ x); res = de - g * x
    se = math.sqrt((res @ res) / (len(de) - 1) / (x @ x))
    return g / se


def select(C, V, f):
    win = C[f - FORM:f]
    ok = np.where(~np.isnan(win).any(axis=0))[0]
    liq = np.nanmedian(V[f - 30:f], axis=0)
    elig = [j for j in ok if liq[j] >= MIN_LIQ and (win[:, j] > 0).all()]
    if len(elig) < 2: return [], liq
    L = np.log(win[:, elig]); R = np.diff(L, axis=0)
    cor = np.corrcoef(R.T)
    cand = []
    for a in range(len(elig)):
        for b in range(a + 1, len(elig)):
            if cor[a, b] < CORR_MIN: continue
            best = None
            for y, x in ((a, b), (b, a)):
                X = np.vstack([np.ones(FORM), L[:, x]]).T
                al, be = np.linalg.lstsq(X, L[:, y], rcond=None)[0]
                if not (BMIN <= be <= BMAX): continue
                e = L[:, y] - al - be * L[:, x]
                t = df_t(e)
                if best is None or t < best[0]: best = (t, elig[y], elig[x], al, be, float(np.std(e, ddof=1)))
            if best and best[0] < DF_CRIT: cand.append(best)
    cand.sort(); used = {}; out = []
    for c in cand:
        if used.get(c[1], 0) >= MAXPER or used.get(c[2], 0) >= MAXPER: continue
        out.append(c); used[c[1]] = used.get(c[1], 0) + 1; used[c[2]] = used.get(c[2], 0) + 1
        if len(out) == NPAIRS: break
    return out, liq


def fsum(fund, j, a, b):
    ft, fr = fund[j]; return sum(fr[bisect.bisect_right(ft, a):bisect.bisect_right(ft, b)])


def trades(syms, t0, O, C, V, fund):
    T = C.shape[0]; out = []
    for f in range(FORM, T - 1, TRADE):
        pairs, liq = select(C, V, f)
        last = min(f + TRADE, T - 1) - 1
        for tstat, ja, jb, al, be, sd in pairs:
            wa, wb = 1 / (1 + be), be / (1 + be)
            pos = None; t = f
            while t <= last:
                ca, cb = C[t, ja], C[t, jb]
                if np.isnan(ca) or np.isnan(cb):
                    if pos:   # date lipsa: iesire la ultimul close cunoscut
                        k = t - 1
                        out.append(close(pos, C[k, ja], C[k, jb], k, "gap_date", t0, fund, ja, jb, wa, wb, liq)); pos = None
                    break
                z = (math.log(ca) - al - be * math.log(cb)) / sd
                nxt = t + 1
                if pos is None:
                    if abs(z) >= ZIN and t < last and not (np.isnan(O[nxt, ja]) or np.isnan(O[nxt, jb])):
                        pos = {"d": -1 if z > 0 else 1, "z0": z, "ia": O[nxt, ja], "ib": O[nxt, jb], "ti": nxt, "tstat": tstat}
                        t = nxt; continue
                else:
                    why = "zero" if z * pos["z0"] <= 0 else "stop" if abs(z) >= ZSTOP else "end" if t == last else None
                    if why:
                        pa, pb = (O[nxt, ja], O[nxt, jb]) if not (np.isnan(O[nxt, ja]) or np.isnan(O[nxt, jb])) else (ca, cb)
                        out.append(close(pos, pa, pb, nxt, why, t0, fund, ja, jb, wa, wb, liq)); pos = None
                t += 1
    for x in out: x["pair"] = syms[x["ja"]] + "/" + syms[x["jb"]]
    return out


def close(pos, pa, pb, k, why, t0, fund, ja, jb, wa, wb, liq):
    ti = t0 + pos["ti"] * DAY; to = t0 + k * DAY
    u = wa * (pa / pos["ia"] - 1) - wb * (pb / pos["ib"] - 1)
    fu = -wa * fsum(fund, ja, ti, to) + wb * fsum(fund, jb, ti, to)
    cost = 2 * FEE + 2 * (wa * slip_for(liq[ja]) + wb * slip_for(liq[jb]))
    d = pos["d"]
    return {"ja": int(ja), "jb": int(jb), "dir": d, "entry_ts": ti, "exit_ts": to, "days": (to - ti) // DAY, "reason": why,
            "u": u, "fu": fu, "cost": cost, "gross": d * u, "fund": d * fu, "net": d * (u + fu) - cost,
            "liq_min": float(min(liq[ja], liq[jb])), "z0": pos["z0"], "tstat": pos["tstat"]}


def run(half="A", procs=4):
    from multiprocessing import Pool
    with Pool(procs) as p: loaded = p.map(load, universe(half))
    return trades(*build(loaded))
