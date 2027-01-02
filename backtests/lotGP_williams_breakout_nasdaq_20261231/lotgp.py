"""Lot GP (31 dec. 2026, corectia lui Mihai dupa revizionarea videoclipului Algovibes): regula Larry Williams pe Nasdaq NU e
calendaristica, ci VOLATILITY BREAKOUT: cumpara la open + 0,5 x range-ul zilei de ieri, short la open - 0,5 x range, iesire la inchidere.
Date: indicele Nasdaq 100 (HistData NSXUSD 1m, aceleasi sesiuni 09:30-16:00 ca in lotul GK, 2010-2026, bare de 5m).
Reguli fixate (videoclipul nu da toate detaliile; declarate inainte de date):
  - "Ziua" = sesiunea regulata 09:30-16:00 ET (sesiunea de zi a lui Williams). Range de ieri = high - low al sesiunii anterioare
    (sesiunea anterioara trebuie sa fie la cel mult 4 zile calendaristice).
  - Ordine stop: long la open + 0,5R_ieri, short la open - 0,5R_ieri. Primul nivel atins intra (max. o tranzactie pe zi, fara
    inversare). Intrare la nivel (sau la open-ul barei daca bara deschide dincolo de nivel). Daca o bara de 5m atinge ambele niveluri
    si nu se stie ordinea -> ziua se sare (declarat).
  - Fara stop, fara tinta; iesire la close-ul barei 15:55-16:00.
  - Costuri: 1,5 bp pe picior (comision + spread + slippage la ordin stop), ca in GK.
Unitate: randament net % pe tranzactie (si puncte de indice, descriptiv). H1 = ambele directii (regula din video). Long/short descriptiv."""
import os, sys, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotGK_nasdaq_algovibes_20261231"))
from nqdata import sessions  # noqa
COST_LEG = 0.00015; K = 0.5; NPERM = 1000


def _d(x):
    s = str(x); return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def trades(S=None, k=K):
    S = S or sessions(); out = []; amb = 0
    for (d0, B0), (d1, B1) in zip(S, S[1:]):
        if (_d(d1) - _d(d0)).days > 4: continue
        rng = max(b[1] for b in B0) - min(b[2] for b in B0)
        if rng <= 0: continue
        o = B1[0][0]; up, dn = o + k * rng, o - k * rng; t = None
        for j, (bo, bh, bl, bc) in enumerate(B1):
            hu, hd = bh >= up, bl <= dn
            if hu and hd:
                if j > 0 and bo >= up: t = (1, bo, j)
                elif j > 0 and bo <= dn: t = (-1, bo, j)
                else: amb += 1; t = "amb"
                break
            if hu: t = (1, max(up, bo) if j > 0 else up, j); break
            if hd: t = (-1, min(dn, bo) if j > 0 else dn, j); break
        if t is None or t == "amb": continue
        dirn, px, j = t; ex = B1[-1][3]; g = dirn * (ex / px - 1)
        out.append({"d": _d(d1), "dir": dirn, "gross": g, "net": g - 2 * COST_LEG, "pts": dirn * (ex - px), "px": px, "rng_pct": rng / o})
    return out, amb
