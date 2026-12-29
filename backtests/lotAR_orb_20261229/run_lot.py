"""Lot AR — rulare (DUPA pre-inregistrare). Uz: python run_lot.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotar import *  # noqa

M_LOT, M_CUM = 2, 148
PRE = 1704067200000
PRIM = ["AR1", "AR3"]  # AR2 descriptiv (fara putere, decis inainte de rulare)


def analyze_one(nm, ev):
    net = [x["net"] for x in ev]; dk = [day_key(x) for x in ev]
    o = {"n": len(ev), "coins": len({x["symbol"] for x in ev}), "primary": cl(net, dk), "gross": cl([x["gross"] for x in ev], dk),
         "net_pct": mean([x["net_pct"] for x in ev]), "mean_cost_R": mean([x["cost_r"] for x in ev]), "funding_R": mean([x["fund_r"] for x in ev]),
         "median_risk_pct": sorted(x["risk_pct"] for x in ev)[len(ev) // 2]}
    w = [x["gross"] for x in ev if x["gross"] > 0]; l = [x["gross"] for x in ev if x["gross"] <= 0]
    o["win_rate_gross"] = len(w) / len(ev); o["avg_win_over_avg_loss_gross"] = (mean(w) / -mean(l)) if w and l and mean(l) < 0 else None
    o["win_rate_net"] = sum(1 for v in net if v > 0) / len(net)
    o["exits"] = {k: [sum(1 for x in ev if x["exit"] == k), mean([x["net"] for x in ev if x["exit"] == k])] for k in ("stop", "tinta", "inchidere")}
    rng = random.Random(f"AR-null-{nm}"); nA = []
    for _ in range(NNULL):
        vals = [x["net"] if (rng.random() < 0.5 or x["opp_net"] is None) else x["opp_net"] for x in ev]
        nA.append(mean(vals))
    nA.sort()
    o["null"] = {"mean": mean(nA), "p95": nA[int(0.95 * NNULL)], "real_percentile": sum(1 for v in nA if v < o["primary"]["mean"]) / NNULL}
    ys = {}
    for x in ev: ys.setdefault(year_key(x), []).append(x["net"])
    o["years"] = {y: [len(v), mean(v)] for y, v in sorted(ys.items())}
    ok = [v for v in o["years"].values() if v[0] >= 30]; o["years_pos_share_n30"] = sum(1 for v in ok if v[1] > 0) / len(ok) if ok else 0
    srt = sorted(net); o["mean_without_top1pct"] = mean(srt[: int(len(srt) * 0.99)]); o["mean_without_top5pct"] = mean(srt[: int(len(srt) * 0.95)])
    pre = [x for x in ev if x["t"] < PRE]; o["pre2024"] = cl([x["net"] for x in pre], [day_key(x) for x in pre]) if len(pre) >= 30 else {"n": len(pre), "mean": None}
    for sd, d in (("long", 1), ("short", -1)):
        sub = [x for x in ev if x["dir"] == d]
        o[sd] = cl([x["net"] for x in sub], [day_key(x) for x in sub]) if len(sub) >= 30 else None
    if nm.startswith("AR2"):
        for s in ("BTCUSDT", "ETHUSDT"):
            sub = [x for x in ev if x["symbol"] == s]
            o[s] = cl([x["net"] for x in sub], [day_key(x) for x in sub]) if len(sub) >= 30 else None
    return o


if __name__ == "__main__":
    ev = pool_all(); out = {nm: analyze_one(nm, e) for nm, e in ev.items() if len(e) >= 30}
    ps = {nm: out[nm]["primary"]["p"] for nm in PRIM}
    hl = stats2.holm(ps, 0.05, M_LOT); hc = stats2.holm(ps, 0.05, M_CUM)
    for nm in out:
        v = out[nm]; p_ = v["primary"]
        c = {"holm_lot": bool(hl.get(nm, False)) and p_["mean"] > 0, "beats_null_95": v["null"]["real_percentile"] >= 0.95,
             "years_2of3": v["years_pos_share_n30"] >= 2 / 3, "no_top1_pos": v["mean_without_top1pct"] > 0,
             "pre2024_pos": (v["pre2024"].get("mean") or -1) > 0}
        c["CASTIGATOR"] = nm in PRIM and all(c.values()); c["holm_cum"] = bool(hc.get(nm, False)); v["criteria"] = c
        v["verdict"] = ("CASTIGATOR" if c["CASTIGATOR"] else "NECONCLUDENT" if p_["mean"] > 0 and p_["p"] >= 0.05 else "RESPINS") if nm in PRIM else "descriptiv"
        print(f"{nm}: n={v['n']} net={p_['mean']:+.3f}R CI[{p_['ci'][0]:+.3f};{p_['ci'][1]:+.3f}] p={p_['p']:.2g} brut={v['gross']['mean']:+.3f}R "
              f"cost={v['mean_cost_R']:.2f}R net%={v['net_pct']*100:+.3f}% WR brut={v['win_rate_gross']*100:.1f}% castig/pierdere={v['avg_win_over_avg_loss_gross'] or 0:.2f} "
              f"null={v['null']['real_percentile']:.2f} ani={v['years_pos_share_n30']:.2f} fara_top1={v['mean_without_top1pct']:+.3f}R "
              f"pre2024={(v['pre2024'].get('mean') or 0):+.3f}R tinte={v['exits']['tinta'][0]} -> {v['verdict']}", flush=True)
    json.dump(out, open("results_lotAR.json", "w"), indent=1, default=float)
