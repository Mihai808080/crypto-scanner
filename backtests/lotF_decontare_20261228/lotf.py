"""Lot F: deriva pretului in jurul decontarii funding-ului (NU carry: nicio pozitie nu tine peste decontare).
F1: cand funding-ul anterior e extrem (|r| >= 0,05% pe decontare), intra IMPOTRIVA partii aglomerate la
    deschiderea barei T-2h, iese la deschiderea barei T (decontarea) -> fara funding platit/incasat.
F2: dupa decontare, intra CU partea aglomerata la deschiderea barei T, iese la deschiderea barei T+2h.
Reguli complete: preinregistrare-lotF.md. Date: perpetue jumatatea A (backtests/perp_univ)."""
import bisect, json, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import data  # noqa

H = 3600000; DAY = 86400000
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
THR = 0.0005           # funding anterior extrem: |r| >= 0,05% pe decontare (de 5 ori rata de baza 0,01%)
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]
MIN_LIQ = 2e6


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def universe(half="A"):
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]


def events(sym):
    """toate decontarile cu funding anterior extrem, cu randamentele F1/F2 si costurile; directia = semnalul."""
    rows = [r for r in data.klines(sym) if r[0] < END_MS]
    if len(rows) < 24 * 40: return []
    op = {r[0]: r[1] for r in rows}
    days = {}
    for r in rows: days[r[0] // DAY] = days.get(r[0] // DAY, 0.0) + r[5]
    dk = sorted(days)
    f = [(int(round(t / H)) * H, x) for t, x in data.funding(sym)]
    f = [x for x in f if x[0] < END_MS]
    out = []
    for i in range(1, len(f)):
        T, _ = f[i]; tp, rp = f[i - 1]
        if abs(rp) < THR or tp > T - 2 * H: continue
        o_m2, o_0, o_p2 = op.get(T - 2 * H), op.get(T), op.get(T + 2 * H)
        if not o_m2 or not o_0: continue
        d0 = (T - 2 * H) // DAY; j = bisect.bisect_left(dk, d0)   # zile INCHEIATE inainte de intrare
        prev = [days[x] for x in dk[max(0, j - 30):j]]
        if len(prev) < 20: continue
        liq = sorted(prev)[len(prev) // 2]
        if liq < MIN_LIQ: continue
        d = -1 if rp > 0 else 1                   # F1: impotriva partii care plateste
        cost = 2 * FEE + 2 * slip_for(liq)
        e = {"symbol": sym, "T": T, "fr_prev": rp, "dir": d, "liq": liq, "cost": cost,
             "r1": o_0 / o_m2 - 1}
        if o_p2: e["r2"] = o_p2 / o_0 - 1         # F2: directia = -d (cu partea aglomerata)
        out.append(e)
    return out
