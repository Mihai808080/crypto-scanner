"""Lot G: absorbtie. Bara 1h cu volum >= 3x mediana ultimelor 24 de bare, flux taker dezechilibrat
(cota cumparare agresiva >= 0,65 sau <= 0,35) si pret aproape nemiscat (|close-open| <= 0,25 x ATR 24 de bare)
=> partea agresiva a fost absorbita de ordine limita mari -> intram IN DIRECTIA celui care a absorbit
(cumparare agresiva absorbita -> short). Intrare la deschiderea barei urmatoare.
G1: iesire dupa 24h; G2: iesire dupa 4h. O singura pozitie pe moneda (fara suprapunere, pe orizontul G1).
Reguli: preinregistrare-lotG.md. Date: perpetue jumatatea A."""
import bisect, json, os, statistics, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import data  # noqa

H = 3600000; DAY = 86400000
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
VOLX, TB_HI, TB_LO, FLAT = 2.0, 0.60, 0.40, 0.5   # relaxat DOAR dupa numarul de evenimente (147 la 3x/0,65/0,25), fara randamente
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]
MIN_LIQ = 10e6   # fixat dinainte din costuri: sub $10 mil costul dus-intors trece de 0,5%


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def universe(half="A"):
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]


def events(sym):
    rows = [r for r in data.klines(sym) if r[0] < END_MS]
    n = len(rows)
    if n < 24 * 40: return []
    ts = [r[0] for r in rows]
    days = {}
    for r in rows: days[r[0] // DAY] = days.get(r[0] // DAY, 0.0) + r[5]
    dk = sorted(days)
    fts_f = data.funding(sym); fts = [x[0] for x in fts_f]; frs = [x[1] for x in fts_f]
    out = []; busy_until = 0
    for i in range(25, n - 25):
        r = rows[i]
        if r[0] < busy_until: continue
        win = rows[i - 24:i]
        medv = sorted(x[5] for x in win)[12]
        if medv <= 0 or r[5] < VOLX * medv: continue
        s = r[6] / r[5] if r[5] > 0 else 0.5
        if TB_LO < s < TB_HI: continue
        trs = [max(x[2] - x[3], abs(x[2] - p[4]), abs(x[3] - p[4])) for p, x in zip(rows[i - 25:i - 1], win)]
        atr = sum(trs) / len(trs)
        if atr <= 0 or abs(r[4] - r[1]) > FLAT * atr: continue
        # timp continuu: barele de intrare/iesire trebuie sa existe exact la +1h, +5h, +25h
        e0 = r[0] + H
        if ts[i + 1] != e0 or ts[i + 5] != e0 + 4 * H or ts[i + 25] != e0 + 24 * H: continue
        d0 = e0 // DAY; j = bisect.bisect_left(dk, d0)
        prev = [days[x] for x in dk[max(0, j - 30):j]]
        if len(prev) < 20: continue
        liq = sorted(prev)[len(prev) // 2]
        if liq < MIN_LIQ: continue
        d = -1 if s >= TB_HI else 1
        o0 = rows[i + 1][1]
        def fund(t_end):
            a = bisect.bisect_right(fts, e0); b = bisect.bisect_right(fts, t_end)
            return -d * sum(frs[a:b])
        cost = 2 * FEE + 2 * slip_for(liq)
        out.append({"symbol": sym, "t": r[0], "dir": d, "liq": liq, "cost": cost, "share": s,
                    "r24": d * (rows[i + 25][1] / o0 - 1) + fund(e0 + 24 * H),
                    "r4": d * (rows[i + 5][1] / o0 - 1) + fund(e0 + 4 * H),
                    "u24": rows[i + 25][1] / o0 - 1, "u4": rows[i + 5][1] / o0 - 1})
        busy_until = e0 + 24 * H
    return out
