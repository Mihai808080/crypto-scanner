"""Lot A (contor 89 -> 90): testul formal M1 simplu. Reguli: preinregistrare-lotA.md (publicata inainte de rulare)."""
import json, math, random, statistics
from multiprocessing import Pool
from lota import *  # noqa
from backtests.search import stats2

NNULL = 200
KEEP = ("symbol", "dir", "known_ts", "exit_ts", "exit_reason", "gross", "fee", "slip", "fund", "net", "liq", "filled_weight")

def task(sym):
    D = load(sym)
    real = [{k: t[k] for k in KEEP} for t in run(sym, D)]
    nul = []
    for s in range(NNULL):
        tr = run(sym, D, random.Random(f"null-{s}-{sym}"))
        nul.append((sum(t["net"] for t in tr), len(tr)))
    return sym, real, nul

mon = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m")
yr = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).year
mean = lambda xs: sum(xs) / len(xs) if xs else None

def cl_mean(ts, key="net", kf=mon):
    g = {}
    for t in ts: g.setdefault(kf(t), []).append(t[key])
    m = mean([t[key] for t in ts]); n = len(ts); G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}

def pf(xs):
    g = sum(x for x in xs if x > 0); l = -sum(x for x in xs if x < 0); return g / l if l else None

def portfolio(ts, risk=0.005):
    bym = {}
    for t in ts:
        m = datetime.fromtimestamp(t["exit_ts"] / 1000, timezone.utc).strftime("%Y-%m"); bym[m] = bym.get(m, 0) + t["net"] * risk
    ms = sorted(bym); eq = peak = dd = 0.0
    for m in ms:
        eq += bym[m]; peak = max(peak, eq); dd = max(dd, peak - eq)
    ev = sorted([(t["known_ts"], 1) for t in ts] + [(t["exit_ts"], -1) for t in ts]); cur = mx = 0
    for _, x in ev: cur += x; mx = max(mx, cur)
    return {"risk_per_trade": risk, "months": len(ms), "neg_months": sum(1 for m in ms if bym[m] < 0),
            "worst_month": min(bym.values()), "best_month": max(bym.values()), "total_return_simple": eq,
            "maxDD_simple": dd, "max_concurrent": mx}

if __name__ == "__main__":
    syms = universe_A()
    with Pool(4) as p: res = p.map(task, syms)
    tr = [t for _, r, _ in res for t in r]
    null_means = []
    for s in range(NNULL):
        S = sum(r[2][s][0] for r in res); N = sum(r[2][s][1] for r in res); null_means.append(S / N)
    prim = cl_mean(tr)
    real_mean = prim["mean"]; pct = sum(1 for x in null_means if x < real_mean) / NNULL
    years = {y: [sum(1 for t in tr if yr(t) == y), mean([t["net"] for t in tr if yr(t) == y])] for y in sorted({yr(t) for t in tr})}
    yrs_ok = [v for v in years.values() if v[0] >= 30]
    srt = sorted(t["net"] for t in tr); no_top5 = mean(srt[: int(len(srt) * 0.95)])
    stress = mean([t["gross"] - 2 * t["fee"] - 2 * t["slip"] + t["fund"] for t in tr])
    out = {"n_symbols": len(syms), "n_symbols_traded": sum(1 for _, r, _ in res if r), "primary": prim,
           "holm_m1": stats2.holm({"A1": prim["p"]}, 0.05, 1), "holm_m90": stats2.holm({"A1": prim["p"]}, 0.05, 90),
           "null": {"runs": NNULL, "mean_of_null": mean(null_means), "p95": sorted(null_means)[int(0.95 * NNULL)],
                    "max": max(null_means), "real_percentile": pct},
           "years": years, "years_pos_share_n30": sum(1 for v in yrs_ok if v[1] > 0) / len(yrs_ok),
           "mean_without_top5pct": no_top5,
           "components": {k: mean([t[k] for t in tr]) for k in ("gross", "fee", "slip", "fund", "net")},
           "stress_2x_costs": stress, "pf_net": pf([t["net"] for t in tr]), "win": mean([1.0 if t["net"] > 0 else 0.0 for t in tr]),
           "long": cl_mean([t for t in tr if t["dir"] == 1]), "short": cl_mean([t for t in tr if t["dir"] == -1]),
           "day_cluster": cl_mean(tr, kf=lambda t: t["known_ts"] // DAY),
           "symbol_cluster": cl_mean(tr, kf=lambda t: t["symbol"]),
           "by_liq": {name: cl_mean([t for t in tr if lo <= t["liq"] < hi]) if any(lo <= t["liq"] < hi for t in tr) else None
                      for name, lo, hi in (("<10M", 0, 10e6), ("10-50M", 10e6, 50e6), ("50-200M", 50e6, 200e6), (">=200M", 200e6, 1e30))},
           "symbols_positive_share_n20": None, "portfolio_0.5pct": portfolio(tr)}
    bys = {}
    for t in tr: bys.setdefault(t["symbol"], []).append(t["net"])
    big = [v for v in bys.values() if len(v) >= 20]
    out["symbols_positive_share_n20"] = [sum(1 for v in big if mean(v) > 0), len(big)]
    c = {"holm_lot": out["holm_m1"]["A1"] and prim["mean"] > 0, "beats_null_95": pct >= 0.95,
         "years_2of3": out["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": no_top5 > 0}
    c["CASTIGATOR"] = all(c.values()); out["verdict"] = c
    json.dump(out, open("results_lotA.json", "w"), indent=1, default=str)
    json.dump(null_means, open("null_means.json", "w"))
    print(json.dumps(out, indent=1, default=str))
