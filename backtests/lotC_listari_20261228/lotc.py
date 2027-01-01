"""Lot C: short pe listarile noi de perpetue (ziua 7 -> ziua 60). Reguli: preinregistrare-lotC.md."""
import bisect, json, os, statistics, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import data  # noqa

H = 3600000; DAY = 86400000
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
MIN_FIRST = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000)  # prima bara dupa inceputul arhivei = listare reala
ENTRY_D, EXIT_D, STOP_X = 7, 60, 2.0
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]
MIN_LIQ = 2e6


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def universe(half="A"):
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] for r in u["A"]] if half == "A" else u["B_seif"]


def trade(sym, rows, fund, entry_d=ENTRY_D, exit_d=EXIT_D, direction=-1, t0=None, bpd=24):
    """direction -1 = short. t0 = momentul de referinta (listarea); intrare la deschiderea barei t0+entry_d zile."""
    if not rows: return None
    first = rows[0][0]
    if t0 is None:
        if first < MIN_FIRST: return None
        t0 = first
    ts = [r[0] for r in rows]
    ei = bisect.bisect_left(ts, t0 + entry_d * DAY)
    if ei >= len(rows) or rows[ei][0] > t0 + entry_d * DAY + 2 * DAY: return None
    if rows[ei][0] >= END_MS: return None
    # lichiditatea: volumul mediu zilnic (USDT) pe cele 7 zile dinaintea intrarii
    liq = sum(r[5] for r in rows[max(0, ei - bpd * 7):ei]) / 7 if ei >= bpd else 0.0
    if liq < MIN_LIQ: return {"skip": "lichiditate", "sym": sym}
    entry = rows[ei][1]; stop = entry * STOP_X if direction == -1 else entry / STOP_X
    t_end = t0 + exit_d * DAY; exit_px = None; reason = None; xi = None
    for j in range(ei, len(rows)):
        r = rows[j]
        if r[0] >= END_MS: return None  # nu se termina in fereastra
        if r[0] >= t_end: exit_px, reason, xi = r[1], "time", j; break
        if direction == -1 and r[2] >= stop: exit_px, reason, xi = max(stop, r[1]), "stop", j; break
        if direction == 1 and r[3] <= stop: exit_px, reason, xi = min(stop, r[1]), "stop", j; break
    if exit_px is None:  # delistat inainte de ziua 60: iesire la ultimul close
        exit_px, reason, xi = rows[-1][4], "delist", len(rows) - 1
    s = slip_for(liq)
    gross = direction * (exit_px - entry) / entry
    fts = [f[0] for f in fund]; a = bisect.bisect_right(fts, rows[ei][0]); b = bisect.bisect_right(fts, rows[xi][0])
    fr = -direction * sum(f[1] for f in fund[a:b])
    net = gross - 2 * FEE - s * (1 + exit_px / entry) + fr
    return {"sym": sym, "t0": t0, "entry_ts": rows[ei][0], "exit_ts": rows[xi][0], "reason": reason, "liq": liq,
            "gross": gross, "fund": fr, "net": net, "cost": 2 * FEE + s * (1 + exit_px / entry)}
