"""MDE lot G INAINTE de rezultate: numara evenimentele; sigma din randamentele FARA semn (u4/u24, directia nu intra)."""
import json, math, statistics as st
from multiprocessing import Pool
from lotg import *  # noqa

def task(s):
    return [(e["t"] // DAY, e["u24"], e["u4"], e["cost"], e["dir"]) for e in events(s)]

if __name__ == "__main__":
    with Pool(4) as p: res = p.map(task, universe("A"))
    ev = [x for r in res for x in r]
    n = len(ev); G = len({x[0] for x in ev}); m = n / G
    Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
    out = {"n_events": n, "days_G": G, "per_day": m, "share_short_signal": sum(1 for x in ev if x[4] == -1) / n,
           "sigma_24h": st.pstdev([x[1] for x in ev]), "sigma_4h": st.pstdev([x[2] for x in ev]), "mean_cost": sum(x[3] for x in ev) / n}
    for k, sd in (("G1_24h", out["sigma_24h"]), ("G2_4h", out["sigma_4h"])):
        for nm, deff in (("deff3", 3.0), ("icc20", 1 + 0.2 * (m - 1))):
            out[f"mde_{k}_{nm}_holm2"] = zs(0.05 / 2) * sd * math.sqrt(deff / n)
            out[f"mde_{k}_{nm}_cum98"] = zs(0.05 / 98) * sd * math.sqrt(deff / n)
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
