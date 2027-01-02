"""Lot GJ: `python run_gj.py mde` (fara semn) apoi, dupa preinregistrare, `python run_gj.py run [sarite...]`."""
import os, sys, json, math, statistics as stt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotgj import *  # noqa
M_CUM = 400
HYP = {"H1": "BTCUSDT", "H2": "ETHUSDT"}
Z = stt.NormalDist().inv_cdf


def one(sym):
    c, D_ok, P, X = series(sym); pos = positions(D_ok, P); tr, eq = backtest(c, D_ok, X, pos)
    return c, D_ok, P, X, pos, tr, eq


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); mode = sys.argv[1]; skip = set(sys.argv[2:])
    if mode == "mde":
        out = {}
        for h, s in HYP.items():
            _, D_ok, _, _, _, tr, _ = one(s); r = [x["ret"] for x in tr]; n = len(r); rms = math.sqrt(sum(v * v for v in r) / n)
            out[h] = {"sym": s, "n_trades": n, "zile": len(D_ok), "rms_trade": rms, "durata_mediana_zile": sorted(x["days"] for x in tr)[n // 2],
                      "mde_trade_deff3_m2": (Z(1 - 0.05 / 4) + Z(0.8)) * rms * math.sqrt(3 / n),
                      "mde_trade_deff1_m2": (Z(1 - 0.05 / 4) + Z(0.8)) * rms * math.sqrt(1 / n),
                      "n_pre_T5": sum(1 for x in tr if x["t"] < T5_START)}
            print(h, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out[h].items()})
        json.dump(out, open(os.path.join(here, "mde_GJ.json"), "w"), indent=1)
    else:
        run = [h for h in HYP if h not in skip]; res = {}; ps = {}
        for h in run:
            s = HYP[h]; c, D_ok, P, X, pos, tr, eq = one(s); r = [x["ret"] for x in tr]; n = len(r)
            m = sum(r) / n; sd = stt.stdev(r); se = sd / math.sqrt(n); t = m / se
            p = 2 * (1 - stt.NormalDist().cdf(abs(t))); ps[h] = p
            tot = eq[-1][1] - 1
            short = backtest(c, D_ok, X, {D: -1 for D in D_ok})[1]; hold = backtest(c, D_ok, X, {D: 1 for D in D_ok})[1]
            rnd = sorted(random_same_flips(c, D_ok, X, n, f"GJ-{s}-{k}") - 1 for k in range(NRAND))
            yrs = {}
            for (D, v), (D0, v0) in zip(eq[1:], eq[:-1]):
                y = YEAR(D) if "YEAR" in globals() else datetime.fromtimestamp(D / 1000, timezone.utc).year
                yrs.setdefault(y, [1.0])
                yrs[y][0] *= v / v0
            srt = sorted(r); pre = [x["ret"] for x in tr if x["t"] < T5_START]
            o = {"sym": s, "n": n, "mean_trade": m, "ci": [m - 1.96 * se, m + 1.96 * se], "p": p, "win": sum(1 for v in r if v > 0) / n,
                 "total": tot, "maxdd": maxdd(eq), "always_short_total": short[-1][1] - 1, "always_short_maxdd": maxdd(short),
                 "buyhold_total": hold[-1][1] - 1, "buyhold_maxdd": maxdd(hold),
                 "rand_mean": sum(rnd) / len(rnd), "rand_p95": rnd[int(0.95 * len(rnd))], "rand_pct": sum(1 for v in rnd if v < tot) / len(rnd),
                 "years": {y: v[0] - 1 for y, v in sorted(yrs.items())}, "mean_without_top5pct": sum(srt[: int(n * 0.95)]) / int(n * 0.95),
                 "pre_T5": {"n": len(pre), "mean": sum(pre) / len(pre) if pre else None},
                 "long_mean": stt.mean([x["ret"] for x in tr if x["dir"] == 1]), "short_mean": stt.mean([x["ret"] for x in tr if x["dir"] == -1])}
            res[h] = o
        hl = stats2.holm(ps, 0.05, len(run)); hc = stats2.holm(ps, 0.05, M_CUM)
        for h, o in res.items():
            full_yrs = [v for y, v in o["years"].items() if 2020 <= y <= 2025]
            cr = {"holm_lot": bool(hl.get(h)) and o["mean_trade"] > 0, "bate_random_95": o["rand_pct"] >= 0.95,
                  "bate_always_short": o["total"] > o["always_short_total"], "ani_2din3": sum(1 for v in full_yrs if v > 0) / len(full_yrs) >= 2 / 3,
                  "fara_top5_pozitiv": o["mean_without_top5pct"] > 0, "pre_T5_pozitiv": (o["pre_T5"]["mean"] or -1) > 0}
            cr["CASTIGATOR"] = all(cr.values()); cr["holm_cum"] = bool(hc.get(h)); o["criterii"] = cr
            print(f"{h} {o['sym']}: n={o['n']} medie/tranz={o['mean_trade']*100:+.2f}% CI[{o['ci'][0]*100:+.2f};{o['ci'][1]*100:+.2f}] p={o['p']:.3f} castig={o['win']*100:.0f}% "
                  f"| total={o['total']*100:+.0f}% maxDD={o['maxdd']*100:.0f}% | always-short={o['always_short_total']*100:+.0f}% (DD {o['always_short_maxdd']*100:.0f}%) "
                  f"| buy&hold={o['buyhold_total']*100:+.0f}% (DD {o['buyhold_maxdd']*100:.0f}%) | random flip: medie {o['rand_mean']*100:+.0f}% p95 {o['rand_p95']*100:+.0f}% pct {o['rand_pct']:.2f} "
                  f"| fara top5 {o['mean_without_top5pct']*100:+.2f}% | pre-T5 n={o['pre_T5']['n']} {((o['pre_T5']['mean'] or 0))*100:+.2f}% | long {o['long_mean']*100:+.2f}% short {o['short_mean']*100:+.2f}%")
            print("   ani", {y: f"{v*100:+.0f}%" for y, v in o["years"].items()})
            print("   VERDICT", cr)
        json.dump(res, open(os.path.join(here, "results_lotGJ.json"), "w"), indent=1, default=float)
