"""Lot H: rulare. Reguli: preinregistrare-lotH.md (publicata inainte de rulare)."""
import json, math, random, sys
from multiprocessing import Pool
from loth import *  # noqa
from backtests.search import stats2

NNULL = 200
HALF = sys.argv[1] if len(sys.argv) > 1 else "A"
mean = lambda xs: sum(xs) / len(xs) if xs else None
mon = lambda t: datetime.fromtimestamp(t["entry_ts"] / 1000, timezone.utc).strftime("%Y-%m")
wk = lambda t: t["entry_ts"] // (7 * DAY)
yr = lambda t: datetime.fromtimestamp(t["entry_ts"] / 1000, timezone.utc).year


def task(sym):
    real = trades(sym)
    nul = []
    for s in range(NNULL):
        tr = trades(sym, random.Random(f"lotH-null-{HALF}-{s}-{sym}"))
        nul.append((sum(t["net"] for t in tr), len(tr)))
    return real, nul


def cl(ts, kf, key="net"):
    g = {}
    for t in ts: g.setdefault(kf(t), []).append(t[key])
    n = len(ts); m = mean([t[key] for t in ts]); G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


if __name__ == "__main__":
    with Pool(4) as p: res = p.map(task, universe(HALF))
    tr = [t for r, _ in res for t in r]
    nm = [sum(r[1][s][0] for r in res) / max(1, sum(r[1][s][1] for r in res)) for s in range(NNULL)]
    prim = cl(tr, mon)
    years = {}
    for t in tr: years.setdefault(yr(t), []).append(t["net"])
    yrs = {y: [len(v), mean(v)] for y, v in sorted(years.items())}
    yok = [v for v in yrs.values() if v[0] >= 30]
    srt = sorted(t["net"] for t in tr)
    g = sum(x for x in srt if x > 0); l = -sum(x for x in srt if x < 0)
    out = {"half": HALF, "primary": prim, "week_cluster": cl(tr, wk),
           "holm_m1": stats2.holm({"H1": prim["p"]}, 0.05, 1)["H1"], "holm_m99": stats2.holm({"H1": prim["p"]}, 0.05, 99)["H1"],
           "null": {"mean": mean(nm), "p95": sorted(nm)[int(0.95 * NNULL)], "real_percentile": sum(1 for x in nm if x < prim["mean"]) / NNULL},
           "years": yrs, "years_pos_share_n30": sum(1 for v in yok if v[1] > 0) / len(yok),
           "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]), "pf_net": g / l if l else None,
           "win": mean([1.0 if t["net"] > 0 else 0.0 for t in tr]),
           "components": {k: mean([t[k] for t in tr]) for k in ("gross", "fee", "slip", "fund", "net")},
           "stress_2x_costs": mean([t["gross"] - 2 * t["fee"] - 2 * t["slip"] + t["fund"] for t in tr]),
           "long": cl([t for t in tr if t["dir"] == 1], mon), "short": cl([t for t in tr if t["dir"] == -1], mon),
           "reasons": {r: sum(1 for t in tr if t["reason"] == r) for r in ("stop", "stop_gap", "time", "gap_date")},
           "mean_ret_pct": mean([t["ret_pct"] for t in tr])}
    c = {"holm_lot": out["holm_m1"] and prim["mean"] > 0, "beats_null_95": out["null"]["real_percentile"] >= 0.95,
         "years_2of3": out["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": out["mean_without_top5pct"] > 0}
    c["CASTIGATOR"] = all(c.values())
    c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and prim["mean"] > 0 and prim["p"] >= 0.05
    out["verdict"] = c
    json.dump(out, open(f"results_lotH_{HALF}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
