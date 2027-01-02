"""Lot GP — rulare cu semn (DUPA preinregistrare)."""
import os, sys, json, math, random, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import lotgp as G
from backtests.search import stats2  # noqa
M_CUM = 500
if __name__ == "__main__":
    t, amb = G.trades(); x = [v["net"] for v in t]; n = len(x); m = sum(x) / n; se = st.stdev(x) / math.sqrt(n)
    p = 2 * (1 - st.NormalDist().cdf(abs(m / se)))
    sg = [v["dir"] for v in t]; g = [v["gross"] * v["dir"] for v in t]; rng = random.Random("GP"); perm = []
    for _ in range(G.NPERM):
        rng.shuffle(sg); perm.append(sum(s * a - 2 * G.COST_LEG for s, a in zip(sg, g)) / n)
    perm.sort(); pct = sum(1 for v in perm if v < m) / len(perm)
    ys = {}
    for v in t: ys.setdefault(v["d"].year, []).append(v["net"])
    yok = [sum(a) / len(a) for a in ys.values() if len(a) >= 30]; srt = sorted(x)
    pre = [v["net"] for v in t if v["d"].year < 2019]; post = [v["net"] for v in t if v["d"].year >= 2019]
    lg = [v["net"] for v in t if v["dir"] == 1]; sh = [v["net"] for v in t if v["dir"] == -1]
    c = {"holm_lot": p <= 0.05 and m > 0, "bate_permutare_95": pct >= 0.95, "ani_2din3": sum(1 for v in yok if v > 0) / len(yok) >= 2 / 3,
         "fara_top1_pozitiv": sum(srt[: int(n * 0.99)]) / int(n * 0.99) > 0, "ambele_jumatati": sum(pre) / len(pre) > 0 and sum(post) / len(post) > 0}
    c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(stats2.holm({"H1": p}, 0.05, M_CUM).get("H1"))
    sens = {}
    for cl in (0, 0.00015, 0.0003, 0.0005): sens[str(cl)] = (sum(v["gross"] for v in t) / n - 2 * cl) * 100
    o = {"n": n, "ambigue": amb, "mean_pct": m * 100, "ci": [(m - 1.96 * se) * 100, (m + 1.96 * se) * 100], "p": p, "gross_pct": sum(v["gross"] for v in t) / n * 100,
         "pts_medii": sum(v["pts"] for v in t) / n, "win": sum(1 for v in x if v > 0) / n, "perm_mean_pct": sum(perm) / len(perm) * 100, "perm_pct": pct,
         "long": [len(lg), sum(lg) / len(lg) * 100], "short": [len(sh), sum(sh) / len(sh) * 100], "pre2019": sum(pre) / len(pre) * 100, "post2019": sum(post) / len(post) * 100,
         "years": {y: [len(a), sum(a) / len(a) * 100] for y, a in sorted(ys.items())}, "cost_sens_net_pct": sens, "total_pct": sum(x) * 100, "criterii": c}
    print(f"H1: n={n} net={m*100:+.4f}%/tr CI[{o['ci'][0]:+.4f};{o['ci'][1]:+.4f}] p={p:.3f} brut={o['gross_pct']:+.4f}% puncte={o['pts_medii']:+.2f} castig={o['win']*100:.0f}% "
          f"permutare={o['perm_mean_pct']:+.4f}% pct={pct:.2f} long={o['long'][0]}/{o['long'][1]:+.4f} short={o['short'][0]}/{o['short'][1]:+.4f} pre2019={o['pre2019']:+.4f} post2019={o['post2019']:+.4f} total={o['total_pct']:+.0f}%")
    print("   cost/picior -> net%", {k: round(v, 4) for k, v in sens.items()})
    print("   ani", {y: (a, round(b, 3)) for y, (a, b) in o["years"].items()}); print("   VERDICT", c)
    json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_lotGP.json"), "w"), indent=1, default=str)
