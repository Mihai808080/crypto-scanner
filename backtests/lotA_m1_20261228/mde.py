"""MDE INAINTE de rezultate: numara trade-urile M1 pe jumatatea A (fara a citi R);
sigma R = 1,540 din confirmarea N1 (12 monede 2024-26, date deja vazute)."""
import json, math, statistics as st
from multiprocessing import Pool
from lota import *  # noqa

def count(sym):
    D = load(sym); tr = run(sym, D)
    return sym, len(tr), sorted({datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m") for t in tr})

if __name__ == "__main__":
    syms = universe_A()
    with Pool(4) as p: res = p.map(count, syms)
    n = sum(r[1] for r in res); G = len(set(m for r in res for m in r[2]))
    sd = 1.5396697266176387; Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
    out = {"symbols": len(syms), "symbols_with_trades": sum(1 for r in res if r[1]), "n_trades": n, "months_G": G,
           "sigma_R": sd, "mde_naive_a05": zs(0.05) * sd / math.sqrt(n), "mde_deff3_a05": zs(0.05) * sd * math.sqrt(3 / n),
           "mde_deff3_holm_cum90": zs(0.05 / 90) * sd * math.sqrt(3 / n)}
    print(json.dumps(out, indent=1))
    json.dump(out, open("mde.json", "w"), indent=1)
