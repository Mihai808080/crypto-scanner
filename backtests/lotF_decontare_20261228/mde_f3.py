"""MDE F3 (seif B) INAINTE de rezultate: pe B se NUMARA doar evenimentele (zile, numar); sigma vine din
jumatatea A (deja vazuta), ca sa nu calculam nicio statistica de randament pe seif."""
import json, math, statistics as st
from multiprocessing import Pool
from lotf import *  # noqa
F3_THR = 0.003

def cnt(s):
    return [(e["T"] // DAY) for e in events(s) if abs(e["fr_prev"]) >= F3_THR and "r2" in e]

def sigA(s):
    return [e["r2"] for e in events(s) if abs(e["fr_prev"]) >= F3_THR and "r2" in e]

if __name__ == "__main__":
    with Pool(4) as p:
        b = [x for r in p.map(cnt, universe("B")) for x in r]
        a = [x for r in p.map(sigA, universe("A")) for x in r]
    n = len(b); G = len(set(b)); sd = st.pstdev(a); m = n / G
    Z = st.NormalDist().inv_cdf; zs = lambda al: Z(1 - al / 2) + Z(0.80)
    out = {"n_B": n, "days_G_B": G, "per_day": m, "sigma_from_A": sd, "n_A": len(a)}
    for nm, deff in (("deff3", 3.0), ("icc20", 1 + 0.2 * (m - 1)), ("icc50", 1 + 0.5 * (m - 1))):
        out[f"mde_{nm}_a05"] = zs(0.05) * sd * math.sqrt(deff / n)
        out[f"mde_{nm}_cum96"] = zs(0.05 / 96) * sd * math.sqrt(deff / n)
    print(json.dumps(out, indent=1)); json.dump(out, open("mde_f3.json", "w"), indent=1)
