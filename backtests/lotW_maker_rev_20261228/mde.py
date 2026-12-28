"""MDE lot W INAINTE de rezultate (pe seiful B): numar de semnale, rata de umplere si dispersia FARA SEMN a (u+f) pe
tranzactiile umplute. Nu se calculeaza nicio medie cu semn."""
import json, math, statistics as st, sys
from lotw import *  # noqa

if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "B"
    ev = collect(events, half); tr = [dict(e["real"], t=e["t"], dir=e["dir"]) for e in ev if e["real"]]
    n = len(tr); G = len({day_key(e) for e in tr}); sd = math.sqrt(sum((e["u"] + e["f"]) ** 2 for e in tr) / n)
    Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80); mbar = n / G
    out = {"half": half, "signals": len(ev), "filled": n, "fill_rate": n / len(ev), "maker_share": mean([e["maker"] for e in tr]),
           "clusters_G": G, "per_cluster": mbar, "mean_cost": mean([e["cost"] for e in tr]), "sigma_24": sd,
           "mde_deff3": zs(0.05) * sd * math.sqrt(3 / n), "mde_icc0.2": zs(0.05) * sd * math.sqrt((1 + (mbar - 1) * 0.2) / n),
           "mde_cum114_deff3": zs(0.05 / 114) * sd * math.sqrt(3 / n), "params": {"K": K, "F": F}}
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
