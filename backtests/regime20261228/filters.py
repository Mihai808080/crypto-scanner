"""P3 (latimea pietei) si P4 (MSS 8h), plus trade-urile DCA-1H pe istoric nevazut si pe OOS lot 6.
Reguli: preinregistrare-2026-12-28.md (in acest folder)."""
import bisect
from common import *  # noqa
from backtests.search import engine
from backtests.pb2 import stats

DAY = 86400000; H8 = 8 * 3600000


# ---------------------------------------------------------------- trade-uri
def trades_unseen():
    """DCA-1H inghetat, 2020-01 -> LOT6_START, exact ca P1 din lotul lunar (purge la granita)."""
    hyp = H.BY_ID_LOT6["DCA-1H"]; fund = data.load_funding(END_MS, CACHE)
    out, purged, bars1h = [], 0, {}
    for s, (b1, b4, ev, _src) in p1_data().items():
        bars1h[s] = b1
        _, tr = engine.process(s, b1, fund.get(s, []), hyp, ev, LOT6_START, ctx_bars=b4)
        for t in tr:
            if t.get("period_end") or t["exit_ts"] > LOT6_START: purged += 1
            else: out.append(t)
    return out, purged, bars1h


def trades_lot6_oos():
    """Cele 1.002 setup-uri OOS ale lotului 6, exact ca backtest_calendar.py."""
    hyp = H.BY_ID_LOT6["DCA-1H"]
    ds1 = data.load_tf("1h", END_MS, CACHE); ds4 = data.load_tf("4h", END_MS, CACHE); fund = data.load_funding(END_MS, CACHE)
    start = data.window_start("1h", END_MS, hyp["months"]); bounds = stats.fold_bounds(start, END_MS)
    tr, bars1h = [], {}
    for s, d in ds1.items():
        b1 = data.to_bars(d["rows"]); bars1h[s] = b1
        _, t = engine.process(s, b1, fund.get(s, []), hyp, start, None, ctx_bars=data.to_bars(ds4[s]["rows"]))
        tr.extend(t)
    folds, _ = stats.assign_folds(tr, bounds)
    months = (bounds[-1] - bounds[1]) / (30.4375 * DAY)
    return [t for f in range(1, 5) for t in folds[f]], months, bars1h


# ---------------------------------------------------------------- P3: latimea pietei
class Breadth:
    """Cota din cele 12 monede cu inchiderea daily peste EMA50 (seed SMA50), pe ultima bara daily INCHISA la t."""
    def __init__(self):
        self.ser = {}
        for s, d in p2_data().items():
            rows = d["rows"]
            if len(rows) < 50: continue
            cl = [r[4] for r in rows]; k = 2 / 51; e = sum(cl[:50]) / 50; above = {}
            for i in range(49, len(rows)):
                if i > 49: e = cl[i] * k + e * (1 - k)
                above[rows[i][0]] = cl[i] > e
            ts = sorted(above); self.ser[s] = (ts, [above[x] for x in ts])

    def at(self, t):
        day_open = (t // DAY) * DAY - DAY  # ultima bara daily inchisa: [t0, t0+1z) cu t0+1z <= t
        n = up = 0
        for ts, ab in self.ser.values():
            j = bisect.bisect_right(ts, day_open) - 1
            if j < 0 or ts[j] < day_open - 3 * DAY: continue  # moneda fara date recente nu voteaza
            n += 1; up += ab[j]
        return up / n if n else None


def p3_keep(t, br):
    b = br.at(t["sig_ts"])
    if b is None or b == 0.5: return False
    return (t["dir"] == 1 and b > 0.5) or (t["dir"] == -1 and b < 0.5)


# ---------------------------------------------------------------- P4: MSS 8h (logica M1, swing 3)
def mss8h_events(bars1h, k=3):
    """[(moment_cunoscut_ms, dir)]: inchidere 8h peste ultimul swing high neconsumat (+1) / sub swing low (-1).
    Bare 8h complete UTC 00/08/16 din 1h; swing confirmat la inchiderea barei i+k; un swing e consumat de prima
    inchidere dincolo de el (ca backtests/m1mm2). Fara filtru EMA."""
    agg = {}
    for b in bars1h:
        s = b["t"] - b["t"] % H8
        x = agg.get(s)
        if x is None: agg[s] = [s, b["o"], b["h"], b["l"], b["c"], 1]
        else: x[2] = max(x[2], b["h"]); x[3] = min(x[3], b["l"]); x[4] = b["c"]; x[5] += 1
    bars = [v for _, v in sorted(agg.items()) if v[5] == 8]
    n = len(bars); sh_at, sl_at = {}, {}
    for i in range(k, n - k):
        h, l = bars[i][2], bars[i][3]
        if all(h > bars[j][2] for j in range(i - k, i)) and all(h >= bars[j][2] for j in range(i + 1, i + k + 1)): sh_at[i + k] = h
        if all(l < bars[j][3] for j in range(i - k, i)) and all(l <= bars[j][3] for j in range(i + 1, i + k + 1)): sl_at[i + k] = l
    sh = sl = None; ev = []
    for i in range(n):
        if i in sh_at: sh = [sh_at[i], False]
        if i in sl_at: sl = [sl_at[i], False]
        c = bars[i][4]; known = bars[i][0] + H8
        if sh and not sh[1] and c > sh[0]: sh[1] = True; ev.append((known, 1))
        if sl and not sl[1] and c < sl[0]: sl[1] = True; ev.append((known, -1))
    return ev


class MSS8h:
    def __init__(self, bars_by_sym):
        self.ev = {s: mss8h_events(b) for s, b in bars_by_sym.items()}
        self.ts = {s: [e[0] for e in v] for s, v in self.ev.items()}

    def at(self, sym, t):
        j = bisect.bisect_right(self.ts.get(sym, []), t) - 1
        return self.ev[sym][j][1] if j >= 0 else None


def p4_keep(t, ms):
    return ms.at(t["sym"], t["sig_ts"]) == t["dir"]
