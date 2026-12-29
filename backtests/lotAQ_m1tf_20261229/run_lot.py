"""Lot AQ — rulare (DUPA pre-inregistrare). Uz: python run_lot.py  (A apoi B, pentru 4h/12h/1D)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotaq import *  # noqa
from multiprocessing import Pool
from datetime import datetime, timezone
sys.path.insert(0, REPO)
from backtests.search import stats2  # noqa

M_LOT, M_CUM = 3, 151
PRE = 1704067200000
mean = lambda xs: sum(xs) / len(xs) if xs else None
mon = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m")
yr = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).year


def cl_mean(vals, keys):
    g = {}
    for v, k in zip(vals, keys): g.setdefault(k, []).append(v)
    m = mean(vals); n = len(vals); G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


def summarize(res):
    real = [t for r in res if r for t in r["real"]]; nets = [t["net"] for t in real]
    S = [0.0] * lotao.NNULL; C = [0] * lotao.NNULL
    for r in res:
        if not r: continue
        for k in range(lotao.NNULL): S[k] += r["sum"][k]; C[k] += r["cnt"][k]
    nb = sorted(S[k] / C[k] for k in range(lotao.NNULL) if C[k]); m = mean(nets)
    o = {"n": len(nets), "primary": cl_mean(nets, [mon(t) for t in real]),
         "nullB": {"mean": mean(nb), "p95": nb[int(0.95 * len(nb))], "real_percentile": sum(1 for x in nb if x < m) / len(nb)}}
    pr = [t for t in real if t["null_mean"] is not None]
    o["paired_B"] = cl_mean([t["net"] - t["null_mean"] for t in pr], [mon(t) for t in pr])
    ys = {}
    for t in real: ys.setdefault(yr(t), []).append(t["net"])
    o["years"] = {y: [len(v), mean(v)] for y, v in sorted(ys.items())}
    ok = [v for v in o["years"].values() if v[0] >= 30]; o["years_pos_share_n30"] = sum(1 for v in ok if v[1] > 0) / len(ok)
    srt = sorted(nets); o["mean_without_top5pct"] = mean(srt[: int(len(srt) * 0.95)])
    pre = [t["net"] for t in real if t["known_ts"] < PRE]; o["pre2024_mean"] = mean(pre); o["n_pre2024"] = len(pre)
    for sd, d in (("long", 1), ("short", -1)):
        sub = [t for t in real if t["dir"] == d]
        o[sd] = cl_mean([t["net"] for t in sub], [mon(t) for t in sub]) if len(sub) > 30 else None
    return o


if __name__ == "__main__":
    out = {}
    for half in ("A", "B"):
        syms = lotao.universe(half)
        for tf in ("4h", "12h", "1d"):
            with Pool(4) as p: res = p.map(coin_tf, [(s, tf, "run") for s in syms], chunksize=4)
            out[f"{half}_{tf}"] = summarize(res)
        ps = {tf: out[f"{half}_{tf}"]["primary"]["p"] for tf in ("4h", "12h", "1d")}
        hl = stats2.holm(ps, 0.05, M_LOT); hc = stats2.holm(ps, 0.05, M_CUM)
        for tf in ("4h", "12h", "1d"):
            v = out[f"{half}_{tf}"]; p_ = v["primary"]
            c = {"holm_lot": bool(hl[tf]) and p_["mean"] > 0, "beats_nullB_95": v["nullB"]["real_percentile"] >= 0.95,
                 "years_2of3": v["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": v["mean_without_top5pct"] > 0,
                 "pre2024_pos": (v["pre2024_mean"] or -1) > 0}
            c["TRECE"] = all(c.values()); c["holm_cum"] = bool(hc[tf]); v["criteria"] = c
            print(f"{half} {tf}: n={v['n']} net={p_['mean']:+.3f}R CI[{p_['ci'][0]:+.3f};{p_['ci'][1]:+.3f}] p={p_['p']:.2g} | null B {v['nullB']['mean']:+.3f}R "
                  f"bate {v['nullB']['real_percentile']*100:.0f}% | pereche {v['paired_B']['mean']:+.3f}R p={v['paired_B']['p']:.2g} | ani {v['years_pos_share_n30']:.2f} "
                  f"| fara top5 {v['mean_without_top5pct']:+.3f}R | pre2024 {v['pre2024_mean']:+.3f}R -> {'TRECE' if c['TRECE'] else 'PICA'}", flush=True)
    for tf in ("4h", "12h", "1d"):
        out[f"verdict_{tf}"] = {"A": out[f"A_{tf}"]["criteria"]["TRECE"], "B": out[f"B_{tf}"]["criteria"]["TRECE"]}
        out[f"verdict_{tf}"]["ROBUST"] = out[f"verdict_{tf}"]["A"] and out[f"verdict_{tf}"]["B"]
    print({tf: out[f"verdict_{tf}"] for tf in ("4h", "12h", "1d")})
    json.dump(out, open("results_lotAQ.json", "w"), indent=1, default=float)
