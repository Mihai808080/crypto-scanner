"""MDE lot B INAINTE de rezultate: numara pastrate/excluse pe fiecare filtru (fara R).
sigma R = 1,54 (confirmarea N1)."""
import json, math, statistics as st
from multiprocessing import Pool
from lotb import *  # noqa

def strip(sym):
    return [{k: v for k, v in t.items() if k != "net"} for t in features(sym)]

if __name__ == "__main__":
    with Pool(4) as p: res = p.map(strip, universe_A())
    tr = [t for r in res for t in r]
    Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80); sd = 1.5396697266176387
    out = {"n": len(tr)}
    for name, f in FILTERS.items():
        nk = sum(1 for t in tr if f(t)); ne = len(tr) - nk
        se = sd * math.sqrt(3) * math.sqrt(1 / nk + 1 / ne) if ne else None
        out[name] = {"kept": nk, "excl": ne, "mde_deff3_holm_lot_m3": zs(0.05 / 3) * se if se else None,
                     "mde_deff3_cum95": zs(0.05 / 95) * se if se else None}
    out["missing"] = {"taker": sum(1 for t in tr if t["taker_share"] is None), "crowded": sum(1 for t in tr if t["crowded"] is None),
                      "volshock": sum(1 for t in tr if t["volshock"] is None)}
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
