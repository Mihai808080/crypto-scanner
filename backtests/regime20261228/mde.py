"""MDE INAINTE de rezultate: numara doar cate setup-uri pastreaza fiecare filtru (sig_ts, dir, sym); nu citeste r_net."""
import json, math, statistics as st
from filters import *  # noqa

Z = lambda a: st.NormalDist().inv_cdf(a)
zs = lambda a: Z(1 - a / 2) + Z(0.80)
SD = 1.106
un, purged, b1u = trades_unseen()
oos, months, b1o = trades_lot6_oos()
br = Breadth(); msu = MSS8h(b1u); mso = MSS8h(b1o)
out = {"n_unseen": len(un), "purged": purged, "n_oos": len(oos)}
for name, fu, fo in [("P3", lambda t: p3_keep(t, br), lambda t: p3_keep(t, br)),
                     ("P4", lambda t: p4_keep(t, msu), lambda t: p4_keep(t, mso))]:
    nk = sum(1 for t in un if fu(t)); ne = len(un) - nk; se = SD * math.sqrt(1 / nk + 1 / ne)
    out[name] = {"unseen_kept": nk, "unseen_excl": ne, "oos_kept": sum(1 for t in oos if fo(t)),
                 "mde_diff_a05": zs(0.05) * se, "mde_diff_holm_lot": zs(0.025) * se, "mde_diff_holm_cum88": zs(0.05 / 88) * se}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mde.json"), "w"), indent=1)
