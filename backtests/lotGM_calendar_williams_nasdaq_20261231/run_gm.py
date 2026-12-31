"""Lot GM — rulare cu semn (DUPA preinregistrare). Uz: python run_gm.py [sarite...]"""
import os, sys, json, math, random, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import lotgm as G
from backtests.search import stats2  # noqa
M_CUM = 500
if __name__ == "__main__":
    skip = set(sys.argv[1:]); run = [h for h in ("H1", "H2", "H3") if h not in skip]; R = G.rows(); res = {}; ps = {}
    for h in run:
        pos = G.positions(R, h); t = G.trades(R, pos); net = [x["net"] for x in t]; n = len(net); m = sum(net) / n; se = st.stdev(net) / math.sqrt(n)
        p = 2 * (1 - st.NormalDist().cdf(abs(m / se))); ps[h] = p
        ks = list(pos); sg = [pos[k] for k in ks]; rng = random.Random(f"GM-{h}"); perm = []
        for _ in range(G.NPERM):
            rng.shuffle(sg); perm.append(sum(s * R[k]["r"] - G.COST for k, s in zip(ks, sg)) / n)
        perm.sort(); pct = sum(1 for v in perm if v < m) / len(perm)
        ys = {}
        for x in t: ys.setdefault(x["d"].year, []).append(x["net"])
        yok = [sum(v) / len(v) for v in ys.values() if len(v) >= 30]; srt = sorted(net)
        pre = [x["net"] for x in t if x["d"].year < 2014]; post = [x["net"] for x in t if x["d"].year >= 2014]
        res[h] = {"n": n, "mean_pct": m * 100, "ci": [(m - 1.96 * se) * 100, (m + 1.96 * se) * 100], "p": p, "gross_pct": sum(x["gross"] for x in t) / n * 100,
                  "perm_mean_pct": sum(perm) / len(perm) * 100, "perm_pct": pct, "years": {y: [len(v), sum(v) / len(v) * 100] for y, v in sorted(ys.items())},
                  "years_pos": sum(1 for v in yok if v > 0) / len(yok), "fara_top1": sum(srt[: int(n * 0.99)]) / int(n * 0.99) * 100,
                  "pre2014": sum(pre) / len(pre) * 100, "post2014": sum(post) / len(post) * 100, "long_share": sum(1 for x in t if x["dir"] == 1) / n,
                  "total_pct": sum(net) * 100}
    hl = stats2.holm(ps, 0.05, len(run)); hc = stats2.holm(ps, 0.05, M_CUM)
    for h, o in res.items():
        c = {"holm_lot": bool(hl.get(h)) and o["mean_pct"] > 0, "bate_permutare_95": o["perm_pct"] >= 0.95, "ani_2din3": o["years_pos"] >= 2 / 3,
             "fara_top1_pozitiv": o["fara_top1"] > 0, "ambele_jumatati": o["pre2014"] > 0 and o["post2014"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc.get(h)); o["criterii"] = c
        print(f"{h}: n={o['n']} net={o['mean_pct']:+.4f}%/zi CI[{o['ci'][0]:+.4f};{o['ci'][1]:+.4f}] p={o['p']:.3f} brut={o['gross_pct']:+.4f}% long={o['long_share']*100:.0f}% "
              f"permutare={o['perm_mean_pct']:+.4f}% pct={o['perm_pct']:.2f} ani={o['years_pos']:.2f} pre2014={o['pre2014']:+.4f} post2014={o['post2014']:+.4f} total={o['total_pct']:+.0f}%")
        print("   ani", {y: (a, round(b, 3)) for y, (a, b) in o["years"].items()}); print("   VERDICT", c)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_lotGM.json"), "w"), indent=1, default=str)
