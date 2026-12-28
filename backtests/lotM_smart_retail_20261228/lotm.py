"""Lot M: smart vs retail pe Binance (idee din sectiunea Smart Money / Dumb Money a lui Mihai).
Zilnic la 00:00 UTC: D = ln(raport long/short POZITII top traderi) - ln(raport long/short CONTURI, toti utilizatorii).
z = (D - media D pe 30 de zile anterioare) / abaterea lor standard. |z| >= ZT -> URMAM top traderii fata de retail
(z > 0 -> long, z < 0 -> short). Intrare la 01:00 UTC (o ora de siguranta). M1: iesire dupa 24h; M2: dupa 72h.
O pozitie pe moneda (72h). Reguli: preinregistrare-lotM.md."""
import math, os, statistics, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa
import metrics  # noqa

ZT = float(os.environ.get("M_Z", "1.5"))
HZ = {"24": 24 * H, "72": 72 * H}


def events(sym):
    m = metrics.metrics(sym, fetch=False)
    if not m: return []
    Dv = {r[0]: math.log(r[4]) - math.log(r[5]) for r in m if r[0] % DAY == 0 and r[4] and r[5] and r[4] > 0 and r[5] > 0}
    c = Coin(sym); out = []; busy = 0
    for t in sorted(Dv):
        prev = [Dv[t - k * DAY] for k in range(1, 31) if t - k * DAY in Dv]
        if len(prev) < 25: continue
        sd = statistics.pstdev(prev)
        if sd <= 0: continue
        z = (Dv[t] - sum(prev) / len(prev)) / sd
        if abs(z) < ZT: continue
        e0 = t + H
        if e0 < busy: continue
        ev = c.event(t, e0, 1 if z > 0 else -1, HZ, z=z)
        if ev: out.append(ev); busy = e0 + 72 * H
    return out
