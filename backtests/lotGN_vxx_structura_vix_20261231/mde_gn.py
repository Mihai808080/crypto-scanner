"""Lot GN — validare indice sintetic vs VXX real + MDE (fara semn: se folosesc doar rms si eroarea Newey-West)."""
import os, sys, json, math, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lotgn as G
D = G.build(); Y = G.vxx_yahoo(); yd = sorted(Y)
yr = {yd[i]: Y[yd[i]] / Y[yd[i - 1]] - 1 for i in range(1, len(yd))}
pairs = [(x["r"], yr[x["d"]]) for x in D if x["d"] in yr]
a = [p[0] for p in pairs]; b = [p[1] for p in pairs]
corr = st.correlation(a, b); beta = st.covariance(a, b) / st.variance(a)
Z = st.NormalDist().inv_cdf; o = {"zile": len(D), "prima": str(D[0]["d"]), "ultima": str(D[-1]["d"]), "validare_zile": len(pairs), "corelatie_vxx": corr, "beta": beta,
     "contango_frac": sum(1 for x in D if x["sig_lag"]) / len(D)}
for h in ("H1", "H2"):
    pos = G.positions(D, h); sq = [(p * x["r"]) for p, x in zip(pos, D)]
    rms = math.sqrt(sum(v * v for v in sq) / len(sq));
    se_iid = rms / math.sqrt(len(sq))
    o[h] = {"rms_pct": rms * 100, "se_iid_pct": se_iid * 100, "mde_m2_pct": (Z(1 - 0.05 / 4) + Z(.8)) * se_iid * 100,
            "mde_cum_m500_pct": (Z(1 - 0.05 / 1000) + Z(.8)) * se_iid * 100}
print(json.dumps(o, indent=1, default=str)); json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mde_GN.json"), "w"), indent=1, default=str)
