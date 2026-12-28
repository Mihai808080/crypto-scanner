"""Lot AC: volatilitate scazuta -> breakout directional cu confirmare de volum, pe bare de 4h (idee de la Mihai).
Lotul Q (aceeasi regula pe daily) a fost sarit fara rulare: doar 409 evenimente, MDE 3,8-6,3%. Pe 4h, aceleasi definitii
in numar de bare dau de cateva ori mai multe evenimente. Bare 4h UTC (00/04/08/12/16/20) din bare 1h complete.
Compresie: volatilitatea realizata pe 10 bare (abaterea standard a randamentelor 4h log) e in cele mai joase PCT% din
valorile ei pe ultimele 180 de bare (30 de zile; minim 120 de valori), masurata la bara dinaintea breakout-ului.
Breakout: close-ul barei > maximul high-urilor din cele 20 de bare anterioare -> LONG; < minimul low-urilor -> SHORT.
Volum: volumul barei >= VM x media volumului din cele 20 de bare anterioare.
Intrare la open-ul barei 4h urmatoare. AC1: iesire dupa 24h; AC2: dupa 48h. O pozitie pe moneda (48h).
Lichiditate >= $10 mil. Reguli: preinregistrare-lotAC.md."""
import math, os, statistics, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa

PCT = float(os.environ.get("AC_PCT", "0.3")); VM = float(os.environ.get("AC_VM", "1.5"))
B4 = 4 * H
HZ = {"24": 24 * H, "48": 48 * H}


def bars4(c):
    d = {}
    for r in c.rows:
        k = r[0] // B4 * B4
        if k not in d: d[k] = [r[1], r[2], r[3], r[4], r[5], 1]
        else:
            x = d[k]; x[1] = max(x[1], r[2]); x[2] = min(x[2], r[3]); x[3] = r[4]; x[4] += r[5]; x[5] += 1
    return [(k, *v[:5]) for k, v in sorted(d.items()) if v[5] == 4]


def events(sym):
    c = Coin(sym); D = bars4(c)
    if len(D) < 220: return []
    lr = [None] + [math.log(D[i][4] / D[i - 1][4]) if D[i][0] - D[i - 1][0] == B4 and D[i - 1][4] > 0 else None for i in range(1, len(D))]
    rv = [None] * len(D)
    for i in range(10, len(D)):
        w = lr[i - 9:i + 1]
        if None not in w: rv[i] = statistics.pstdev(w)
    out = []; busy = 0
    for i in range(200, len(D)):
        t = D[i][0]
        if t < busy or t >= END_MS or rv[i - 1] is None: continue
        hist = [x for x in rv[i - 180:i - 1] if x is not None]
        if len(hist) < 120 or sum(x < rv[i - 1] for x in hist) / len(hist) > PCT: continue
        prev = D[i - 20:i]
        if prev[0][0] != t - 20 * B4: continue
        hi = max(x[2] for x in prev); lo = min(x[3] for x in prev); vavg = sum(x[5] for x in prev) / 20
        cl, vol = D[i][4], D[i][5]
        if vol < VM * vavg: continue
        d = 1 if cl > hi else (-1 if cl < lo else 0)
        if not d: continue
        e0 = t + B4
        ev = c.event(t, e0, d, HZ, rvp=rv[i - 1])
        if ev: out.append(ev); busy = e0 + 48 * H
    return out


if __name__ == "__main__":
    import json
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    tot = sum(len(events(s)) for s in universe("A")[:n])
    print(json.dumps({"coins": n, "events": tot, "PCT": PCT, "VM": VM}))
