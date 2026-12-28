"""Lot E: UT Bot pe daily. Reguli: preinregistrare-lotE.md (publicata inainte de rulare)."""
import json, math, random
from multiprocessing import Pool
from lote import *  # noqa
from backtests.search import stats2

NNULL = 200
mean = lambda xs: sum(xs) / len(xs) if xs else None
mon = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m")
yr = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).year


def task(sym):
    b, ft, fr = load(sym)
    real = run(sym, b, ft, fr)
    nul = []
    for s in range(NNULL):
        tr = run(sym, b, ft, fr, random.Random(f"null-{s}-{sym}"))
        nul.append((sum(t["net"] for t in tr), len(tr)))
    return sym, real, nul


def cl_mean(ts, key="net", kf=mon):
    g = {}
    for t in ts: g.setdefault(kf(t), []).append(t[key])
    m = mean([t[key] for t in ts]); n = len(ts); G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


if __name__ == "__main__":
    syms = universe_A()
    with Pool(4) as p: res = p.map(task, syms)
    tr = [t for _, r, _ in res for t in r]
    null_means = [sum(r[2][s][0] for r in res) / max(1, sum(r[2][s][1] for r in res)) for s in range(NNULL)]
    prim = cl_mean(tr); pct = sum(1 for x in null_means if x < prim["mean"]) / NNULL
    years = {y: [sum(1 for t in tr if yr(t) == y), mean([t["net"] for t in tr if yr(t) == y])] for y in sorted({yr(t) for t in tr})}
    yok = [v for v in years.values() if v[0] >= 30]
    srt = sorted(t["net"] for t in tr)
    g = sum(x for x in srt if x > 0); l = -sum(x for x in srt if x < 0)
    out = {"primary": prim, "holm_m1": stats2.holm({"E1": prim["p"]}, 0.05, 1), "holm_m92": stats2.holm({"E1": prim["p"]}, 0.05, 92),
           "null": {"runs": NNULL, "mean": mean(null_means), "p95": sorted(null_means)[int(0.95 * NNULL)], "real_percentile": pct},
           "years": years, "years_pos_share_n30": sum(1 for v in yok if v[1] > 0) / len(yok),
           "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]), "pf_net": g / l if l else None,
           "win": mean([1.0 if t["net"] > 0 else 0.0 for t in tr]),
           "components": {k: mean([t[k] for t in tr]) for k in ("gross", "fee", "slip", "fund", "net")},
           "stress_2x_costs": mean([t["gross"] - 2 * t["fee"] - 2 * t["slip"] + t["fund"] for t in tr]),
           "long": cl_mean([t for t in tr if t["dir"] == 1]), "short": cl_mean([t for t in tr if t["dir"] == -1]),
           "reasons": {r: sum(1 for t in tr if t["reason"] == r) for r in ("stop", "stop_gap", "trail")},
           "half_taken_share": mean([1.0 if t["half"] else 0.0 for t in tr])}
    c = {"holm_lot": out["holm_m1"]["E1"] and prim["mean"] > 0, "beats_null_95": pct >= 0.95,
         "years_2of3": out["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": out["mean_without_top5pct"] > 0}
    c["CASTIGATOR"] = all(c.values()); out["verdict"] = c
    json.dump(out, open("results_lotE.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
