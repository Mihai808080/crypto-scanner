"""Lot GL — rulare cu semn (DUPA preinregistrare)."""
import os, sys, json, math, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import lotgl as L
from backtests.search import stats2  # noqa
M_CUM = 500
if __name__ == "__main__":
    B = L.load(); e = L.run_strategy(B); net = [x["net"] for x in e]; n = len(net); m = sum(net) / n; sd = st.stdev(net); se = sd / math.sqrt(n)
    p = 2 * (1 - st.NormalDist().cdf(abs(m / se)))
    nm = sorted(sum(x["null"][r] for x in e) / n for r in range(L.NNULL)); pct = sum(1 for v in nm if v < m) / len(nm)
    ys = {}
    for x in e: ys.setdefault(x["year"], []).append(x["net"])
    yok = [sum(v) / len(v) for v in ys.values() if len(v) >= 15]; srt = sorted(net)
    pre = [x["net"] for x in e if x["year"] < 2016]; post = [x["net"] for x in e if x["year"] >= 2016]
    lg = [x["net"] for x in e if x["dir"] == 1]; sh = [x["net"] for x in e if x["dir"] == -1]
    eq = 0; pk = 0; dd = 0
    for x in e: eq += x["net"]; pk = max(pk, eq); dd = min(dd, eq - pk)
    c = {"holm_lot": p <= 0.05 and m > 0, "bate_null_95": pct >= 0.95, "ani_2din3": sum(1 for v in yok if v > 0) / len(yok) >= 2 / 3,
         "fara_top1_pozitiv": sum(srt[: int(n * 0.99)]) / int(n * 0.99) > 0, "ambele_jumatati": sum(pre) / len(pre) > 0 and sum(post) / len(post) > 0}
    c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(stats2.holm({"H1": p}, 0.05, M_CUM).get("H1"))
    o = {"n": n, "mean_R": m, "ci": [m - 1.96 * se, m + 1.96 * se], "p": p, "gross_R": sum(x["gross"] for x in e) / n, "cost_R": sum(x["cost_r"] for x in e) / n,
         "net_pct": sum(x["net_pct"] for x in e) / n, "win": sum(1 for v in net if v > 0) / n, "null_mean": sum(nm) / len(nm), "null_pct": pct,
         "years": {y: [len(v), sum(v) / len(v)] for y, v in sorted(ys.items())}, "pre2016": sum(pre) / len(pre), "post2016": sum(post) / len(post),
         "long": [len(lg), sum(lg) / len(lg)], "short": [len(sh), sum(sh) / len(sh)], "maxdd_R": dd, "total_R": eq, "criterii": c}
    print(f"H1: n={n} net={m:+.3f}R CI[{o['ci'][0]:+.3f};{o['ci'][1]:+.3f}] p={p:.3f} brut={o['gross_R']:+.3f}R cost={o['cost_R']:.3f}R net%={o['net_pct']*100:+.3f}% castig={o['win']*100:.0f}% "
          f"null={o['null_mean']:+.3f}R pct={pct:.2f} pre2016={o['pre2016']:+.3f} post2016={o['post2016']:+.3f} long={o['long'][0]}/{o['long'][1]:+.3f} short={o['short'][0]}/{o['short'][1]:+.3f} "
          f"total={eq:+.1f}R maxDD={dd:.1f}R")
    print("   ani", {y: (a, round(b, 3)) for y, (a, b) in o["years"].items()}); print("   VERDICT", c)
    json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_lotGL.json"), "w"), indent=1, default=float)
