"""Lot R: revenire la VWAP-ul zilnic pe BTC si ETH (idee de la Mihai). VWAP-ul zilei UTC e reperul de executie al
algoritmilor institutionali; o abatere mare intraday de la el ar fi presiune temporara de flux, care revine.
Din bare 1h ale perpetuului: VWAP cumulat de la 00:00 UTC = suma(volum in $) / suma(volum in $ / pret tipic), pret tipic
= (high+low+close)/3. Se verifica la close-ul barelor de la 04:00 pana la 20:00 UTC. Prima bara a zilei cu
|close/VWAP - 1| >= K x abaterea standard a randamentelor zilnice din ultimele 30 de zile -> FADE (contra abaterii),
intrare la open-ul barei urmatoare. Iesire: la open-ul barei de dupa primul close care atinge sau trece VWAP-ul
(actualizat), altfel la 00:00 UTC (sfarsitul zilei). Un eveniment pe moneda pe zi. Reguli: preinregistrare-lotR.md."""
import math, os, statistics, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa

K = float(os.environ.get("R_K", "0.5"))
SYMS = ["BTCUSDT", "ETHUSDT"]


def events(sym):
    c = Coin(sym); rows = c.rows; idx = c.idx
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
            tp = (b[2] + b[3] + b[4]) / 3; num += b[5]; den += b[5] / tp; vw.append(num / den)
        sig = None
        for j in range(3, 20):
            dev = bars[j][4] / vw[j] - 1
            if abs(dev) >= K * sd: sig = (j, dev); break
        if not sig: continue
        j, dev = sig; d = -1 if dev > 0 else 1
        e0 = k0 + (j + 1) * H; ex = k0 + DAY; why = "zi"
        for jj in range(j + 1, 24):
            if d * (bars[jj][4] / vw[jj] - 1) >= 0:
                ex = k0 + (jj + 1) * H; why = "vwap"; break
        o0, o1 = c.open_at(e0), c.open_at(ex); liq = c.liq(e0)
        if o0 is None or o1 is None or liq is None: continue
        u = o1 / o0 - 1; f = c.fund_long(e0, ex)
        out.append({"symbol": sym, "t": e0, "e0": e0, "ex": ex, "why": why, "dir": d, "liq": liq, "dev": dev, "sd": sd,
                    "cost": 2 * FEE + 2 * slip_for(liq), "uv": u, "fv": f, "rv": d * (u + f)})
    return out


def seif_top10():
    """Confirmare (doar daca lotul castiga): cele 10 perpetue din seiful B cu cel mai mare volum total in $."""
    vol = []
    for s in universe("B"):
        rows = [r for r in data.klines(s) if r[0] < END_MS]
        vol.append((sum(r[5] for r in rows), s))
    return [s for _, s in sorted(vol, reverse=True)[:10]]


def collect_r(syms=None):
    return [e for s in (syms or SYMS) for e in events(s)]
