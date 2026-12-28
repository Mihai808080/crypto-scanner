"""MDE lot F INAINTE de rezultate. Numara evenimentele si foloseste dispersia randamentelor pe 2h
(sigma nu depinde de directie, deci nu dezvaluie efectul). Grupare pe ziua UTC a decontarii."""
import json, math, statistics as st
from multiprocessing import Pool
from lotf import *  # noqa

def task(s):
    return [(e["T"] // DAY, e["r1"], e.get("r2"), e["cost"]) for e in events(s)]

if __name__ == "__main__":
    with Pool(4) as p: res = p.map(task, universe("A"))
    ev = [x for r in res for x in r]
    n = len(ev); G = len({x[0] for x in ev}); sd1 = st.pstdev([x[1] for x in ev]); sd2 = st.pstdev([x[2] for x in ev if x[2] is not None])
    per_day = {}
    for x in ev: per_day[x[0]] = per_day.get(x[0], 0) + 1
    m = n / G
    Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
    out = {"n_events": n, "days_G": G, "events_per_day_mean": m, "sigma_r1": sd1, "sigma_r2": sd2, "mean_cost": sum(x[3] for x in ev) / n,
           "years": sorted({datetime.fromtimestamp(x[0] * 86.4e3, timezone.utc).year for x in ev})}
    for icc_name, deff in (("deff3", 3.0), ("deff_icc05", 1 + 0.05 * (m - 1)), ("deff_icc20", 1 + 0.20 * (m - 1))):
        for k, sd in (("F1", sd1), ("F2", sd2)):
            out[f"mde_{k}_{icc_name}_holm2"] = zs(0.05 / 2) * sd * math.sqrt(deff / n)
            out[f"mde_{k}_{icc_name}_cum95"] = zs(0.05 / 95) * sd * math.sqrt(deff / n)
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
