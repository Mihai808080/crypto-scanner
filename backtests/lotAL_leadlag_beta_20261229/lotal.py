"""Lot AL: recuperarea intarzierii fata de beta, BTC -> altcoin pe 1h (idee de la Mihai, 29 dec.).
Diferit de lotul N (care intra pe TOATE altcoin-urile): aici intram DOAR pe cele care, in ora miscarii BTC, au facut
mai putin de jumatate din miscarea asteptata dupa beta lor istoric fata de BTC.
Eveniment: bara 1h BTCUSDT (perpetuu) cu |close/open - 1| >= 2% (bara t, inchisa).
Beta: OLS al randamentului barei altcoin-ului pe cel al BTC, pe cele 720 de bare 1h ANTERIOARE lui t (>= 500 comune).
Asteptat = beta * r_btc(t); captura = r_alt(t) / asteptat. Ramas in urma: beta >= 0,3 si captura < 0,5.
Control: captura >= 0,5 (aceleasi evenimente). Intrare la open-ul barei t+1 IN DIRECTIA BTC.
AL1: iesire dupa 1h; AL2: dupa 4h. O pozitie pe moneda (pauza 5h). Fara BTC. Lichiditate >= $10 mil.
Costuri/funding: evkit. Reguli: preinregistrare-lotAL.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa

T = 0.02; WIN = 720; MINN = 500; BETA_MIN = 0.3; CAP = 0.5
HZ = {"1": H, "4": 4 * H}
_btc = {}


def btc():
    if not _btc:
        for r in data.klines("BTCUSDT"):
            if r[0] < END_MS and r[1] > 0: _btc[r[0]] = r[4] / r[1] - 1
    return _btc


def events(sym):
    if sym == "BTCUSDT": return []
    c = Coin(sym)
    if len(c.rows) < 24 * 40: return []
    B = btc()
    ts = [r[0] for r in c.rows if r[1] > 0 and r[0] in B]
    ra = {r[0]: r[4] / r[1] - 1 for r in c.rows if r[1] > 0}
    # sume prefix pe barele comune, pentru beta pe fereastra anterioara
    sx = [0.0]; sy = [0.0]; sxx = [0.0]; sxy = [0.0]
    for t in ts:
        x, y = B[t], ra[t]
        sx.append(sx[-1] + x); sy.append(sy[-1] + y); sxx.append(sxx[-1] + x * x); sxy.append(sxy[-1] + x * y)
    idx = {t: i for i, t in enumerate(ts)}
    out = []; busy = 0
    import bisect
    for i, t in enumerate(ts):
        rb = B[t]
        if abs(rb) < T or t < busy: continue
        lo = bisect.bisect_left(ts, t - WIN * H)
        n = i - lo
        if n < MINN: continue
        mx = (sx[i] - sx[lo]) / n; my = (sy[i] - sy[lo]) / n
        vx = (sxx[i] - sxx[lo]) / n - mx * mx
        if vx <= 0: continue
        beta = ((sxy[i] - sxy[lo]) / n - mx * my) / vx
        if beta < BETA_MIN: continue
        exp = beta * rb; cap = ra[t] / exp
        d = 1 if rb > 0 else -1
        grp = "LAG" if cap < CAP else "CTRL"
        ev = c.event(t, t + H, d, HZ, grp=grp, beta=beta, cap=cap, gap=d * (exp - ra[t]), btc=rb)
        if ev: out.append(ev); busy = t + H + 4 * H
    return out


if __name__ == "__main__":
    for s in universe("A")[:5]:
        ev = events(s); print(s, len(ev), sum(e["grp"] == "LAG" for e in ev))
