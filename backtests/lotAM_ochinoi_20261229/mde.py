"""MDE lot AM INAINTE de rezultate: numarul de tranzactii, clustere pe saptamana si dispersia SIMETRICA
sqrt(media (brut_dir^2 + brut_opus^2)/2) — nu contine semnul niciunei tranzactii. Fara randamente medii."""
import json, math, statistics as st
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I nu pune folderul scriptului in sys.path
from lotam import *  # noqa

if __name__ == "__main__":
    res = pool_map(coin_mde, "A")
    Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
    out = {}
    for nm in NAMES:
        ev = [x for r in res for x in r.get(nm, [])]
        n = len(ev)
        if n < 30: out[nm] = {"n": n}; continue
        G = len({x["t"] // WEEK for x in ev}); mbar = n / G
        sd = math.sqrt(sum(x["sq"] for x in ev) / n)
        o = {"n": n, "weeks_G": G, "per_week": round(mbar, 1), "coins": len({1 for _ in []}),
             "sigma_sym": sd, "mean_cost": sum(x["cost"] for x in ev) / n,
             "share_short": sum(1 for x in ev if x["dir"] == -1) / n,
             "n_pre2024": sum(1 for x in ev if x["t"] < 1704067200000)}
        for lab, deff in (("icc0.1", 1 + (mbar - 1) * 0.1), ("icc0.2", 1 + (mbar - 1) * 0.2)):
            o[f"mde_{lab}_lot_m7"] = zs(0.05 / 7) * sd * math.sqrt(deff / n)
            o[f"mde_{lab}_cum_m147"] = zs(0.05 / 147) * sd * math.sqrt(deff / n)
        out[nm] = o
    out["coins_with_trades"] = len([r for r in res if r])
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
