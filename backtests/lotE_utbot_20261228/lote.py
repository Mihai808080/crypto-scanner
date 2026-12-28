"""Lot E: UT Bot (trailing stop ATR) pe DAILY, versiunea simpla din video, fara filtre ADX/volum/distanta.
Reguli: preinregistrare-lotE.md. Date: perpetue jumatatea A (backtests/perp_univ)."""
import bisect, json, os, random, statistics, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import data  # noqa

DAY = 86400000
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
KEY, ATR_N, EMA_N, STOP_ATR = 2.0, 14, 200, 2.0
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]
MIN_LIQ = 2e6


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def universe_A():
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] for r in u["A"]]


def daily_bars(rows):
    d = {}
    for r in rows:
        if r[0] >= END_MS: continue
        k = (r[0] // DAY) * DAY
        if k not in d: d[k] = [k, r[1], r[2], r[3], r[4], r[5], 1]
        else:
            x = d[k]; x[2] = max(x[2], r[2]); x[3] = min(x[3], r[3]); x[4] = r[4]; x[5] += r[5]; x[6] += 1
    return [v[:6] for k, v in sorted(d.items()) if v[6] >= 20]  # zi aproape completa


def atr_wilder(b, n=ATR_N):
    out = [None] * len(b); trs = []
    for i, x in enumerate(b):
        tr = x[2] - x[3] if i == 0 else max(x[2] - x[3], abs(x[2] - b[i - 1][4]), abs(x[3] - b[i - 1][4]))
        trs.append(tr)
        if i == n - 1: out[i] = sum(trs) / n
        elif i >= n: out[i] = (out[i - 1] * (n - 1) + tr) / n
    return out


def ema(cl, n=EMA_N):
    out = [None] * len(cl)
    if len(cl) < n: return out
    k = 2 / (n + 1); e = sum(cl[:n]) / n; out[n - 1] = e
    for i in range(n, len(cl)): e = cl[i] * k + e * (1 - k); out[i] = e
    return out


def ut_stop(b, atr):
    """linia UT Bot (formula publica UT Bot Alerts): src = close, nLoss = KEY*ATR"""
    st = [None] * len(b)
    for i in range(len(b)):
        if atr[i] is None: continue
        src, nl = b[i][4], KEY * atr[i]
        prev = st[i - 1] if i > 0 and st[i - 1] is not None else 0.0
        p1 = b[i - 1][4] if i > 0 else src
        if src > prev and p1 > prev: st[i] = max(prev, src - nl)
        elif src < prev and p1 < prev: st[i] = min(prev, src + nl)
        elif src > prev: st[i] = src - nl
        else: st[i] = src + nl
    return st


def run(sym, b, fts, frs, rng=None):
    """semnal la inchiderea zilei i: close traverseaza linia UT; filtru EMA200; intrare la deschiderea zilei i+1.
    Stop 2xATR; jumatate la 1R; restul iese la semnalul opus (close traverseaza linia), sau la stop."""
    if len(b) < EMA_N + 5: return []
    cl = [x[4] for x in b]; atr = atr_wilder(b); em = ema(cl); st = ut_stop(b, atr)
    dq = [x[5] for x in b]; trades = []; pos = None
    for i in range(1, len(b) - 1):
        o, h, l, c = b[i][1], b[i][2], b[i][3], b[i][4]
        if pos is not None and i > pos["ei"] - 1:
            d = pos["d"]; ex = None
            if i >= pos["ei"]:
                if (d == 1 and o <= pos["stop"]) or (d == -1 and o >= pos["stop"]): ex = (o, "stop_gap")
                elif (d == 1 and l <= pos["stop"]) or (d == -1 and h >= pos["stop"]): ex = (pos["stop"], "stop")
                else:
                    if not pos["half"] and ((d == 1 and h >= pos["tp"]) or (d == -1 and l <= pos["tp"])):
                        pos["half"] = True; pos["tp_px"] = max(o, pos["tp"]) if d == 1 else min(o, pos["tp"])
                    flip = (d == 1 and c < st[i] and cl[i - 1] >= st[i - 1]) or (d == -1 and c > st[i] and cl[i - 1] <= st[i - 1])
                    if flip: ex = (b[i + 1][1], "trail")
            if ex is not None:
                trades.append(close(sym, pos, ex, b[i + 1][0] if ex[1] == "trail" else b[i][0], fts, frs)); pos = None
                # iesirea pe semnal opus e chiar semnalul nou: se poate intra invers la aceeasi deschidere (cu filtrul EMA)
        if pos is not None or atr[i] is None or em[i] is None or st[i - 1] is None: continue
        up = c > st[i] and cl[i - 1] <= st[i - 1]; dn = c < st[i] and cl[i - 1] >= st[i - 1]
        d = 1 if (up and c > em[i]) else -1 if (dn and c < em[i]) else 0
        if not d: continue
        if rng is not None: d = rng.choice((1, -1))
        liq = sum(dq[max(0, i - 29):i + 1]) / min(30, i + 1)
        if liq < MIN_LIQ: continue
        e = b[i + 1][1]; r = STOP_ATR * atr[i]
        pos = {"d": d, "ei": i + 1, "entry": e, "risk": r, "stop": e - d * r, "tp": e + d * r, "half": False,
               "sig_ts": b[i][0], "entry_ts": b[i + 1][0], "liq": liq}
    return trades


def close(sym, p, ex, exit_ts, fts, frs):
    d, e, r = p["d"], p["entry"], p["risk"]; px, why = ex; s = slip_for(p["liq"])
    if p["half"]:
        gross = 0.5 * 1.0 * (p["tp_px"] - e) * d / r + 0.5 * d * (px - e) / r
    else:
        gross = d * (px - e) / r
    fee = FEE * (e + px) / r
    slip = s * (e + (px if why != "trail" else px)) / r  # intrare si iesire la piata
    a = bisect.bisect_right(fts, p["entry_ts"]); bb = bisect.bisect_right(fts, exit_ts)
    fund = -d * sum(frs[a:bb]) * e / r
    return {"symbol": sym, "dir": d, "known_ts": p["sig_ts"] + DAY, "exit_ts": exit_ts, "reason": why,
            "half": p["half"], "gross": gross, "fee": fee, "slip": slip, "fund": fund, "net": gross - fee - slip + fund,
            "liq": p["liq"]}


def load(sym):
    rows = data.klines(sym); f = data.funding(sym)
    return daily_bars(rows), [x[0] for x in f], [x[1] for x in f]
