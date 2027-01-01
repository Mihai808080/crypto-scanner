"""Lot H: breakout de volum pe daily cu retest (punctul 4 din lista lui Muse/Mihai).
Ziua b: close > maximul high-urilor din cele 20 de zile anterioare SI volum >= 2 x mediana volumului pe 20 de zile
(long); simetric close < minimul low-urilor si volum >= 2x (short). Nivelul L = maximul (minimul) spart.
Retest: in urmatoarele 5 zile, limita la L (long: low <= L; daca open < L, umplere la open). Stop = L -/+ 1,5 x ATR14
(ATR la ziua b) = 1R. Iesire la close-ul zilei 10 dupa intrare, sau la stop. Nicio tinta.
O singura pozitie pe moneda. Reguli: preinregistrare-lotH.md. Date: perpetue jumatatea A (backtests/perp_univ)."""
import bisect, json, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import data  # noqa

DAY = 86400000
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
LOOK, VOLX, RETEST, HOLD, STOP_ATR = 20, 2.0, 5, 10, 1.5
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]
MIN_LIQ = 10e6   # din costuri, ca la lotul G


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def universe(half="A"):
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]


def daily(rows):
    d = {}
    for r in rows:
        if r[0] >= END_MS: continue
        k = (r[0] // DAY) * DAY
        if k not in d: d[k] = [k, r[1], r[2], r[3], r[4], r[5], 1]
        else:
            x = d[k]; x[2] = max(x[2], r[2]); x[3] = min(x[3], r[3]); x[4] = r[4]; x[5] += r[5]; x[6] += 1
    out = [v[:6] for k, v in sorted(d.items()) if v[6] >= 20]
    # doar zile consecutive (o gaura rupe seria: pastram cea mai lunga bucata finala e prea complicat -> taiem la gauri)
    return out


def atr14(b, i):
    if i < 15: return None
    trs = [max(b[j][2] - b[j][3], abs(b[j][2] - b[j - 1][4]), abs(b[j][3] - b[j - 1][4])) for j in range(i - 13, i + 1)]
    return sum(trs) / 14


def trades(sym, rng=None):
    rows = data.klines(sym); b = daily(rows)
    if len(b) < LOOK + 40: return []
    f = data.funding(sym); fts = [x[0] for x in f]; frs = [x[1] for x in f]
    out = []; i = LOOK; busy = -1
    while i < len(b) - 1:
        if i <= busy: i += 1; continue
        # zilele folosite trebuie sa fie consecutive
        if b[i][0] - b[i - LOOK][0] != LOOK * DAY: i += 1; continue
        hi = max(x[2] for x in b[i - LOOK:i]); lo = min(x[3] for x in b[i - LOOK:i])
        vm = sorted(x[5] for x in b[i - LOOK:i])[LOOK // 2]
        c, v = b[i][4], b[i][5]
        d = 1 if (c > hi and v >= VOLX * vm) else -1 if (c < lo and v >= VOLX * vm) else 0
        a = atr14(b, i)
        if not d or not a: i += 1; continue
        liq = sum(x[5] for x in b[i - 29:i + 1]) / 30 if i >= 29 else sum(x[5] for x in b[:i + 1]) / (i + 1)
        if liq < MIN_LIQ: i += 1; continue
        L = hi if d == 1 else lo
        sig_d = d
        if rng is not None: d = rng.choice((1, -1))   # null: aceeasi intrare, directie aleatorie
        ent = None
        for k in range(i + 1, min(i + 1 + RETEST, len(b))):
            if b[k][0] - b[k - 1][0] != DAY: break
            o, h, l = b[k][1], b[k][2], b[k][3]
            if sig_d == 1 and l <= L: ent = (k, min(o, L)); break
            if sig_d == -1 and h >= L: ent = (k, max(o, L)); break
        if ent is None: i += 1; continue
        k, e = ent; R = STOP_ATR * a; stop = e - d * R
        ex = None
        # in ziua intrarii: stopul se verifica doar daca intrarea a fost la open (altfel nu stim ordinea in bara)
        for j in range(k, min(k + HOLD + 1, len(b))):
            if j > k and b[j][0] - b[j - 1][0] != DAY: ex = (j - 1, b[j - 1][4], "gap_date"); break
            o, h, l, cl = b[j][1], b[j][2], b[j][3], b[j][4]
            if j > k and ((d == 1 and o <= stop) or (d == -1 and o >= stop)): ex = (j, o, "stop_gap"); break
            if (j > k or e == o) and ((d == 1 and l <= stop) or (d == -1 and h >= stop)): ex = (j, stop, "stop"); break
            if j == k + HOLD: ex = (j, cl, "time"); break
        if ex is None: break
        j, px, why = ex
        t_in, t_out = b[k][0], b[j][0] + DAY
        s = slip_for(liq)
        gross = d * (px - e) / R
        fee = FEE * (e + px) / R
        slip = s * px / R          # intrare limita fara slippage, iesire la piata
        fa = bisect.bisect_right(fts, t_in); fb = bisect.bisect_right(fts, t_out)
        fund = -d * sum(frs[fa:fb]) * e / R
        out.append({"symbol": sym, "dir": d, "sig_dir": sig_d, "sig_ts": b[i][0], "entry_ts": t_in, "exit_ts": t_out,
                    "reason": why, "liq": liq, "gross": gross, "fee": fee, "slip": slip, "fund": fund,
                    "net": gross - fee - slip + fund, "ret_pct": d * (px - e) / e})
        busy = j; i = j + 1
    return out
