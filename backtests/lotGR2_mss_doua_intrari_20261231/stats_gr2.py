"""Lot GR — MDE (fara semn) si rulare cu semn. Uz: python stats_gr.py mde | run"""
import os, sys, json, glob, math, statistics as st, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(HERE, "..", "lotGR_mss_mihai_ondo_20261231"))
from backtests.search import stats2  # noqa
import lotgr as G
OUT = os.path.join(G.CACHE, "lotGR2"); VARS = ("B_a", "B_b", "B_c", "B_d"); ICC = 0.2; M_CUM = 500; GATE = 0.15; Z = st.NormalDist().inv_cdf
day = lambda x: x["t"] // 86400000


sys.path.insert(0, os.path.join(G.CACHE, "..")); import evkit  # noqa
UA = set(evkit.universe("A"))


def load(univ):
    T = {v: [] for v in VARS}
    for f in glob.glob(os.path.join(OUT, "*.json")):
        s = os.path.basename(f)[:-5]
        if (s in G.H.SYMBOLS) == (univ == "univ"): continue
        if univ == "univ" and s not in UA: continue
        d = json.load(open(f))
        for v in VARS:
            for x in d[v]: x["sym"] = s; T[v].append(x)
    return T


def mde_one(X):
    n = len(X)
    if n < 30: return {"n": n, "mde": None, "trece": False}
    v = [x["r"] for x in X]; rms = math.sqrt(sum(a * a for a in v) / n); days = len({day(x) for x in X}); deff = 1 + (n / days - 1) * ICC
    m = (Z(1 - 0.05 / 8) + Z(.8)) * rms * math.sqrt(deff / n)
    return {"n": n, "simboluri": len({x["sym"] for x in X}), "rms": rms, "deff": deff, "mde": m, "fill": sum(x["fill"] for x in X) / n, "trece": m <= GATE}


def cl_se(v, keys):
    g = {}
    for a, k in zip(v, keys): g.setdefault(k, []).append(a)
    n = len(v); m = sum(v) / n; Gn = len(g)
    return math.sqrt(Gn / (Gn - 1) * sum((sum(a) - m * len(a)) ** 2 for a in g.values())) / n


if __name__ == "__main__":
    if sys.argv[1] == "mde":
        o = {u: {v: mde_one(load(u)[v]) for v in VARS} for u in ("core12", "univ")}
        print(json.dumps(o, indent=1)); json.dump(o, open(os.path.join(HERE, "mde_GR2.json"), "w"), indent=1)
    else:
        M = json.load(open(os.path.join(HERE, "mde_GR2.json"))); U = "core12" if M["core12"]["B_b"]["trece"] else "univ"
        runv = [v for v in VARS if M[U][v]["trece"]]; T = load(U); ps = {}; res = {}
        for v in runv:
            X = sorted(T[v], key=lambda x: x["t"]); a = [x["r"] for x in X]; n = len(a); m = sum(a) / n; se = cl_se(a, [day(x) for x in X])
            p = 2 * (1 - st.NormalDist().cdf(abs(m / se))); ps[v] = p
            ys = {}
            for x in X: ys.setdefault(dt.datetime.fromtimestamp(x["t"] / 1000, dt.timezone.utc).year, []).append(x["r"])
            yok = [sum(b) / len(b) for b in ys.values() if len(b) >= 30]; half = n // 2; srt = sorted(a); ex = {}
            for x in X: ex[x["why"]] = ex.get(x["why"], 0) + 1
            res[v] = {"univers": U, "n": n, "simboluri": len({x["sym"] for x in X}), "mean": m, "ci": [m - 1.96 * se, m + 1.96 * se], "p": p,
                      "brut": sum(x["r_gross"] for x in X) / n, "win": sum(1 for b in a if b > 0) / n, "fill": sum(x["fill"] for x in X) / n,
                      "ani": {y: [len(b), sum(b) / len(b)] for y, b in sorted(ys.items())}, "ani_poz": (sum(1 for b in yok if b > 0) / len(yok)) if yok else None,
                      "h1": sum(a[:half]) / half, "h2": sum(a[half:]) / (n - half), "fara_top1": sum(srt[: int(n * 0.99)]) / int(n * 0.99), "total": sum(a), "iesiri": ex,
                      "long": sum(1 for x in X if x["d"] == 1)}
        hl = stats2.holm(ps, 0.05, len(runv)); hc = stats2.holm(ps, 0.05, M_CUM)
        for v, o in res.items():
            c = {"holm_lot": bool(hl.get(v)) and o["mean"] > 0, "ani_2din3": (o["ani_poz"] or 0) >= 2 / 3, "fara_top1_pozitiv": o["fara_top1"] > 0,
                 "ambele_jumatati": o["h1"] > 0 and o["h2"] > 0}
            c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc.get(v)); o["criterii"] = c
            print(f"{v} [{U}]: n={o['n']} ({o['simboluri']} monede, long {o['long']}) bani={o['mean']:+.3f} CI[{o['ci'][0]:+.3f};{o['ci'][1]:+.3f}] p={o['p']:.4f} brut={o['brut']:+.3f} "
                  f"castig={o['win']*100:.0f}% umplere={o['fill']:.2f} jum={o['h1']:+.3f}/{o['h2']:+.3f} faraTop1={o['fara_top1']:+.3f} total={o['total']:+.0f} iesiri={o['iesiri']}")
            print("   ani", {y: (a_, round(b, 3)) for y, (a_, b) in o["ani"].items()}); print("   VERDICT", c)
        # descriptiv: core-12 (daca s-a rulat universul)
        if U == "univ":
            T2 = load("core12")
            for v in VARS:
                a = [x["r"] for x in T2[v]]
                if a: print(f"   descriptiv core-12 {v}: n={len(a)} bani={sum(a)/len(a):+.3f}")
        json.dump(res, open(os.path.join(HERE, "results_lotGR2.json"), "w"), indent=1)
