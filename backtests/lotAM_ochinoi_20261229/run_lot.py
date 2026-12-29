"""Lot AM — rulare (DUPA pre-inregistrare). Uz: python run_lot.py A   (seiful B doar pentru un CASTIGATOR, o data)."""
import json, sys
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I nu pune folderul scriptului in sys.path
from lotam import *  # noqa

M_LOT, M_CUM = 5, 145
RUN = [nm for nm in NAMES if nm not in SKIP]
PRE = 1704067200000  # 2024-01-01 UTC: timp nevazut de cautarea din 22 dec. (selectia a folosit date din 2023-10+)


def pf(xs):
    g = sum(x for x in xs if x > 0); b = -sum(x for x in xs if x < 0)
    return g / b if b > 0 else None


def analyze_one(nm, res):
    tr = [x for r in res for x in r.get(nm, {}).get("trades", [])]
    if len(tr) < 30: return {"n": len(tr), "verdict": "FARA DATE"}
    net = [x["net"] for x in tr]; wk = [week_key(x) for x in tr]
    prim = cl(net, wk)
    out = {"n": len(tr), "coins": len({x["symbol"] for x in tr}), "primary": prim,
           "gross": cl([x["gross"] for x in tr], wk), "mean_cost": mean([x["cost"] for x in tr]),
           "funding": mean([x["fund"] for x in tr]), "win_rate": sum(1 for v in net if v > 0) / len(net), "pf": pf(net),
           "mean_bars": mean([x["bars"] for x in tr])}
    rng = random.Random(f"AM-nullA-{nm}")
    nA = sorted(mean([x["net"] if rng.random() < 0.5 else x["opp_net"] for x in tr]) for _ in range(NNULL))
    out["nullA"] = {"mean": mean(nA), "p95": nA[int(0.95 * NNULL)], "real_percentile": sum(1 for v in nA if v < prim["mean"]) / NNULL}
    sB = np.zeros(NNULL); cB = np.zeros(NNULL)
    for r in res:
        v = r.get(nm)
        if v: sB += np.array(v["nullB_sum"]); cB += np.array(v["nullB_cnt"])
    nB = sorted((sB / np.maximum(cB, 1)).tolist())
    out["nullB"] = {"mean": mean(nB), "p95": nB[int(0.95 * NNULL)], "real_percentile": sum(1 for v in nB if v < prim["mean"]) / NNULL,
                    "mean_count": float(cB.mean())}
    yrs = {}
    for x in tr: yrs.setdefault(year_key(x), []).append(x["net"])
    out["years"] = {y: [len(v), mean(v)] for y, v in sorted(yrs.items())}
    yok = [v for v in out["years"].values() if v[0] >= 30]
    out["years_pos_share_n30"] = sum(1 for v in yok if v[1] > 0) / len(yok) if yok else 0
    srt = sorted(net); out["mean_without_top5pct"] = mean(srt[: int(len(srt) * 0.95)])
    pre = [x for x in tr if x["t"] < PRE]
    out["pre2024"] = cl([x["net"] for x in pre], [week_key(x) for x in pre]) if len(pre) >= 30 else {"n": len(pre), "mean": None}
    post = [x for x in tr if x["t"] >= PRE]
    out["2024plus"] = cl([x["net"] for x in post], [week_key(x) for x in post]) if len(post) >= 30 else {"n": len(post), "mean": None}
    sides = {}
    for x in tr: sides.setdefault("long" if x["dir"] == 1 else "short", []).append(x)
    out["sides"] = {k: dict(cl([x["net"] for x in v], [week_key(x) for x in v]), win_rate=sum(1 for x in v if x["net"] > 0) / len(v))
                    for k, v in sides.items() if len(v) >= 30}
    liq = [x for x in tr if x["liq"] >= 50e6]
    out["liquid50m"] = cl([x["net"] for x in liq], [week_key(x) for x in liq]) if len(liq) >= 30 else {"n": len(liq)}
    return out


if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    res = pool_map(coin_full, half)
    out = {nm: analyze_one(nm, res) for nm in RUN}
    ok = [nm for nm in RUN if "primary" in out[nm]]
    ps = {nm: out[nm]["primary"]["p"] for nm in ok}
    hl = stats2.holm(ps, 0.05, M_LOT); hc = stats2.holm(ps, 0.05, M_CUM)
    for nm in ok:
        v = out[nm]
        c = {"holm_lot": bool(hl[nm]) and v["primary"]["mean"] > 0,
             "beats_nullA_95": v["nullA"]["real_percentile"] >= 0.95,
             "beats_nullB_95": v["nullB"]["real_percentile"] >= 0.95,
             "years_2of3": v["years_pos_share_n30"] >= 2 / 3,
             "no_top5_pos": v["mean_without_top5pct"] > 0,
             "pre2024_pos": (v["pre2024"].get("mean") or -1) > 0}
        c["CASTIGATOR"] = all(c.values())
        c["holm_cum"] = bool(hc[nm])
        v["criteria"] = c
        v["verdict"] = "CASTIGATOR" if c["CASTIGATOR"] else ("NECONCLUDENT" if v["primary"]["mean"] > 0 and v["primary"]["p"] >= 0.05 else "RESPINS")
    json.dump(out, open(f"results_lotAM_{half}.json", "w"), indent=1, default=str)
    for nm in RUN:
        v = out[nm]
        if "primary" not in v: print(nm, v); continue
        p = v["primary"]
        print(f"{nm}: n={v['n']} net={p['mean']*100:+.3f}% CI[{p['ci'][0]*100:+.3f};{p['ci'][1]*100:+.3f}] p={p['p']:.4f} "
              f"brut={v['gross']['mean']*100:+.3f}% WR={v['win_rate']*100:.1f}% nullA={v['nullA']['real_percentile']:.2f} "
              f"nullB={v['nullB']['real_percentile']:.2f} ani={v['years_pos_share_n30']:.2f} fara_top5={v['mean_without_top5pct']*100:+.3f}% "
              f"pre2024={(v['pre2024'].get('mean') or 0)*100:+.3f}% -> {v['verdict']}")
