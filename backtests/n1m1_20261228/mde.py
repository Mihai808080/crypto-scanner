"""MDE INAINTE de rezultatul filtrului: sigma R din perioada de confirmare (2024-26, deja vazuta, nu e statistica testata);
pe perioada decisiva numara doar pastrate/excluse (fara R)."""
import json, math, statistics as st
from n1 import *  # noqa

Z = lambda a: st.NormalDist().inv_cdf(a); zs = lambda a: Z(1 - a / 2) + Z(0.80)
tr = m1_trades(); dec, conf, straddle = split(tr); br = Breadth()
sd = st.stdev([t["R"] for t in conf])
nk = sum(1 for t in dec if keep(t, br)); ne = len(dec) - nk
se = sd * math.sqrt(1 / nk + 1 / ne)
out = {"n_all": len(tr), "n_decisive": len(dec), "n_confirm": len(conf), "straddle_excluded": straddle,
       "sigma_R_confirm": sd, "decisive_kept": nk, "decisive_excl": ne,
       "confirm_kept": sum(1 for t in conf if keep(t, br)),
       "mde_diff_a05_holm_lot_m1": zs(0.05) * se, "mde_diff_holm_cum89": zs(0.05 / 89) * se}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mde.json"), "w"), indent=1)
