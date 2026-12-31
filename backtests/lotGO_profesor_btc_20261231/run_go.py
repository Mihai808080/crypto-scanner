"""Lot GO (corectat) — rulare cu semn, DUPA preinregistrare."""
import os, sys, json, math, random, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import lotgo as G
from backtests.search import stats2  # noqa
M_CUM = 500
if __name__ == "__main__":
    D = G.load(); r = G.daily(D); x = [v["net"] for v in r]; n = len(x); m = sum(x) / n; se = G.nw_se(x)
    p = 2 * (1 - st.NormalDist().cdf(abs(m / se)))
    w = [v["w"] for v in r]; rt = [v["ret"] for v in r]; cst = [v["gross"] - v["net"] for v in r]; rng = random.Random("GO"); nul = []
    for _ in range(G.NSHIFT):
        s = rng.randrange(30, n - 30); ws = w[s:] + w[:s]; nul.append(sum(a * b for a, b in zip(ws, rt)) / n - sum(cst) / n)
    nul.sort(); pct = sum(1 for v in nul if v < m) / len(nul)
    ys = {}
    for v in r: ys.setdefault(v["d"].year, []).append(v["net"])
    yok = [sum(a) / len(a) for a in ys.values() if len(a) >= 200]; srt = sorted(x)
    oos = [v for v in r if v["d"] < G.PAPER_START or v["d"] > G.PAPER_END]; pre = [v for v in r if v["d"] < G.PAPER_START]; post = [v for v in r if v["d"] > G.PAPER_END]
    ins = [v for v in r if G.PAPER_START <= v["d"] <= G.PAPER_END]
    mo = lambda q: sum(v["net"] for v in q) / len(q)
    c = {"holm_lot": p <= 0.05 and m > 0, "bate_null_95": pct >= 0.95, "ani_2din3": sum(1 for v in yok if v > 0) / len(yok) >= 2 / 3,
         "fara_top1_pozitiv": sum(srt[: int(n * 0.99)]) / int(n * 0.99) > 0, "nevazut_pozitiv": mo(oos) > 0}
    c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(stats2.holm({"H1": p}, 0.05, M_CUM).get("H1"))
    btc = [{"d": v["d"], "net": v["ret"], "w": 1} for v in r]
    o = {"n": n, "mean_pct_zi": m * 100, "ci": [(m - 1.96 * se) * 100, (m + 1.96 * se) * 100], "p_nw": p, "null_mean_pct": sum(nul) / len(nul) * 100, "null_pct": pct,
         "tot": G.summary(r), "nevazut": {"zile": len(oos), "mean_pct_zi": mo(oos) * 100, "pre2015": G.summary(pre), "dupa_lucrare": G.summary(post)},
         "perioada_lucrarii": G.summary(ins), "btc_hold": G.summary(btc), "ani": {y: [len(a), sum(a) / len(a) * 100] for y, a in sorted(ys.items())},
         "cost_25bp": G.summary(G.daily(D, cost=0.0025)), "cost_50bp": G.summary(G.daily(D, cost=0.005)), "lag1": G.summary(G.daily(D, lag=1)), "criterii": c}
    f = lambda s: f"CAGR {s['cagr']*100:+.1f}% vol {s['vol']*100:.0f}% Sharpe {s['sharpe']:.2f} DD {s['maxdd']*100:.0f}% in piata {s['in_piata']*100:.0f}%"
    print(f"H1: n={n} net={m*100:+.4f}%/zi CI[{o['ci'][0]:+.4f};{o['ci'][1]:+.4f}] p={p:.4f} null={o['null_mean_pct']:+.4f}% pct={pct:.3f}")
    print("  tot           ", f(o["tot"])); print("  perioada hartiei", f(o["perioada_lucrarii"])); print("  nevazut pre2015", f(o["nevazut"]["pre2015"]))
    print("  dupa lucrare  ", f(o["nevazut"]["dupa_lucrare"])); print("  nevazut medie  ", f"{o['nevazut']['mean_pct_zi']:+.4f}%/zi"); print("  BTC hold      ", f(o["btc_hold"]))
    print("  cost 25bp     ", f(o["cost_25bp"])); print("  cost 50bp     ", f(o["cost_50bp"])); print("  lag 1 zi      ", f(o["lag1"]))
    print("  ani", {y: (a, round(b, 3)) for y, (a, b) in o["ani"].items()}); print("  VERDICT", c)
    json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_lotGO.json"), "w"), indent=1, default=str)
