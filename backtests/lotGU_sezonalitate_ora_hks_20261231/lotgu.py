"""Lot GU (31 dec. 2026, idee proprie): periodicitatea intraday Heston-Korajczyk-Sadka (2010) pe perpetuele crypto.
Scor la ora t pentru moneda i = media randamentelor orare ale monedei la ACEEASI ora UTC in ultimele L zile (decalaje 24, 48, ..., 24L ore;
min. 0,75 L valori). In fiecare ora: long decila de sus, short decila de jos (ponderi egale), tinute 1h (close t-1 -> close t).
H1: L = 20 zile. Cost: recompunere completa in fiecare ora = 2 picioare x dus-intors (0,05% comision + 0,02% slippage) x 2 = 0,28%/ora.
Null: acelasi portofoliu cu scorul de la ora opusa (t + 12h, aceleasi zile) = efectul generic de momentum/reversal pe 20 de zile.
Univers: perpetuele A din perp_univ (fara core-12), lichiditate mediana pe 30 de zile anterioare >= $10M/zi, min. 30 de monede pe ora.
Reguli: preinregistrare-lotGU.md."""
import os, sys, json, gzip, glob, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); C = os.path.join(REPO, "backtests", "perp_univ", ".cache"); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
COST = 2 * 2 * (0.0005 + 0.0002)


def panel():
    import evkit
    from backtests.search import hypotheses as H
    syms = [s for s in evkit.universe("A") if s not in H.SYMBOLS]
    data = {}
    for s in syms:
        p = os.path.join(C, f"k_{s}.json.gz")
        if not os.path.exists(p): continue
        k = json.load(gzip.open(p, "rt"))
        if len(k) > 24 * 60: data[s] = k
    t0 = min(k[0][0] for k in data.values()); t1 = max(k[-1][0] for k in data.values())
    T = (t1 - t0) // 3600000 + 1; N = len(data); names = sorted(data)
    close = np.full((T, N), np.nan); qv = np.zeros((T, N))
    for j, s in enumerate(names):
        for r in data[s]:
            i = (r[0] - t0) // 3600000; close[i, j] = r[4]; qv[i, j] = r[5]
    return t0, names, close, qv


def build(L=20):
    t0, names, close, qv = panel(); T, N = close.shape
    R = np.full_like(close, np.nan); R[1:] = close[1:] / close[:-1] - 1
    R[~np.isfinite(R)] = np.nan; R[np.abs(R) > 0.5] = np.nan   # bare corupte
    # lichiditate: volum zilnic, mediana ultimelor 30 de zile ANTERIOARE
    D = T // 24; dv = qv[: D * 24].reshape(D, 24, N).sum(1)
    liq = np.full((D, N), np.nan)
    for d in range(30, D): liq[d] = np.median(dv[d - 30:d], axis=0)
    def score(off):
        S = np.zeros_like(R); cnt = np.zeros_like(R)
        for k in range(1, L + 1):
            lag = 24 * k - off
            sh = np.full_like(R, np.nan); sh[lag:] = R[:-lag]
            ok = np.isfinite(sh); S[ok] += sh[ok]; cnt += ok
        out = S / np.where(cnt > 0, cnt, 1); out[cnt < 0.75 * L] = np.nan; return out
    return t0, names, R, liq, score(0), score(12)


def portfolio(R, liq, S):
    T, N = R.shape; out = []
    for t in range(24 * 31, T):
        d = t // 24
        if d >= liq.shape[0]: break
        ok = np.isfinite(S[t]) & np.isfinite(R[t]) & (liq[d] >= 10e6)
        if ok.sum() < 30: continue
        idx = np.where(ok)[0]; s = S[t, idx]; q = max(1, len(idx) // 10); o = np.argsort(s)
        lo, hi = idx[o[:q]], idx[o[-q:]]
        out.append((t, float(R[t, hi].mean() - R[t, lo].mean()), len(idx)))
    return out
