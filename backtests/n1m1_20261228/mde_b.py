"""MDE varianta B INAINTE de rezultatul filtrului: numara pastrate/excluse pe esantionul decisiv marit (fara R);
sigma R din confirmare (12 monede 2024-26, deja vazuta)."""
import json, math, statistics as st
from n1 import *  # noqa

Z = lambda a: st.NormalDist().inv_cdf(a); zs = lambda a: Z(1 - a / 2) + Z(0.80)
tr = m1_trades(); dec12, conf, straddle = split(tr); br = Breadth()
ex, missing, cover = m1_trades_extra()
dec = dec12 + ex
sd = st.stdev([t["R"] for t in conf])
nk = sum(1 for t in dec if keep(t, br)); ne = len(dec) - nk
se = sd * math.sqrt(1 / nk + 1 / ne)
out = {"extra_used": sorted(cover), "extra_missing": missing, "extra_first_bar": cover,
       "n_dec12": len(dec12), "n_extra": len(ex), "n_decisive": len(dec), "decisive_kept": nk, "decisive_excl": ne,
       "extra_kept": sum(1 for t in ex if keep(t, br)), "sigma_R_confirm": sd,
       "mde_diff_a05_holm_lot_m1": zs(0.05) * se, "mde_diff_holm_cum89": zs(0.05 / 89) * se}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mde_b.json"), "w"), indent=1)
