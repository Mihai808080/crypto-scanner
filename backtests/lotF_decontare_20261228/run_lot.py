"""Lot F: rulare. Reguli: preinregistrare-lotF.md (publicata inainte de rulare)."""
import json, math, random
from multiprocessing import Pool
from lotf import *  # noqa
from backtests.search import stats2

NNULL = 200
mean = lambda xs: sum(xs) / len(xs) if xs else None
yr = lambda e: datetime.fromtimestamp(e["T"] / 1000, timezone.utc).year


def task(s):
    return events(s)


def cl(vals, keys):
    g = {}
    for v, k in zip(vals, keys): g.setdefault(k, []).append(v)
    n = len(vals); m = sum(vals) / n; G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


def variant(ev, key, sgn):
    ev = [e for e in ev if e.get(key) is not None]
    d = lambda e: sgn * e["dir"]
    net = [d(e) * e[key] - e["cost"] for e in ev]; gross = [d(e) * e[key] for e in ev]
    day = [e["T"] // DAY for e in ev]
    prim = cl(net, day)
    rng = random.Random("lotF-null-" + key)
    nm = [mean([rng.choice((1, -1)) * e[key] - e["cost"] for e in ev]) for _ in range(NNULL)]
    years = {}
    for e, x in zip(ev, net): years.setdefault(yr(e), []).append(x)
    yrs = {y: [len(v), mean(v)] for y, v in sorted(years.items())}
    yok = [v for v in yrs.values() if v[0] >= 30]
    srt = sorted(net)
    bands, frb = {}, {}
    for e, x, gx in zip(ev, net, gross):
        b = "<10M" if e["liq"] < 10e6 else "10-50M" if e["liq"] < 50e6 else "50-200M" if e["liq"] < 200e6 else ">=200M"
        bands.setdefault(b, [[], []]); bands[b][0].append(x); bands[b][1].append(gx)
        a = abs(e["fr_prev"]); f = "0.05-0.1%" if a < 0.001 else "0.1-0.3%" if a < 0.003 else ">=0.3%"
        frb.setdefault(f, [[], []]); frb[f][0].append(x); frb[f][1].append(gx)
    sh = [(x, e["T"] // DAY) for e, x in zip(ev, net) if d(e) == -1]
    lo = [(x, e["T"] // DAY) for e, x in zip(ev, net) if d(e) == 1]
    return {"primary": prim, "gross": cl(gross, day), "mean_cost": mean([e["cost"] for e in ev]),
            "null": {"mean": mean(nm), "p95": sorted(nm)[int(0.95 * NNULL)], "real_percentile": sum(1 for x in nm if x < prim["mean"]) / NNULL},
            "years": yrs, "years_pos_share_n30": sum(1 for v in yok if v[1] > 0) / len(yok),
            "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]),
            "short_side": cl([a for a, _ in sh], [b for _, b in sh]) if len(sh) > 30 else None,
            "long_side": cl([a for a, _ in lo], [b for _, b in lo]) if len(lo) > 30 else None,
            "by_liq": {b: {"n": len(v[0]), "net": mean(v[0]), "gross": mean(v[1])} for b, v in bands.items()},
            "by_funding": {b: {"n": len(v[0]), "net": mean(v[0]), "gross": mean(v[1])} for b, v in frb.items()},
            "stress_2x_costs": mean([d(e) * e[key] - 2 * e["cost"] for e in ev])}


if __name__ == "__main__":
    with Pool(4) as p: res = p.map(task, universe("A"))
    ev = [e for r in res for e in r]
    out = {"n_events": len(ev), "F1": variant(ev, "r1", 1), "F2": variant(ev, "r2", -1)}
    ps = {"F1": out["F1"]["primary"]["p"], "F2": out["F2"]["primary"]["p"]}
    h2 = stats2.holm(ps, 0.05, 2); h95 = stats2.holm(ps, 0.05, 95)
    for k in ("F1", "F2"):
        v = out[k]; v["holm_m2"] = h2[k]; v["holm_m95"] = h95[k]
        c = {"holm_lot": h2[k] and v["primary"]["mean"] > 0, "beats_null_95": v["null"]["real_percentile"] >= 0.95,
             "years_2of3": v["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); v["verdict"] = c
    json.dump(out, open("results_lotF.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
