"""Lot T: momentum intraday fata de VWAP-ul zilnic, pe altcoin-urile nevazute (jumatatea A). Ipoteza a aparut din lotul R
(pe BTC/ETH, fade-ul abaterilor de la VWAP a pierdut: abaterile continua) si e testata aici pe ALTE date.
Ratiune economica: momentum intraday (fluxuri care se executa pe parcursul zilei, ordine mari sparte in bucati, stop-uri
si lichidari care alimenteaza miscarea). Regula e oglinda exacta a lotului R: aceeasi constructie de VWAP si acelasi
semnal (prima bara 04:00-20:00 UTC cu |close/VWAP - 1| >= 0,5 x sigma zilnic pe 30 de zile), dar directia URMEAZA
abaterea. Iesire: la open-ul barei de dupa primul close care revine la VWAP (sau il trece), altfel la 00:00 UTC.
Lichiditate >= $10 mil. Reguli: preinregistrare-lotT.md."""
import math, os, statistics, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa

K = 0.5


def events(sym):
    c = Coin(sym); rows = c.rows; idx = c.idx
    if len(rows) < 24 * 40: return []
    closes = {}
    for r in rows:
        if (r[0] + H) % DAY == 0: closes[(r[0] + H) // DAY] = r[4]
    out = []
    for dk in sorted({r[0] // DAY for r in rows}):
        k0 = dk * DAY
        prev = [closes.get(dk - j) for j in range(0, 31)]
        if None in prev: continue
        sd = statistics.pstdev([math.log(prev[j] / prev[j + 1]) for j in range(30)])
        bars = [rows[idx[k0 + h * H]] if (k0 + h * H) in idx else None for h in range(24)]
        if None in bars or idx.get(k0 + DAY) is None: continue
        num = den = 0.0; vw = []
        for b in bars:
            tp = (b[2] + b[3] + b[4]) / 3
            if tp <= 0: break
            num += b[5]; den += b[5] / tp; vw.append(num / den if den > 0 else tp)
        if len(vw) < 24: continue
        sig = None
        for j in range(3, 20):
            dev = bars[j][4] / vw[j] - 1
            if abs(dev) >= K * sd: sig = (j, dev); break
        if not sig: continue
        j, dev = sig; d = 1 if dev > 0 else -1
        e0 = k0 + (j + 1) * H; ex = k0 + DAY; why = "zi"
        for jj in range(j + 1, 24):
            if d * (bars[jj][4] / vw[jj] - 1) <= 0:
                ex = k0 + (jj + 1) * H; why = "vwap"; break
        o0, o1 = c.open_at(e0), c.open_at(ex); liq = c.liq(e0)
        if o0 is None or o1 is None or liq is None or liq < MIN_LIQ: continue
        u = o1 / o0 - 1; f = c.fund_long(e0, ex)
        out.append({"symbol": sym, "t": e0, "e0": e0, "ex": ex, "why": why, "dir": d, "liq": liq, "dev": dev, "sd": sd,
                    "cost": 2 * FEE + 2 * slip_for(liq), "uv": u, "fv": f, "rv": d * (u + f)})
    return out
