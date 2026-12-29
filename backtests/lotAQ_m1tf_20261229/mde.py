"""MDE lot AQ INAINTE de rezultate: numarari + dispersie R fara semn (sqrt(mean R^2)) pe A, pentru 4h/12h/1D si 8h.
Efectul de design al clusterizarii pe luna se calibreaza pe 8h din eroarea standard DEJA publicata a lotului A
(0,058R, CI [+0,075; +0,304], G=81) si se aplica la celelalte intervale prin acelasi ICC."""
import json, math, statistics as st
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotaq import *  # noqa
from multiprocessing import Pool
from datetime import datetime, timezone

mon = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m")
SE_8H_LOTA = (0.304 - 0.075) / (2 * 1.99)

if __name__ == "__main__":
    syms = lotao.universe("A"); out = {}
    for tf in ("8h", "4h", "12h", "1d"):
        with Pool(4) as p: res = p.map(coin_tf, [(s, tf, "mde") for s in syms], chunksize=4)
        ev = [x for r in res if r for x in r]; n = len(ev); G = len({mon(x) for x in ev}); mbar = n / G
        sd = math.sqrt(sum(x["net"] ** 2 for x in ev) / n)
        out[tf] = {"n": n, "months_G": G, "per_month": mbar, "sigma_unsigned": sd, "share_short": sum(1 for x in ev if x["dir"] == -1) / n,
                   "mean_cost_R": sum(x["fee"] + x["slip"] for x in ev) / n, "n_pre2024": sum(1 for x in ev if x["known_ts"] < 1704067200000)}
    o8 = out["8h"]; deff8 = (SE_8H_LOTA / (o8["sigma_unsigned"] / math.sqrt(o8["n"]))) ** 2
    icc = (deff8 - 1) / (o8["per_month"] - 1); out["calibration"] = {"se_8h_lotA": SE_8H_LOTA, "deff_8h": deff8, "icc": icc}
    Z = st.NormalDist().inv_cdf
    for tf in ("4h", "12h", "1d"):
        o = out[tf]; deff = 1 + (o["per_month"] - 1) * icc; se = o["sigma_unsigned"] * math.sqrt(deff / o["n"])
        o["se_est"] = se; o["mde_lot_m3"] = (Z(1 - 0.05 / 6) + Z(0.8)) * se; o["mde_cum_m151"] = (Z(1 - 0.05 / 302) + Z(0.8)) * se
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
