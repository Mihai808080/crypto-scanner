"""Lot EA (2026-12-31): cresterea comisioanelor protocolului (DeFiLlama dailyFees), transversal. Reguli: preinregistrare-lotEA.md.
Surse pe token: parintele DeFiLlama potrivit mecanic (fetch_parents.py) sau, fara parinte, protocoalele-copil din lotul BG.
La fiecare formare F a cache-ului CS: g = log((suma F-31..F-2 + 1) / (suma F-61..F-32 + 1)), cu >= 25 de zile in fiecare fereastra.
Quintile (>= 20 de monede la formare). H1: quintila de sus (comisioane in crestere) -> LONG, iesire 72h. Null B; null C = quintila din mijloc."""
import json, math, os, random, re, sys
import statistics as st
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
import numpy as np

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; PRIM = "72"
NNULL = 100; MIN_N = 20; M_CUM = 320; M_LOT = 1
HYPS = {"H1": ("g", 4, "L")}
START = int(datetime(2020, 6, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
CS_CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCS")


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


C = os.path.join(REPO, "backtests", "perp_univ", ".cache")


def sources():
    par = json.load(open(os.path.join(C, "lotEA", "parents.json")))["ok"]; ch = json.load(open(os.path.join(C, "lotBG", "protocols.json")))["ok"]
    src = {}; parented = set()
    for p in par:
        d = json.load(open(os.path.join(C, "lotEA", f"fees_parent_{p['slug']}.json")))
        if d: src.setdefault(p["binance"], []).append(d); parented.add("parent#" + p["slug"])
    for p in ch:
        if p.get("parent") in parented: continue
        d = json.load(open(os.path.join(C, "lotEA", f"fees_{p['slug']}.json")))
        if d: src.setdefault(p["binance"], []).append(d)
    out = {}
    for t, lst in src.items():
        f = {}
        for d in lst:
            for ms, v in d:
                if v is not None and v >= 0: f[ms // DAY * DAY] = f.get(ms // DAY * DAY, 0.0) + v
        out[t] = f
    return out


def load():
    d = json.load(open(os.path.join(CS_CACHE, "jobs.json"))); fees = sources(); out = {}
    for s, (rd, fm, dv) in d.items():
        if s not in fees: continue
        f = fees[s]; fm = {int(k): v for k, v in fm.items()}; ft = {}
        for F in fm:
            a = [f[D] for D in range(F - 31 * DAY, F - DAY, DAY) if D in f]; b = [f[D] for D in range(F - 61 * DAY, F - 31 * DAY, DAY) if D in f]
            if len(a) >= 25 and len(b) >= 25: ft[F] = {"g": math.log((sum(a) + 1) / (sum(b) + 1))}
        out[s] = (ft, fm)
    return out


def events():
    res = load(); forms = sorted({F for _, fm in res.values() for F in fm}); ev = []
    for F in forms:
        cs = {fk: [(ft[F][fk], s) for s, (ft, fm) in res.items() if F in fm and fk in ft.get(F, {})] for fk in ("g",)}
        for fk, lst in cs.items():
            n = len(lst)
            if n < MIN_N: continue
            lst.sort(); dec = {s: min(4, k * 5 // n) for k, (_, s) in enumerate(lst)}
            mid = [s for s, q in dec.items() if q == 2]
            for hyp, (hk, hq, side) in HYPS.items():
                if hk != fk: continue
                for val, s in lst:
                    if dec[s] != hq: continue
                    fm = res[s][1]; w = fm[F]; rng = random.Random(f"EA-{hyp}-{s}-{F}"); yr = YEAR(F)
                    pool = [t for t, x in fm.items() if YEAR(t) == yr and abs(t - F) > 14 * DAY and x["above"] == w["above"]]
                    ev.append({"symbol": s, "t": F, "hyp": hyp, "dir": 1 if side == "L" else -1, "val": val, "cost": w["cost"],
                               **{"r" + nm: w[side + "g"][nm] for nm in HZ}, **{"u" + nm: w["uf"][nm] for nm in HZ},
                               **{"f" + nm: 0.0 for nm in HZ},
                               "nullB": {nm: [fm[pool[rng.randrange(len(pool))]][side][nm] for _ in range(NNULL)] if pool else [] for nm in HZ},
                               "nullC": {nm: [res[x][1][F][side][nm] for x in mid] for nm in HZ}})
    return ev, {"coins": len(res), "formations": len({e["t"] for e in ev}), "events": len(ev),
                **{h: sum(1 for e in ev if e["hyp"] == h) for h in HYPS}}


def stage_mde():
    ev, info = events(); out = {"info": info}; z = st.NormalDist().inv_cdf
    for tag in HYPS:
        s = [e for e in ev if e["hyp"] == tag]
        out[tag] = K.mde(s, [PRIM, "24"], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM)
        g = {}
        for e in s: g.setdefault(e["t"], []).append(e["u" + PRIM])
        mu = [sum(v) / len(v) for v in g.values()]; G = len(mu); sdc = math.sqrt(sum(x * x for x in mu) / G)
        out[tag]["mde_72_clustere"] = (z(1 - 0.05 / (2 * M_LOT)) + z(0.8)) * sdc / math.sqrt(G); out[tag]["G_formari"] = G
        out[tag]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_EA.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run():
    ev, info = events(); out = {"info": info}; ps = {}
    for tag in HYPS:
        s = [e for e in ev if e["hyp"] == tag]; o = {}
        for nm in HZ:
            net = [e["r" + nm] - e["cost"] for e in s]; keys = [K.day_key(e) for e in s]; prim = K.cl(net, keys); mB = []
            for r in range(NNULL):
                v = [e["nullB"][nm][r] for e in s if len(e["nullB"][nm]) > r]
                if v: mB.append(sum(v) / len(v))
            pB = [(a - K.mean(e["nullB"][nm]), K.day_key(e)) for e, a in zip(s, net) if e["nullB"][nm]]
            pC = [(a - K.mean(e["nullC"][nm]), K.day_key(e)) for e, a in zip(s, net) if e["nullC"][nm]]
            yrs = {}
            for e, v in zip(s, net): yrs.setdefault(YEAR(e["t"]), []).append(v)
            yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
            o[nm] = {"primary": prim, "gross": K.mean([e["r" + nm] for e in s]), "cost": K.mean([e["cost"] for e in s]),
                     "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB) if mB else 0,
                     "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
                     "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]),
                     "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
                     "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
                     "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
                     "win": sum(1 for v in net if v > 0) / len(net)}
        out[tag] = o; ps[tag] = o[PRIM]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in HYPS:
        v = out[tag][PRIM]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotEA.json"), "w"), indent=1); print(json.dumps(info))
    for tag in HYPS:
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"]
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | nullB %.4f pct %.2f -nullB %.4f p=%.3g | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], v["nullB_mean"], v["nullB_pct"], b["mean"], b["p"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
