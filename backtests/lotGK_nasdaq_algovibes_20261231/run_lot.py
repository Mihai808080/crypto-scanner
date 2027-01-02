"""Lot GK — rulare cu semn (DUPA preinregistrare). Uz: python run_lot.py [sarite...]"""
import os, sys, json, math, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lotgk as K
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from backtests.search import stats2  # noqa
M_CUM = 500; PRE = "2019"


def cl(v, keys):
    g = {}
    for x, k in zip(v, keys): g.setdefault(k, []).append(x)
    mu = [sum(a) / len(a) for a in g.values()]; G = len(g); m = sum(v) / len(v)
    s = [sum(a) for a in g.values()]; n = len(v)
    var = sum((si - len(a) * m) ** 2 for si, a in zip(s, g.values())) / (n * n) * G / (G - 1)
    se = math.sqrt(var); t = m / se; p = 2 * (1 - st.NormalDist().cdf(abs(t)))
    return {"n": n, "G": G, "mean": m, "ci": [m - 1.96 * se, m + 1.96 * se], "p": p}


def an(e):
    net = [x["net"] for x in e]; dk = [x["day"] for x in e]; o = {"primary": cl(net, dk), "gross": sum(x["gross"] for x in e) / len(e),
         "cost_R": sum(x["cost_r"] for x in e) / len(e), "net_hi_cost": sum(x["net_hi"] for x in e) / len(e),
         "net_pct": sum(x["net_pct"] for x in e) / len(e), "win": sum(1 for v in net if v > 0) / len(net)}
    nm = []
    for r in range(K.NNULL):
        v = [x["null"][r] for x in e if len(x["null"]) > r]
        if v: nm.append(sum(v) / len(v))
    nm.sort(); o["null_mean"] = sum(nm) / len(nm); o["null_pct"] = sum(1 for v in nm if v < o["primary"]["mean"]) / len(nm)
    ys = {}
    for x in e: ys.setdefault(x["day"][:4], []).append(x["net"])
    o["years"] = {y: [len(v), sum(v) / len(v)] for y, v in sorted(ys.items())}
    ok = [v for v in o["years"].values() if v[0] >= 30]; o["years_pos"] = sum(1 for v in ok if v[1] > 0) / len(ok)
    srt = sorted(net); o["fara_top1"] = sum(srt[: int(len(srt) * 0.99)]) / int(len(srt) * 0.99)
    pre = [x["net"] for x in e if x["day"][:4] < PRE]; post = [x["net"] for x in e if x["day"][:4] >= PRE]
    o["pre2019"] = sum(pre) / len(pre); o["post2019"] = sum(post) / len(post)
    for sd, d in (("long", 1), ("short", -1)):
        sub = [x["net"] for x in e if x["dir"] == d]; o[sd] = [len(sub), sum(sub) / len(sub) if sub else None]
    return o


if __name__ == "__main__":
    skip = set(sys.argv[1:]); PRIM = [h for h in ("K1", "FA", "FB", "FC", "ORB") if h not in skip]
    S = K.sessions(); H = K.all_hyps(S); out = {nm: an(e) for nm, e in H.items()}
    ps = {h: out[h]["primary"]["p"] for h in PRIM}; hl = stats2.holm(ps, 0.05, len(PRIM)); hc = stats2.holm(ps, 0.05, M_CUM)
    for nm, o in out.items():
        p_ = o["primary"]
        c = {"holm_lot": bool(hl.get(nm)) and p_["mean"] > 0, "bate_null_95": o["null_pct"] >= 0.95, "ani_2din3": o["years_pos"] >= 2 / 3,
             "fara_top1_pozitiv": o["fara_top1"] > 0, "ambele_jumatati_pozitive": o["pre2019"] > 0 and o["post2019"] > 0}
        c["CASTIGATOR"] = nm in PRIM and all(c.values()); c["holm_cum"] = bool(hc.get(nm)); o["criterii"] = c
        v = ("CASTIGATOR" if c["CASTIGATOR"] else "NECONCLUDENT" if p_["mean"] > 0 and p_["p"] >= 0.05 else "RESPINS") if nm in PRIM else "descriptiv"
        print(f"{nm}: n={p_['n']} net={p_['mean']:+.3f}R CI[{p_['ci'][0]:+.3f};{p_['ci'][1]:+.3f}] p={p_['p']:.2g} brut={o['gross']:+.3f}R cost={o['cost_R']:.3f}R "
              f"net(cost x2)={o['net_hi_cost']:+.3f}R net%={o['net_pct']*100:+.4f}% castig={o['win']*100:.0f}% null={o['null_mean']:+.3f}R pct={o['null_pct']:.2f} "
              f"ani={o['years_pos']:.2f} fara_top1={o['fara_top1']:+.3f} pre2019={o['pre2019']:+.3f} post2019={o['post2019']:+.3f} long={o['long']} short={o['short']} -> {v}", flush=True)
        print("   ani", {y: (a, round(b, 3)) for y, (a, b) in o["years"].items()}, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_lotGK.json"), "w"), indent=1, default=float)
