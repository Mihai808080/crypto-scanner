"""MDE lot H INAINTE de rezultate: numara trade-urile (fara R). sigma R = 1,3 presupus dinainte
(pierderea plafonata la ~-1R de stop, castig deschis pe 10 zile)."""
import json, math, statistics as st
from multiprocessing import Pool
from loth import *  # noqa

def task(s):
    return [(t["entry_ts"], t["sig_dir"]) for t in trades(s)]

if __name__ == "__main__":
    with Pool(4) as p: res = p.map(task, universe("A"))
    tr = [x for r in res for x in r]
    n = len(tr); mon = {datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y-%m") for t, _ in tr}
    wk = {t // (7 * DAY) for t, _ in tr}
    Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80); sd = 1.3
    out = {"n_trades": n, "months_G": len(mon), "weeks_G": len(wk), "share_long": sum(1 for _, d in tr if d == 1) / n, "sigma_R_assumed": sd}
    for nm, deff in (("deff3", 3.0), ("deff8", 8.0), ("deff16", 16.0)):
        out[f"mde_{nm}_a05"] = zs(0.05) * sd * math.sqrt(deff / n); out[f"mde_{nm}_cum99"] = zs(0.05 / 99) * sd * math.sqrt(deff / n)
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
