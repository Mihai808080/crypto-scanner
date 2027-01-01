"""MDE lot C INAINTE de rezultate: numara listarile eligibile din jumatatea A (fara randamente).
sigma presupus 0,50 (randament pe 53 de zile al unei listari noi), declarat dinainte; plus varianta 0,70."""
import json, math, statistics as st
from lotc import *  # noqa
n = 0; months = set(); skip = 0; pre = 0
for s in universe("A"):
    rows = data.klines(s)
    if not rows: continue
    if rows[0][0] < MIN_FIRST: pre += 1; continue
    t = trade(s, rows, [])
    if t is None: continue
    if "skip" in t: skip += 1; continue
    n += 1; months.add(datetime.fromtimestamp(t["t0"] / 1000, timezone.utc).strftime("%Y-%m"))
Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
out = {"listings_eligible": n, "listing_months_G": len(months), "skipped_liquidity": skip, "listed_before_2020_03": pre}
for sd in (0.5, 0.7):
    out[f"mde_sigma{sd}_deff2_a05"] = zs(0.05) * sd * math.sqrt(2 / n)
    out[f"mde_sigma{sd}_deff2_cum94"] = zs(0.05 / 94) * sd * math.sqrt(2 / n)
print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
