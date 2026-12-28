"""MDE lot I INAINTE de rezultate: numar de tranzactii, luni, si dispersia randamentului FARA SEMN (u) - nu media cu semn."""
import json, math, statistics as st
from loti import *  # noqa

if __name__ == "__main__":
    tr = run("A")
    n = len(tr); mon = {datetime.fromtimestamp(t["entry_ts"] / 1000, timezone.utc).strftime("%Y-%m") for t in tr}
    sd = math.sqrt(sum(t["u"] ** 2 for t in tr) / n)
    Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
    out = {"n_trades": n, "months_G": len(mon), "pairs_distinct": len({t["pair"] for t in tr}),
           "sigma_unsigned": sd, "mean_cost": sum(t["cost"] for t in tr) / n, "mean_days": sum(t["days"] for t in tr) / n}
    for nm, deff in (("deff3", 3.0), ("deff8", 8.0)):
        out[f"mde_{nm}_a05"] = zs(0.05) * sd * math.sqrt(deff / n); out[f"mde_{nm}_cum100"] = zs(0.05 / 100) * sd * math.sqrt(deff / n)
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
