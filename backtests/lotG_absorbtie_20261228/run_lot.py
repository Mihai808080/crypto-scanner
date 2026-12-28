"""Lot G: rulare. Reguli: preinregistrare-lotG.md (publicata inainte de rulare)."""
import json, math, random, sys
from multiprocessing import Pool
from lotg import *  # noqa
from backtests.search import stats2

NNULL = 200
HALF = sys.argv[1] if len(sys.argv) > 1 else "A"
mean = lambda xs: sum(xs) / len(xs) if xs else None
yr = lambda e: datetime.fromtimestamp(e["t"] / 1000, timezone.utc).year


def cl(vals, keys):
    g = {}
    for v, k in zip(vals, keys): g.setdefault(k, []).append(v)
    n = len(vals); m = sum(vals) / n; G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


def variant(ev, key, ukey):
    net = [e[key] - e["cost"] for e in ev]; day = [e["t"] // DAY for e in ev]
    prim = cl(net, day)
    rng = random.Random("lotG-null-" + key + HALF)
    nm = [mean([rng.choice((1, -1)) * e[ukey] - e["cost"] for e in ev]) for _ in range(NNULL)]
    years = {}
    for e, x in zip(ev, net): years.setdefault(yr(e), []).append(x)
    yrs = {y: [len(v), mean(v)] for y, v in sorted(years.items())}
    yok = [v for v in yrs.values() if v[0] >= 30]
    srt = sorted(net)
    side = {}
    for e, x in zip(ev, net): side.setdefault("short" if e["dir"] == -1 else "long", []).append((x, e["t"] // DAY))
    bands = {}
    for e, x in zip(ev, net):
        b = "10-50M" if e["liq"] < 50e6 else "50-200M" if e["liq"] < 200e6 else ">=200M"
        bands.setdefault(b, []).append(x)
    return {"primary": prim, "gross": cl([e[key] for e in ev], day), "mean_cost": mean([e["cost"] for e in ev]),
            "null": {"mean": mean(nm), "p95": sorted(nm)[int(0.95 * NNULL)], "real_percentile": sum(1 for x in nm if x < prim["mean"]) / NNULL},
            "years": yrs, "years_pos_share_n30": sum(1 for v in yok if v[1] > 0) / len(yok) if yok else 0,
            "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]),
            "sides": {k: cl([a for a, _ in v], [b for _, b in v]) for k, v in side.items() if len(v) > 30},
            "by_liq": {b: {"n": len(v), "net": mean(v)} for b, v in bands.items()},
            "stress_2x_costs": mean([e[key] - 2 * e["cost"] for e in ev])}


if __name__ == "__main__":
    with Pool(4) as p: res = p.map(events, universe(HALF))
    ev = [e for r in res for e in r]
    out = {"half": HALF, "n_events": len(ev), "G1": variant(ev, "r24", "u24"), "G2": variant(ev, "r4", "u4")}
    ps = {"G1": out["G1"]["primary"]["p"], "G2": out["G2"]["primary"]["p"]}
    h2 = stats2.holm(ps, 0.05, 2); h98 = stats2.holm(ps, 0.05, 98)
    for k in ("G1", "G2"):
        v = out[k]; v["holm_m2"] = h2[k]; v["holm_m98"] = h98[k]
        c = {"holm_lot": h2[k] and v["primary"]["mean"] > 0, "beats_null_95": v["null"]["real_percentile"] >= 0.95,
             "years_2of3": v["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); v["verdict"] = c
    json.dump(out, open(f"results_lotG_{HALF}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
