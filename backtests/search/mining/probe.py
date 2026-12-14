"""Sondă de cost: cost_R (taker standard) per timeframe, pentru un stop de 2×ATR(14).

Nu produce rezultate de trading (nicio intrare/ieșire): doar distribuția costului rotund în unități R,
cost_R = (2·fee + spread/2)/sl_pct cu sl_pct = 2·ATR14/close, pe ultimele bare ale fiecărui timeframe, 12 simboluri.
Folosită ca dovadă pentru marcarea 1m/5m ca structural dezavantajate (brief SEARCH: cost_R median > 0,35).
"""

import json
import os
import time

import features
from backtests.pb2 import data as d2
from backtests.pb3.run import SYMBOLS

from . import sim

STEPS = {"1m": 60_000, "5m": 300_000, "15m": 900_000, "1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}
BARS = {"1m": 4320, "5m": 4032, "15m": 2688, "1h": 1440, "4h": 1200, "1d": 700}  # 3 zile / 14 zile / 28 zile / 60 zile / 200 zile / ~2 ani


def main(out_dir, cache, end_ms):
    for tf, st in STEPS.items():
        d2.INTERVAL_MS.setdefault(tf, st)
    now = int(time.time() * 1000)
    res = {}
    for tf, st in STEPS.items():
        costs = []
        for sym in SYMBOLS:
            lo = end_ms - BARS[tf] * st
            bars = d2.cached(os.path.join(cache, f"probe_{sym}_{tf}_{end_ms}.json"),
                             lambda sym=sym, tf=tf, lo=lo: d2.fetch_binance(sym, tf, lo, end_ms, now))
            a = features.atr(bars, 14)
            for i in range(20, len(bars)):
                sl = 2 * a[i] / bars[i]["c"]
                c = features.cost_r(2 * sim.SLIP, sim.FEE, sl)
                if c is not None:
                    costs.append(c)
        costs.sort()
        q = lambda p: costs[int(p * (len(costs) - 1))]
        res[tf] = {"n_bars": len(costs), "cost_r_p25": q(0.25), "cost_r_median": q(0.5), "cost_r_p75": q(0.75),
                   "share_above_0.25": sum(1 for c in costs if c > 0.25) / len(costs),
                   "structural_disadvantage_median_gt_0.35": q(0.5) > 0.35}
        print(tf, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res[tf].items()})
    out = {"end_ms": end_ms, "cost_model": "taker standard: fee 0,05%/leg + slippage 0,02%/leg, stop 2×ATR(14)", "per_timeframe": res}
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "cost-probe.json"), "w") as f:
        json.dump(out, f, indent=1)
