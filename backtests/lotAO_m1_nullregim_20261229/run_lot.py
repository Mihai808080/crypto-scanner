"""Lot AO — rulare (DUPA pre-inregistrare). Uz: python run_lot.py   (ruleaza A si seiful B)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotao import *  # noqa
from multiprocessing import Pool
import math
sys.path.insert(0, REPO)
from backtests.search import stats2  # noqa

mean = lambda xs: sum(xs) / len(xs) if xs else None
mon = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m")


def cl_mean(vals, keys):
    g = {}
    for v, k in zip(vals, keys): g.setdefault(k, []).append(v)
    m = mean(vals); n = len(vals); G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


def paired(real):
    pr = [t for t in real if t["null_mean"] is not None]
    return cl_mean([t["net"] - t["null_mean"] for t in pr], [mon(t) for t in pr])


def summarize(res):
    real = [t for r in res if r for t in r["real"]]
    nets = [t["net"] for t in real]
    S = [0.0] * NNULL; C = [0] * NNULL; SL = [0.0] * NNULL; CL = [0] * NNULL
    for r in res:
        if not r: continue
        for k in range(NNULL):
            S[k] += r["sum"][k]; C[k] += r["cnt"][k]; SL[k] += r["sumL"][k]; CL[k] += r["cntL"][k]
    nb = sorted(S[k] / C[k] for k in range(NNULL) if C[k])
    nbL = sorted(SL[k] / CL[k] for k in range(NNULL) if CL[k])
    nbS = sorted((S[k] - SL[k]) / (C[k] - CL[k]) for k in range(NNULL) if C[k] - CL[k])
    m = mean(nets)
    longs = [t["net"] for t in real if t["dir"] == 1]; shorts = [t["net"] for t in real if t["dir"] == -1]
    pct = lambda v, arr: sum(1 for x in arr if x < v) / len(arr)
    return {"n": len(nets), "real_mean_R": m, "real_long": mean(longs), "n_long": len(longs), "real_short": mean(shorts), "n_short": len(shorts),
            "nullB": {"mean": mean(nb), "p95": nb[int(0.95 * len(nb))], "max": nb[-1], "real_percentile": pct(m, nb), "mean_count": mean(C)},
            "nullB_long": {"mean": mean(nbL), "p95": nbL[int(0.95 * len(nbL))], "real_percentile": pct(mean(longs), nbL)},
            "nullB_short": {"mean": mean(nbS), "p95": nbS[int(0.95 * len(nbS))], "real_percentile": pct(mean(shorts), nbS)},
            "edge_over_nullB_R": m - mean(nb), "paired_diff_month_cluster": paired(real), "_real": real}


if __name__ == "__main__":
    out = {}
    for half in ("A", "B"):
        with Pool(4) as p: res = p.map(coin, universe(half), chunksize=4)
        out[half] = summarize(res)
        v = out[half]; pd_ = v["paired_diff_month_cluster"]
        print(f"   pereche real-nullB: {pd_['mean']:+.3f}R CI[{pd_['ci'][0]:+.3f};{pd_['ci'][1]:+.3f}] p={pd_['p']:.4f} G={pd_['G']}", flush=True)
        print(f"{half}: n={v['n']} M1 net={v['real_mean_R']:+.3f}R | null B mean={v['nullB']['mean']:+.3f}R p95={v['nullB']['p95']:+.3f}R "
              f"-> M1 bate {v['nullB']['real_percentile']*100:.0f}% | long {v['real_long']:+.3f} vs {v['nullB_long']['mean']:+.3f} "
              f"({v['nullB_long']['real_percentile']*100:.0f}%) | short {v['real_short']:+.3f} vs {v['nullB_short']['mean']:+.3f} "
              f"({v['nullB_short']['real_percentile']*100:.0f}%)", flush=True)
    both = out["A"].pop("_real") + out["B"].pop("_real")
    out["paired_diff_A_plus_B"] = paired(both)
    pd_ = out["paired_diff_A_plus_B"]
    print(f"A+B pereche real-nullB: {pd_['mean']:+.3f}R CI[{pd_['ci'][0]:+.3f};{pd_['ci'][1]:+.3f}] p={pd_['p']:.4f}")
    out["verdict"] = {"A_beats_nullB_95": out["A"]["nullB"]["real_percentile"] >= 0.95,
                      "B_beats_nullB_95": out["B"]["nullB"]["real_percentile"] >= 0.95}
    out["verdict"]["M1_TRECE_NULL_REGIM"] = all(out["verdict"].values())
    print(out["verdict"])
    json.dump(out, open("results_lotAO.json", "w"), indent=1)
