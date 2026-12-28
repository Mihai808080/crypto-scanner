"""Lot I: rulare. Reguli: preinregistrare-lotI.md (publicata inainte de rulare)."""
import json, math, random, sys
from loti import *  # noqa
from backtests.search import stats2

NNULL = 200
HALF = sys.argv[1] if len(sys.argv) > 1 else "A"
mean = lambda xs: sum(xs) / len(xs) if xs else None
mon = lambda t: datetime.fromtimestamp(t["entry_ts"] / 1000, timezone.utc).strftime("%Y-%m")
yr = lambda t: datetime.fromtimestamp(t["entry_ts"] / 1000, timezone.utc).year


def cl(ts, key="net"):
    g = {}
    for t in ts: g.setdefault(mon(t), []).append(t[key])
    n = len(ts); m = mean([t[key] for t in ts]); G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


if __name__ == "__main__":
    tr = run(HALF)
    prim = cl(tr)
    rng = random.Random("lotI-null-" + HALF)
    nm = [mean([rng.choice((1, -1)) * (t["u"] + t["fu"]) - t["cost"] for t in tr]) for _ in range(NNULL)]
    years = {}
    for t in tr: years.setdefault(yr(t), []).append(t["net"])
    yrs = {y: [len(v), mean(v)] for y, v in sorted(years.items())}
    yok = [v for v in yrs.values() if v[0] >= 30]
    srt = sorted(t["net"] for t in tr)
    g = sum(x for x in srt if x > 0); l = -sum(x for x in srt if x < 0)
    band = lambda x: "20-50M" if x < 50e6 else "50-200M" if x < 200e6 else ">=200M"
    out = {"half": HALF, "primary": prim, "gross": cl(tr, "gross"),
           "holm_m1": stats2.holm({"I1": prim["p"]}, 0.05, 1)["I1"], "holm_m100": stats2.holm({"I1": prim["p"]}, 0.05, 100)["I1"],
           "null": {"mean": mean(nm), "p95": sorted(nm)[int(0.95 * NNULL)], "real_percentile": sum(1 for x in nm if x < prim["mean"]) / NNULL},
           "years": yrs, "years_pos_share_n30": sum(1 for v in yok if v[1] > 0) / len(yok),
           "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]), "pf_net": g / l if l else None,
           "win": mean([1.0 if t["net"] > 0 else 0.0 for t in tr]),
           "components": {k: mean([t[k] for t in tr]) for k in ("gross", "fund", "cost", "net")},
           "stress_2x_costs": mean([t["net"] - t["cost"] for t in tr]),
           "by_reason": {r: {"n": len(v), "net": mean(v)} for r in ("zero", "stop", "end", "gap_date")
                         for v in [[t["net"] for t in tr if t["reason"] == r]] if v},
           "by_liq_min": {b: {"n": len(v), "net": mean(v)} for b in ("20-50M", "50-200M", ">=200M")
                          for v in [[t["net"] for t in tr if band(t["liq_min"]) == b]] if v},
           "mean_days": mean([t["days"] for t in tr])}
    c = {"holm_lot": out["holm_m1"] and prim["mean"] > 0, "beats_null_95": out["null"]["real_percentile"] >= 0.95,
         "years_2of3": out["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": out["mean_without_top5pct"] > 0}
    c["CASTIGATOR"] = all(c.values())
    c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and prim["mean"] > 0 and prim["p"] >= 0.05
    out["verdict"] = c
    json.dump(out, open(f"results_lotI_{HALF}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
