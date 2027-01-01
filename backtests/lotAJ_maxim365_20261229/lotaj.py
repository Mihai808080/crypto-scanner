"""Lot AJ: continuare la maximul / minimul pe 365 de zile (ancorare; "52-week high" din literatura pe actiuni), pe
altcoin-uri (perpetue Binance, jumatatea A; seiful B doar la confirmare). Inchideri zilnice UTC din bare 1h complete.
AJ1: inchiderea zilei D > maximul inchiderilor din cele 365 de zile anterioare -> LONG.
AJ2: inchiderea zilei D < minimul inchiderilor din cele 365 de zile anterioare -> SHORT.
Cere >= 365 de zile cu inchidere inainte de D. Intrare la open-ul primei bare din D+1, iesire fixa dupa 7 zile (168h).
Pauza: aceeasi moneda si directie nu mai da semnal pana la iesire. Fara BTC si ETH.
Costuri/funding: evkit, lichiditate >= $10 mil. Reguli: preinregistrare-lotAJ.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa
EXCL = {"BTCUSDT", "ETHUSDT"}
LB = int(os.environ.get("AJ_LB", "365")); HOLD = 7 * 24 * H


def events(sym):
    if sym in EXCL: return []
    c = Coin(sym)
    if len(c.rows) < 24 * (LB + 10): return []
    byd = {}
    for r in c.rows: byd.setdefault(r[0] // DAY, []).append(r)
    days = [d for d in sorted(byd) if len(byd[d]) == 24]
    cl_ = [byd[d][-1][4] for d in days]
    out = []; nxt = {1: 0, -1: 0}
    from collections import deque
    for i in range(LB, len(days)):
        d = days[i]
        win = [cl_[j] for j in range(i - LB, i) if d - days[j] <= LB]
        if len(win) < LB * 0.95: continue
        if cl_[i] > max(win): dr = 1
        elif cl_[i] < min(win): dr = -1
        else: continue
        e0 = (d + 1) * DAY
        if e0 < nxt[dr]: continue
        e = c.event(d * DAY, e0, dr, {"1": HOLD}, kind="AJ1" if dr == 1 else "AJ2")
        if e: out.append(e); nxt[dr] = e0 + HOLD
    return out


if __name__ == "__main__":
    for s in universe("A")[:4]:
        ev = events(s); print(s, sum(e["kind"] == "AJ1" for e in ev), sum(e["kind"] == "AJ2" for e in ev))
