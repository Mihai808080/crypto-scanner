"""Lot GQ — MDE (fara semn) si rulare cu semn. Uz: python stats_gq.py mde | run"""
import os, sys, json, glob, math, statistics as st, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
from backtests.search import stats2  # noqa
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotGQ"); FAM = ("A", "B15", "B1H", "C"); ICC = 0.2; M_CUM = 500; GATE = 0.15
Z = st.NormalDist().inv_cdf


def load():
    T = {h: [] for h in ("REF",) + FAM}
    for f in glob.glob(os.path.join(OUT, "*.json")):
        d = json.load(open(f)); s = os.path.basename(f)[:-5]
        for h, v in d.items():
            for x in v: x["sym"] = s; T[h].append(x)
    return T


day = lambda t: t["t"] // 86400000


def cl_se(v, keys):
    g = {}
    for x, k in zip(v, keys): g.setdefault(k, []).append(x)
    n = len(v); m = sum(v) / n; G = len(g)
    return math.sqrt(G / (G - 1) * sum((sum(a) - m * len(a)) ** 2 for a in g.values())) / n


def mde(T):
    o = {}
    for h in ("REF",) + FAM:
        v = [x["r"] for x in T[h]]; n = len(v)
        if n < 30: o[h] = {"n": n, "mde": None}; continue
        rms = math.sqrt(sum(x * x for x in v) / n); days = len({day(x) for x in T[h]}); mb = n / days; deff = 1 + (mb - 1) * ICC
        o[h] = {"n": n, "zile_cu_tranz": days, "rms_R": rms, "deff": deff, "mde_R": (Z(1 - 0.05 / 8) + Z(.8)) * rms * math.sqrt(deff / n),
                "fill_mediu": sum(x["fill"] for x in T[h]) / n}
        o[h]["trece"] = o[h]["mde_R"] <= GATE if h != "REF" else "referinta"
    return o


def run(T, run_h):
    ps = {}; res = {}
    ref = T["REF"]; mref = sum(x["r"] for x in ref) / len(ref)
    for h in ("REF",) + tuple(run_h):
        X = sorted(T[h], key=lambda x: x["t"]); v = [x["r"] for x in X]; n = len(v); m = sum(v) / n; se = cl_se(v, [day(x) for x in X])
        p = 2 * (1 - st.NormalDist().cdf(abs(m / se)))
        if h != "REF": ps[h] = p
        ys = {}
        for x in X: ys.setdefault(dt.datetime.utcfromtimestamp(x["t"] / 1000).year, []).append(x["r"])
        yok = [sum(a) / len(a) for a in ys.values() if len(a) >= 30]; half = n // 2; srt = sorted(v)
        ex = {}
        for x in X: ex[x["why"]] = ex.get(x["why"], 0) + 1
        res[h] = {"n": n, "mean": m, "ci": [m - 1.96 * se, m + 1.96 * se], "p": p, "mean_motor": sum(x["r_eng"] for x in X) / n, "win": sum(1 for a in v if a > 0) / n,
                  "fill": sum(x["fill"] for x in X) / n, "simboluri": len({x["sym"] for x in X}), "ani": {y: [len(a), sum(a) / len(a)] for y, a in sorted(ys.items())},
                  "ani_poz": (sum(1 for a in yok if a > 0) / len(yok)) if yok else None, "h1": sum(v[:half]) / half, "h2": sum(v[half:]) / (n - half),
                  "fara_top1": sum(srt[: int(n * 0.99)]) / int(n * 0.99), "total": sum(v), "iesiri": ex, "minus_REF": m - mref,
                  "prima": str(dt.datetime.utcfromtimestamp(X[0]["t"] / 1000).date()), "ultima": str(dt.datetime.utcfromtimestamp(X[-1]["t"] / 1000).date())}
    hl = stats2.holm(ps, 0.05, len(run_h)); hc = stats2.holm(ps, 0.05, M_CUM)
    for h in run_h:
        o = res[h]
        c = {"holm_lot": bool(hl.get(h)) and o["mean"] > 0, "bate_REF": o["mean"] > mref, "ani_2din3": (o["ani_poz"] or 0) >= 2 / 3,
             "fara_top1_pozitiv": o["fara_top1"] > 0, "ambele_jumatati": o["h1"] > 0 and o["h2"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc.get(h)); o["criterii"] = c
    return res


if __name__ == "__main__":
    T = load()
    if sys.argv[1] == "mde":
        o = mde(T); print(json.dumps(o, indent=1)); json.dump(o, open(os.path.join(HERE, "mde_GQ.json"), "w"), indent=1)
    else:
        M = json.load(open(os.path.join(HERE, "mde_GQ.json"))); runh = [h for h in FAM if M[h].get("trece") is True]
        res = run(T, runh)
        for h, o in res.items():
            print(f"{h}: n={o['n']} ({o['simboluri']} monede, {o['prima']}..{o['ultima']}) bani={o['mean']:+.3f} CI[{o['ci'][0]:+.3f};{o['ci'][1]:+.3f}] p={o['p']:.4f} "
                  f"motor={o['mean_motor']:+.3f} castig={o['win']*100:.0f}% umplere={o['fill']:.2f} jum={o['h1']:+.3f}/{o['h2']:+.3f} faraTop1={o['fara_top1']:+.3f} "
                  f"total={o['total']:+.0f} vsREF={o['minus_REF']:+.3f} iesiri={o['iesiri']}")
            print("   ani", {y: (a, round(b, 3)) for y, (a, b) in o["ani"].items()})
            if "criterii" in o: print("   VERDICT", o["criterii"])
        json.dump(res, open(os.path.join(HERE, "results_lotGQ.json"), "w"), indent=1)
