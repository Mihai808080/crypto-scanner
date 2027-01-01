"""MDE lot D INAINTE de rezultate: numara saptamanile eligibile si marimea universului (fara randamente).
sigma presupus pentru randamentul saptamanal L/S: 6% (si 9% prudent), declarat dinainte."""
import json, math, statistics as st
from lotd import *  # noqa
coins = [Coin(s) for s in json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))["A"] and
         [r["symbol"] for r in json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))["A"]]]
coins = [c for c in coins if c.first is not None]
nw = 0; sizes = []
for t in weeks():
    k = 0
    for c in coins:
        if c.first > t - MIN_HIST or c.last < t: continue
        if c.px(t) is None or c.px(t - LOOKBACK) is None: continue
        if c.liq(t) < MIN_LIQ: continue
        k += 1
    if k >= MIN_ELIG: nw += 1; sizes.append(k)
Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
out = {"weeks_eligible": nw, "median_universe": st.median(sizes) if sizes else 0, "min_universe": min(sizes) if sizes else 0,
       "first_week_universe": sizes[0] if sizes else 0}
for sd in (0.06, 0.09):
    out[f"mde_weekly_sigma{sd}_a05"] = zs(0.05) * sd / math.sqrt(nw)
    out[f"mde_weekly_sigma{sd}_cum92"] = zs(0.05 / 92) * sd / math.sqrt(nw)
print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
