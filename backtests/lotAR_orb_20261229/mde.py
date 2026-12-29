"""MDE lot AR INAINTE de rezultate: numarari + dispersie R SIMETRICA (directia reala si cea opusa), fara semn."""
import json, math, statistics as st
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotar import *  # noqa

if __name__ == "__main__":
    ev = pool_all(); Z = st.NormalDist().inv_cdf; out = {}
    for nm, e in ev.items():
        e = [x for x in e if x["opp_gross"] is not None] or e; n = len(e)
        if n < 30: out[nm] = {"n": n}; continue
        G = len({x["t"] // DAY for x in e}); mbar = n / G
        sd = math.sqrt(sum((x["gross"] ** 2 + x["opp_gross"] ** 2) / 2 for x in e) / n)
        cr = sorted(x["cost_r"] for x in e)
        o = {"n": n, "days_G": G, "per_day": round(mbar, 1), "sigma_sym_R": sd, "median_cost_R": cr[n // 2], "mean_cost_R": sum(cr) / n,
             "median_risk_pct": sorted(x["risk_pct"] for x in e)[n // 2], "n_pre2024": sum(1 for x in e if x["t"] < 1704067200000)}
        for lab, icc in (("icc0.1", 0.1), ("icc0.2", 0.2)):
            deff = 1 + (mbar - 1) * icc
            o[f"mde_{lab}_lot_m3"] = (Z(1 - 0.05 / 6) + Z(0.8)) * sd * math.sqrt(deff / n)
            o[f"mde_{lab}_cum_m149"] = (Z(1 - 0.05 / 298) + Z(0.8)) * sd * math.sqrt(deff / n)
        out[nm] = o
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
