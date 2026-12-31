"""Lot GS — rulare cu semn (DUPA preinregistrare): doar H1 BTC (ETH sarit fara putere)."""
import os, sys, json, math, random, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import lotgs as G
from backtests.search import stats2  # noqa
e = G.events("btc"); x = [v["x"] for v in e]; n = len(x); m = sum(x) / n; se = st.stdev(x) / math.sqrt(n); p = 2 * (1 - st.NormalDist().cdf(abs(m / se)))
rng = random.Random("GS"); D = G.load("btc"); days = sorted(D)[:-1]; ret = {d: D[d][1] / D[d][0] - 1 for d in days}
# null: ferestre de 5 zile la intamplare in aceeasi luna (fara TOM), minus acelasi control
nul = []
import datetime as dt
for _ in range(1000):
    s = 0.0
    for v in e:
        y, mo = map(int, v["luna"].split("-")); st0 = dt.date(y, mo, 4) + dt.timedelta(days=rng.randrange(0, 20))
        r = 1.0
        for k in range(5): r *= 1 + ret.get(st0 + dt.timedelta(days=k), 0.0)
        s += r - 1 - G.COST - v["ctrl5"]
    nul.append(s / n)
nul.sort(); pct = sum(1 for v in nul if v < m) / len(nul)
ys = {}
for v in e: ys.setdefault(v["an"], []).append(v["x"])
yp = sum(1 for a in ys.values() if sum(a) / len(a) > 0) / len(ys); srt = sorted(x); half = n // 2
c = {"p_ok": p <= 0.05 and m > 0, "bate_null_95": pct >= 0.95, "ani_2din3": yp >= 2 / 3, "fara_top1_pozitiv": sum(srt[:-2]) / (n - 2) > 0,
     "ambele_jumatati": sum(x[:half]) / half > 0 and sum(x[half:]) / (n - half) > 0}
c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(stats2.holm({"H1": p}, 0.05, 500).get("H1"))
o = {"n": n, "mean_pct": m * 100, "ci": [(m - 1.96 * se) * 100, (m + 1.96 * se) * 100], "p": p, "tom_brut_pct": sum(v["tom"] for v in e) / n * 100,
     "ctrl5_pct": sum(v["ctrl5"] for v in e) / n * 100, "null_pct": pct, "null_mean_pct": sum(nul) / len(nul) * 100, "ani_poz": yp,
     "jum": [sum(x[:half]) / half * 100, sum(x[half:]) / (n - half) * 100], "ani": {y: [len(a), sum(a) / len(a) * 100] for y, a in sorted(ys.items())}, "criterii": c}
print(f"H1 BTC: n={n} TOM-control net={o['mean_pct']:+.2f}% CI[{o['ci'][0]:+.2f};{o['ci'][1]:+.2f}] p={p:.3f} TOM brut={o['tom_brut_pct']:+.2f}% control5={o['ctrl5_pct']:+.2f}% "
      f"null={o['null_mean_pct']:+.2f}% pct={pct:.2f} ani poz={yp:.2f} jum={o['jum'][0]:+.2f}/{o['jum'][1]:+.2f}")
print("   ani", {y: (a, round(b, 2)) for y, (a, b) in o["ani"].items()}); print("   VERDICT", c)
json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_lotGS.json"), "w"), indent=1)
