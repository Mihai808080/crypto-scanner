"""Lot GR2 (MSS Mihai cu doua intrari 50/50 la 0,618/0,786, trailing a-d) — simulare; B_b se ia din cache-ul GR (varianta B, identica). Uz: python sim_gr.py core12 | univ   (univ = universul A nevazut, fara core-12; extensia declarata)."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lotGR_mss_mihai_ondo_20261231"))
import lotgr as G
from multiprocessing import Pool
OUT = os.path.join(G.CACHE, "lotGR2"); VARS = ("B_a", "B_b", "B_c", "B_d"); OLD = os.path.join(G.CACHE, "lotGR")


def one(sym):
    p = os.path.join(OUT, f"{sym}.json")
    if os.path.exists(p): return sym, "cache"
    L = G.load(sym)
    if L is None or len(L[0]) < 3000: return sym, "lipsa"
    b1, b4, fund, dv = L
    old = json.load(open(os.path.join(OLD, f"{sym}.json"))) if os.path.exists(os.path.join(OLD, f"{sym}.json")) else None
    res = {v: (old["B"] if (v == "B_b" and old) else G.simulate(b1, b4, fund, dv, "B", v[2])) for v in VARS}; res["setups"] = len(G.setups(b4))
    json.dump(res, open(p, "w")); return sym, {v: len(res[v]) for v in VARS}


if __name__ == "__main__":
    if sys.argv[1] == "core12": syms = list(G.H.SYMBOLS)
    else:
        sys.path.insert(0, os.path.join(G.CACHE, "..")); import evkit  # universul A declarat
        syms = [s for s in evkit.universe("A") if s not in G.H.SYMBOLS]
    with Pool(4) as pool:
        for k, (s, r) in enumerate(pool.imap_unordered(one, syms), 1): print(k, len(syms), s, r, flush=True)
