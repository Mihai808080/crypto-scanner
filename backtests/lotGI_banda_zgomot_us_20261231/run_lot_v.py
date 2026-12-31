"""Lot GI varianta V — rulare (DUPA preinregistrare). Uz: python run_lot.py [ipoteze sarite...]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotgi_v import *  # noqa

M_CUM = 400
PRE = 1704067200000


def analyze_one(nm, ev):
    net = [x["net"] for x in ev]; dk = [day_key(x) for x in ev]
    o = {"n": len(ev), "coins": len({x["symbol"] for x in ev}), "primary": cl(net, dk), "gross": cl([x["gross"] for x in ev], dk),
         "net_pct": mean([x["net_pct"] for x in ev]), "mean_cost_R": mean([x["cost_r"] for x in ev]), "funding_R": mean([x["fund_r"] for x in ev]),
         "median_risk_pct": sorted(x["risk_pct"] for x in ev)[len(ev) // 2]}
    o["win_rate_net"] = sum(1 for v in net if v > 0) / len(net)
    o["exits"] = {k: [sum(1 for x in ev if x["exit"] == k), mean([x["net"] for x in ev if x["exit"] == k] or [0])] for k in ("stop", "tinta", "inchidere")}
    nm_ = []
    for r in range(NNULL):
        v = [x["null"][r] for x in ev if len(x["null"]) > r]
        if v: nm_.append(mean(v))
    nm_.sort()
    o["null"] = {"mean": mean(nm_), "p95": nm_[int(0.95 * len(nm_))], "real_percentile": sum(1 for v in nm_ if v < o["primary"]["mean"]) / len(nm_)}
    ys = {}
    for x in ev: ys.setdefault(year_key(x), []).append(x["net"])
    o["years"] = {y: [len(v), mean(v)] for y, v in sorted(ys.items())}
    ok = [v for v in o["years"].values() if v[0] >= 30]; o["years_pos_share_n30"] = sum(1 for v in ok if v[1] > 0) / len(ok) if ok else 0
    srt = sorted(net); o["mean_without_top1pct"] = mean(srt[: int(len(srt) * 0.99)])
    pre = [x for x in ev if x["t"] < PRE]
    o["pre2024"] = cl([x["net"] for x in pre], [day_key(x) for x in pre]) if len(pre) >= 30 else {"n": len(pre), "mean": None}
    return o


if __name__ == "__main__":
    skip = set(sys.argv[1:]); PRIM = [h for h in ("V1", "V2") if h not in skip]
    ev = pool_all_v(); out = {nm: analyze_one(nm, e) for nm, e in ev.items() if len(e) >= 30}
    ps = {nm: out[nm]["primary"]["p"] for nm in PRIM}
    hl = stats2.holm(ps, 0.05, len(PRIM)); hc = stats2.holm(ps, 0.05, M_CUM)
    for nm in out:
        v = out[nm]; p_ = v["primary"]
        c = {"holm_lot": bool(hl.get(nm, False)) and p_["mean"] > 0, "beats_null_95": v["null"]["real_percentile"] >= 0.95,
             "years_2of3": v["years_pos_share_n30"] >= 2 / 3, "no_top1_pos": v["mean_without_top1pct"] > 0,
             "pre2024_pos": (v["pre2024"].get("mean") or -1) > 0}
        c["CASTIGATOR"] = nm in PRIM and all(c.values()); c["holm_cum"] = bool(hc.get(nm, False)); v["criteria"] = c
        v["verdict"] = ("CASTIGATOR" if c["CASTIGATOR"] else "NECONCLUDENT" if p_["mean"] > 0 and p_["p"] >= 0.05 else "RESPINS") if nm in PRIM else "descriptiv"
        print(f"{nm}: n={v['n']} monede={v['coins']} net={p_['mean']:+.3f}R CI[{p_['ci'][0]:+.3f};{p_['ci'][1]:+.3f}] p={p_['p']:.2g} "
              f"brut={v['gross']['mean']:+.3f}R cost={v['mean_cost_R']:.2f}R net%={v['net_pct']*100:+.3f}% castig={v['win_rate_net']*100:.1f}% "
              f"null={v['null']['mean']:+.3f}R pct={v['null']['real_percentile']:.2f} ani={v['years_pos_share_n30']:.2f} "
              f"fara_top1={v['mean_without_top1pct']:+.3f}R pre2024={(v['pre2024'].get('mean') or 0):+.3f}R -> {v['verdict']}", flush=True)
        print("   ani", {y: (a, round(b, 3)) for y, (a, b) in v["years"].items()}, flush=True)
    json.dump(out, open("results_lotGIV.json", "w"), indent=1, default=float)
