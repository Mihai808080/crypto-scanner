"""MDE lot E INAINTE de rezultate: numara trade-urile UT Bot daily pe jumatatea A (fara R).
sigma R = 1,6 presupus (strategie trend cu trailing, coada lunga; similar cu M1 1,54), declarat dinainte."""
import json, math, statistics as st
from lote import *  # noqa
n = 0; months = set(); nsym = 0
for s in universe_A():
    b, ft, fr = load(s); tr = run(s, b, ft, fr)
    if tr: nsym += 1
    n += len(tr); months |= {datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m") for t in tr}
Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80); sd = 1.6
out = {"n_trades": n, "symbols_traded": nsym, "months_G": len(months), "sigma_R_assumed": sd,
       "mde_deff3_a05": zs(0.05) * sd * math.sqrt(3 / n), "mde_deff3_cum92": zs(0.05 / 92) * sd * math.sqrt(3 / n)}
print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
