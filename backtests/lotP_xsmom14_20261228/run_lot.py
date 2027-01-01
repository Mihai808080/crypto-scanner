"""Lot P: rulare. Reguli: preinregistrare-lotP.md (publicata inainte de rulare). Argumente: A sau B, contor cumulat."""
import json, math, random, sys
from datetime import datetime, timezone
from lotp import *  # noqa
sys.path.insert(0, REPO)
from backtests.search import stats2  # noqa


def tstat(xs):
    n = len(xs); m = sum(xs) / n; se = statistics.stdev(xs) / math.sqrt(n)
    return {"n": n, "mean": m, "ci": [m - stats2.t_ppf(0.975, n - 1) * se, m + stats2.t_ppf(0.975, n - 1) * se],
            "p": stats2.t_two_sided_p(m / se, n - 1)}


if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"; m_cum = int(sys.argv[2]) if len(sys.argv) > 2 else 109
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))["A" if half == "A" else "B_seif"]
    coins = [c for c in (Coin(r["symbol"] if isinstance(r, dict) else r) for r in u) if c.first is not None]
    w = portfolio(coins); r = [x[1] for x in w]
    prim = tstat(r)
    nulls = [sum(x[1] for x in ww) / len(ww) for ww in (portfolio(coins, random.Random(f"lotP-null-{half}-{k}")) for k in range(200))]
    yrs = {}
    for x in w: yrs.setdefault(datetime.fromtimestamp(x[0] / 1000, timezone.utc).year, []).append(x[1])
    yq = {y: (len(v), sum(v) / len(v)) for y, v in sorted(yrs.items())}
    elig = [v for v in yq.values() if v[0] >= 30]
    rs = sorted(r); cut = rs[:len(rs) - max(1, len(rs) // 20)]
    holm_cum = stats2.holm({"P": prim["p"]}, m=m_cum)["P"]
    out = {"half": half, "weeks": len(r), "primary": prim,
           "long_leg": tstat([x[3] for x in w]), "short_leg": tstat([x[4] for x in w]),
           "null": {"mean": sum(nulls) / len(nulls), "p95": sorted(nulls)[189], "real_percentile": sum(n < prim["mean"] for n in nulls) / len(nulls)},
           "years": yq, "years_pos_share_n30": sum(v[1] > 0 for v in elig) / len(elig),
           "mean_without_top5pct": sum(cut) / len(cut), "holm_cum": holm_cum}
    v = {"p_lt_005_mean_pos": prim["p"] < 0.05 and prim["mean"] > 0, "beats_null_95": out["null"]["real_percentile"] >= 0.95,
         "years_2of3": out["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": out["mean_without_top5pct"] > 0}
    v["CASTIGATOR"] = all(v.values()); v["NECONCLUDENT"] = prim["mean"] > 0 and prim["p"] >= 0.05
    out["verdict"] = v
    json.dump(out, open(f"results_lotP_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
