"""Lot A (2026-12-28): testul formal M1 simplu pe jumatatea A a universului de perpetue nevazute.
Reguli: preinregistrare-lotA.md. Motorul M1 e cel din backtests/m1mm2 (neschimbat); aici doar costuri reale + null."""
import bisect, importlib.util, json, os, random, statistics, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import data  # noqa

_spec = importlib.util.spec_from_file_location("m1mm2", os.path.join(REPO, "backtests", "m1mm2", "backtest_m1_mm_m2.py"))
m1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m1)
CFG = m1.VARIANTS["M1"]; H8 = m1.H8; DAY = 86400000
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]
MIN_LIQ = 2e6


def _close_trade(sym, setup, exit_price, reason, exit_i, bars):
    t = _orig_close(sym, setup, exit_price, reason, exit_i, bars)
    t["fills"] = [(w, p, bars[i][0]) for w, p, i in setup["fills"]]
    return t
_orig_close = m1.close_trade; m1.close_trade = _close_trade

# varianta null: acelasi motor, directia aleasa aleator DUPA filtrul EMA (aceleasi bare de semnal), geometria recalculata
_src = open(_spec.origin, encoding="utf-8").read()
_anchor = "            if (d==1 and c>ema[i]) or (d==-1 and c<ema[i]):\n"
assert _src.count(_anchor) == 1
_null_src = _src.replace(_anchor, _anchor + "                if _RNG is not None: d = _RNG.choice((1,-1))\n")
_null_src = _null_src.replace('if __name__=="__main__": main()', "")
NULLNS = {"__name__": "m1null", "__file__": _spec.origin}
exec(compile(_null_src, _spec.origin, "exec"), NULLNS)
NULLNS["close_trade"] = _close_trade


def universe_A():
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] for r in u["A"]]


def load(sym):
    rows = data.klines(sym); fund = data.funding(sym)
    rows = [r for r in rows if r[0] < END_MS]
    bars = m1.to_8h([r[:5] for r in rows])
    dq = {}
    for r in rows: dq[r[0] // DAY] = dq.get(r[0] // DAY, 0.0) + r[5]
    days = sorted(dq)
    return {"bars": bars, "fund_ts": [f[0] for f in fund], "fund_r": [f[1] for f in fund],
            "days": days, "dq": [dq[d] for d in days]}


def liq_at(D, ts):
    """volumul median zilnic (USDT) pe cele 30 de zile complete dinaintea zilei semnalului"""
    j = bisect.bisect_left(D["days"], ts // DAY)
    w = D["dq"][max(0, j - 30):j]
    return statistics.median(w) if len(w) >= 10 else 0.0


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def costs(t, D, fee_mult=1.0, slip_mult=1.0):
    d = t["dir"]; avg = t["avg_entry"]; risk = abs(avg - t["stop"]); ex = t["exit"]; tw = t["filled_weight"]
    gross = d * (ex - avg) / risk
    fee = fee_mult * FEE * (avg + ex) / risk
    liq = liq_at(D, t["signal_ts"])
    slip = slip_mult * slip_for(liq) * ex / risk if t["exit_reason"] in ("stop", "stop_gap", "time") else 0.0
    fr = 0.0; ft, rr = D["fund_ts"], D["fund_r"]
    for w, p, fts in t["fills"]:
        a = bisect.bisect_right(ft, fts); b = bisect.bisect_right(ft, t["exit_ts"])
        fr += (w / tw) * (-d) * sum(rr[a:b]) * p / risk
    return {"gross": gross, "fee": fee, "slip": slip, "fund": fr, "net": gross - fee - slip + fr, "liq": liq}


def run(sym, D, rng=None):
    if rng is None:
        tr = m1.run_symbol(sym, D["bars"], CFG)
    else:
        NULLNS["_RNG"] = rng; tr = NULLNS["run_symbol"](sym, D["bars"], CFG)
    out = []
    for t in tr:
        if t["exit_ts"] >= END_MS: continue
        c = costs(t, D)
        if c["liq"] < MIN_LIQ: continue
        t.update(c); t["known_ts"] = t["signal_ts"] + H8; t.pop("fills", None)
        out.append(t)
    return out
