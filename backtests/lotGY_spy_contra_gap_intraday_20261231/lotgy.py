"""Lot GY (2026-12-31, idee proprie): SPY contra propriului gap, open -> close. Reguli: preinregistrare-lotGY.md.
gap(D) ajustat la dividende (ca GX). gap > 0 -> SHORT open->close; gap < 0 -> LONG. Cost 3 bp/zi.
H1 toate zilele; H2 |gap| >= p80 (252 de zile). Poarta: MDE <= 0,05%/tranzactie, m = 2, deff 1."""
import json, os, random, sys, math, urllib.request
import statistics as st
from datetime import datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
NY = ZoneInfo("America/New_York"); CD = os.path.join(K.data.CACHE, "lotGY"); os.makedirs(CD, exist_ok=True)
P = os.path.join(CD, "SPY_1993.json"); COST = 2 * 0.00015; GATE = 0.0005; M_LOT = 2; M_CUM = 500; NPERM = 1000
END = "2026-11-27"


def fetch():
    if not os.path.exists(P):
        u = "https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1=725846400&period2=1798761600&interval=1d&events=div"
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
            open(P, "wb").write(r.read())
    print("ok", os.path.getsize(P))


def days():
    j = json.load(open(P, encoding="utf-8"))["chart"]["result"][0]
    q = j["indicators"]["quote"][0]; adj = j["indicators"]["adjclose"][0]["adjclose"]; eq = []
    for t, o, c, a in zip(j["timestamp"], q["open"], q["close"], adj):
        if None in (o, c, a) or o <= 0 or c <= 0: continue
        eq.append((str(datetime.fromtimestamp(t, NY).date()), o, c, a / c))
    out = []; ag = []
    for i in range(1, len(eq)):
        d, o, c, f = eq[i]; _, _, cp, fp = eq[i - 1]; g = o * f / (cp * fp) - 1; ag.append(abs(g))
        prior = ag[max(0, len(ag) - 1 - 252):len(ag) - 1]
        if d > END or g == 0: continue
        out.append({"d": d, "y": int(d[:4]), "gap": g, "dir": -1 if g > 0 else 1, "r": c / o - 1,
                    "pct": sum(1 for x in prior if x < abs(g)) / len(prior) if len(prior) >= 200 else None})
    return out


def subsets(D):
    return {"H1": D, "H2": [e for e in D if e["pct"] is not None and e["pct"] >= 0.8]}


def zs(a): return st.NormalDist().inv_cdf(1 - a / 2) + st.NormalDist().inv_cdf(0.8)


def stage_mde():
    D = days(); out = {"gate": GATE, "first": D[0]["d"], "last": D[-1]["d"]}
    for tag, s in subsets(D).items():
        rms = math.sqrt(sum(e["r"] ** 2 for e in s) / len(s)); m = zs(0.05 / M_LOT) * rms / math.sqrt(len(s))
        out[tag] = {"n": len(s), "rms": rms, "mde": m, "share_long": sum(1 for e in s if e["dir"] == 1) / len(s), "passes_gate": m <= GATE}
        print(tag, out[tag], flush=True)
    json.dump(out, open(os.path.join(HERE, "mde_GY.json"), "w"), indent=1)


def stage_run():
    mde = json.load(open(os.path.join(HERE, "mde_GY.json"))); sub = subsets(days()); run = [t for t in ("H1", "H2") if mde[t]["passes_gate"]]
    out = {"run": run}; ps = {}
    for tag in run:
        s = sub[tag]; net = [e["dir"] * e["r"] - COST for e in s]; prim = K.cl(net, list(range(len(s))))
        rng = random.Random(f"GY-{tag}"); dirs = [e["dir"] for e in s]; perm = []
        for _ in range(NPERM):
            rng.shuffle(dirs); perm.append(sum(dd * e["r"] - COST for dd, e in zip(dirs, s)) / len(s))
        yrs = {}
        for e, v in zip(s, net): yrs.setdefault(e["y"], []).append(v)
        yok = [K.mean(v) for v in yrs.values() if len(v) >= 30]; srt = sorted(net)
        pre = [v for e, v in zip(s, net) if e["y"] < 2014]; post = [v for e, v in zip(s, net) if e["y"] >= 2014]
        o = {"primary": prim, "gross": K.mean([e["dir"] * e["r"] for e in s]), "perm_pct": sum(1 for v in perm if v < prim["mean"]) / NPERM,
             "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())}, "years_pos_share_n30": sum(1 for v in yok if v > 0) / len(yok),
             "without_top1": K.mean(srt[: int(len(srt) * 0.99)]), "pre2014": K.mean(pre), "post2014": K.mean(post),
             "since2020": K.mean([v for e, v in zip(s, net) if e["y"] >= 2020]),
             "long_side": K.mean([v for e, v in zip(s, net) if e["dir"] == 1]), "short_side": K.mean([v for e, v in zip(s, net) if e["dir"] == -1])}
        out[tag] = o; ps[tag] = prim["p"]
    hl = K.stats2.holm(ps, 0.05, len(run)); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in run:
        o = out[tag]; p = o["primary"]
        c = {"holm_lot": bool(hl[tag]) and p["mean"] > 0, "perm95": o["perm_pct"] >= 0.95, "ani_2din3": o["years_pos_share_n30"] >= 2 / 3,
             "fara_top1": o["without_top1"] > 0, "pre_si_post_2014": o["pre2014"] > 0 and o["post2014"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); o["verdict"] = c
        print(tag, "n", p["n"], "net %.5f [%.5f;%.5f] p=%.3g brut %.5f perm %.3f" % (p["mean"], *p["ci"], p["p"], o["gross"], o["perm_pct"]),
              "| ani+ %.2f fara top1 %.5f pre2014 %.5f post2014 %.5f din2020 %.5f | long %.5f short %.5f" % (
                  o["years_pos_share_n30"], o["without_top1"], o["pre2014"], o["post2014"], o["since2020"], o["long_side"], o["short_side"]))
        print("   ani", {y: (v[0], round(v[1] * 100, 3)) for y, v in o["years"].items()})
        print("  ", tag, "VERDICT", c, flush=True)
    json.dump(out, open(os.path.join(HERE, "results_lotGY.json"), "w"), indent=1)


if __name__ == "__main__":
    {"fetch": fetch, "mde": stage_mde, "run": stage_run}[sys.argv[1]]()
