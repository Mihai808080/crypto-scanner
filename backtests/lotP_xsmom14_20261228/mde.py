"""MDE lot P INAINTE de rezultate: numar de saptamani si dispersia FARA SEMN (radacina mediei patratelor) a
randamentului saptamanal L/S. Nu se calculeaza nicio medie cu semn."""
import json, math, statistics as st
from lotp import *  # noqa
u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))["A"]
coins = [c for c in (Coin(r["symbol"]) for r in u) if c.first is not None]
w = portfolio(coins); n = len(w)
rms = math.sqrt(sum(x[1] ** 2 for x in w) / n)
Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
out = {"weeks": n, "median_universe": st.median(x[2] for x in w), "rms_weekly": rms,
       "mde_lot": zs(0.05) * rms / math.sqrt(n), "mde_cum109": zs(0.05 / 109) * rms / math.sqrt(n)}
print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
