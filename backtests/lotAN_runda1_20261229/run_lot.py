"""Lot AN — rulare (DUPA pre-inregistrare). Uz: python run_lot.py A. Doar S2 (short); L1 sarit fara putere."""
import json, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotan import *  # noqa

M_LOT, M_CUM = 1, 146
PRE = 1704067200000
RUN = ["S2"]


def pf(xs):
    g = sum(x for x in xs if x > 0); b = -sum(x for x in xs if x < 0)
    return g / b if b > 0 else None


def analyze_one(nm, res):
    tr = [x for r in res for x in r.get(nm, [])]
    net = [float(x["net"]) for x in tr]; wk = [week_key(x) for x in tr]
    prim = cl(net, wk)
    out = {"n": len(tr), "coins": len({x["symbol"] for x in tr}), "primary": prim, "gross": cl([float(x["gross"]) for x in tr], wk),
           "mean_cost": mean([x["cost"] for x in tr]), "funding": mean([float(x["fund"]) for x in tr]),
           "win_rate": sum(1 for v in net if v > 0) / len(net), "pf": pf(net), "mean_bars": mean([x["bars"] for x in tr]),
           "maker_entry_net": mean([float(x["net"]) + x["cost"] / 2 - 0.0002 for x in tr])}
    rng = random.Random(f"AN-nullA-{nm}"); nA = []
    for _ in range(NNULL):
        vals = []
        for x in tr:
            if rng.random() < 0.5: vals.append(float(x["net"]))
            elif x["opp_filled"]: vals.append(float(x["opp_net"]))
        nA.append(mean(vals))
    nA.sort()
    out["nullA"] = {"mean": mean(nA), "p95": nA[int(0.95 * NNULL)], "real_percentile": sum(1 for v in nA if v < prim["mean"]) / NNULL,
                    "opp_fill_share": mean([1.0 if x["opp_filled"] else 0.0 for x in tr])}
    sB = np.zeros(NNULL); cB = np.zeros(NNULL)
    for r in res:
        v = r.get(nm + "_nullB")
        if v: sB += np.array(v["nullB_sum"]); cB += np.array(v["nullB_cnt"])
    nB = sorted((sB / np.maximum(cB, 1)).tolist())
    out["nullB"] = {"mean": mean(nB), "p95": nB[int(0.95 * NNULL)], "real_percentile": sum(1 for v in nB if v < prim["mean"]) / NNULL}
    yrs = {}
    for x, v in zip(tr, net): yrs.setdefault(year_key(x), []).append(v)
    out["years"] = {y: [len(v), mean(v)] for y, v in sorted(yrs.items())}
    yok = [v for v in out["years"].values() if v[0] >= 30]
    out["years_pos_share_n30"] = sum(1 for v in yok if v[1] > 0) / len(yok) if yok else 0
    srt = sorted(net); out["mean_without_top5pct"] = mean(srt[: int(len(srt) * 0.95)])
    for lab, cond in (("pre2024", lambda x: x["t"] < PRE), ("2024plus", lambda x: x["t"] >= PRE), ("liquid50m", lambda x: x["liq"] >= 50e6)):
        sub = [x for x in tr if cond(x)]
        out[lab] = cl([float(x["net"]) for x in sub], [week_key(x) for x in sub]) if len(sub) >= 30 else {"n": len(sub), "mean": None}
    both = [x for r in res for x in r.get("S2_both_descr", [])]
    sides = {}
    for x in both: sides.setdefault("long" if x["dir"] == 1 else "short", []).append(x)
    out["descr_both_directions"] = {k: dict(cl([float(x["net"]) for x in v], [week_key(x) for x in v]),
                                            win_rate=sum(1 for x in v if x["net"] > 0) / len(v)) for k, v in sides.items() if len(v) >= 30}
    return out


if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    res = pool_map(coin_full, half)
    out = {nm: analyze_one(nm, res) for nm in RUN}
    ps = {nm: out[nm]["primary"]["p"] for nm in RUN}
    hl = stats2.holm(ps, 0.05, M_LOT); hc = stats2.holm(ps, 0.05, M_CUM)
    for nm in RUN:
        v = out[nm]
        c = {"holm_lot": bool(hl[nm]) and v["primary"]["mean"] > 0, "beats_nullA_95": bool(v["nullA"]["real_percentile"] >= 0.95),
             "beats_nullB_95": bool(v["nullB"]["real_percentile"] >= 0.95), "years_2of3": bool(v["years_pos_share_n30"] >= 2 / 3),
             "no_top5_pos": bool(v["mean_without_top5pct"] > 0), "pre2024_pos": bool((v["pre2024"].get("mean") or -1) > 0)}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[nm]); v["criteria"] = c
        v["verdict"] = "CASTIGATOR" if c["CASTIGATOR"] else ("NECONCLUDENT" if v["primary"]["mean"] > 0 and v["primary"]["p"] >= 0.05 else "RESPINS")
    json.dump(out, open(f"results_lotAN_{half}.json", "w"), indent=1, default=float)
    for nm in RUN:
        v = out[nm]; p = v["primary"]
        print(f"{nm}: n={v['n']} net={p['mean']*100:+.3f}% CI[{p['ci'][0]*100:+.3f};{p['ci'][1]*100:+.3f}] p={p['p']:.4f} "
              f"brut={v['gross']['mean']*100:+.3f}% WR={v['win_rate']*100:.1f}% PF={v['pf']:.2f} nullA={v['nullA']['real_percentile']:.2f} "
              f"nullB={v['nullB']['real_percentile']:.2f} ani={v['years_pos_share_n30']:.2f} fara_top5={v['mean_without_top5pct']*100:+.3f}% "
              f"pre2024={(v['pre2024'].get('mean') or 0)*100:+.3f}% maker={v['maker_entry_net']*100:+.3f}% -> {v['verdict']}")
