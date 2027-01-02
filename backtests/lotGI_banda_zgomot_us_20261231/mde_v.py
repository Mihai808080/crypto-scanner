"""MDE lot GI varianta V INAINTE de rezultate: numarari, cost in R si dispersia R (radacina mediei patratelor, fara semn). Poarta: MDE lot <= 0,15R."""
import json, math, statistics as st, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotgi_v import *  # noqa

if __name__ == "__main__":
    ev = pool_all_v(); Z = st.NormalDist().inv_cdf; out = {}
    for nm, e in ev.items():
        n = len(e)
        if n < 30: out[nm] = {"n": n}; continue
        G = len({x["t"] // DAY for x in e}); mbar = n / G
        sd = math.sqrt(sum(x["gross"] ** 2 for x in e) / n); cr = sorted(x["cost_r"] for x in e)
        o = {"n": n, "days_G": G, "per_day": round(mbar, 2), "rms_R": sd, "median_cost_R": cr[n // 2], "mean_cost_R": sum(cr) / n,
             "median_risk_pct": sorted(x["risk_pct"] for x in e)[n // 2], "coins": len({x["symbol"] for x in e}),
             "years": {y: sum(1 for x in e if year_key(x) == y) for y in sorted({year_key(x) for x in e})}}
        for lab, icc in (("icc0.1", 0.1), ("icc0.2", 0.2)):
            deff = 1 + (mbar - 1) * icc
            o[f"mde_{lab}_lot_m2"] = (Z(1 - 0.05 / 4) + Z(0.8)) * sd * math.sqrt(deff / n)
            o[f"mde_{lab}_cum_m400"] = (Z(1 - 0.05 / 800) + Z(0.8)) * sd * math.sqrt(deff / n)
        out[nm] = o
    print(json.dumps(out, indent=1)); json.dump(out, open("mde_GIV.json", "w"), indent=1)
