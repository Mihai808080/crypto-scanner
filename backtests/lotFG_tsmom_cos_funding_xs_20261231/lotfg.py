"""Lot FG (2026-12-31, idei din literatura): momentum time-series al cosului de piata (Liu-Tsyvinski) si factorul transversal de funding.
Reguli: preinregistrare-lotFG.md. Formarile cache-ului CS (la 3 zile, 00:00 UTC), universul nevazut (613 perpetue).
Cos = media egala a monedelor cu formare la F (randament net de cost si funding real din cache-ul CS).
m7 / m28 = media pe monede a sumei log(1 + randament zilnic) pe zilele F-7..F-1 / F-28..F-1 (>= 6/7, respectiv >= 24/28 zile).
H1: m7 > 0 -> cosul LONG, < 0 -> SHORT; H2: la fel cu m28. Null B: formari aleatoare ale cosului, acelasi an, la > 14 zile, aceeasi parte
a EMA200 a indicelui cosului, aceeasi directie; null C: aceeasi directie la toate formarile din acelasi an.
fu = media ratelor de funding Binance decontate in [F-7 zile, F); quintile (>= 20 de monede). H3: fu jos -> LONG; H4: fu sus -> SHORT.
Null B / C ca in loturile transversale (null C = quintila din mijloc). Iesire 72h (primar), 24h si 168h (rebalansare saptamanala) descriptive."""
import json, math, os, random, re, sys
import statistics as st
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
import numpy as np

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; PRIM = "72"
NNULL = 100; MIN_N = 20; M_CUM = 400
HYPS = {"H1": ("m7", None, "T"), "H2": ("m28", None, "T"), "H3": ("fu", 0, "L"), "H4": ("fu", 4, "S")}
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


MULT = re.compile(r"^(1000000|1000|1M)(?=[A-Z]{2})")


def mult(sym):
    m = MULT.match(sym)
    return {"1000000": 1e6, "1000": 1e3, "1M": 1e6}[m.group(1)] if m else 1.0


def load():
    d = json.load(open(os.path.join(CS_CACHE, "jobs.json"))); out = {}
    for s, (rd, fm, dv) in d.items():
        rd = {int(t): v for t, v in rd.items()}; fm = {int(k): v for k, v in fm.items()}
        fr = sorted((int(t), float(r)) for t, r in K.data.funding(s)); ts = [t for t, _ in fr]; ft = {}
        import bisect
        for F in fm:
            x = {}; F0 = F // DAY * DAY
            for nm, n, mn in (("m7", 7, 6), ("m28", 28, 24)):
                v = [math.log(1 + rd[F0 - k * DAY]) for k in range(1, n + 1) if F0 - k * DAY in rd and rd[F0 - k * DAY] > -1]
                if len(v) >= mn: x[nm] = sum(v)
            i0, i1 = bisect.bisect_left(ts, F - 7 * DAY), bisect.bisect_left(ts, F)
            if i1 - i0 >= 7: x["fu"] = sum(r for _, r in fr[i0:i1]) / (i1 - i0)
            if x: ft[F] = x
        out[s] = (ft, fm, rd)
    return out


def basket(res):
    forms = sorted({F for _, fm, _ in res.values() for F in fm}); B = {}
    days = sorted({t for _, _, rd in res.values() for t in rd}); idx = []; lvl = 1.0
    dm = {}
    for s, (ft, fm, rd) in res.items():
        for t, v in rd.items():
            if v > -1: dm.setdefault(t, []).append(v)
    lv = {}
    for t in days:
        if t in dm: lvl *= 1 + sum(dm[t]) / len(dm[t])
        lv[t] = lvl
    es = ema([lv[t] for t in days]); em = dict(zip(days, es))
    for F in forms:
        mem = [(s, fm[F], ft.get(F, {})) for s, (ft, fm, rd) in res.items() if F in fm]
        if len(mem) < MIN_N: continue
        d1 = F // DAY * DAY - DAY
        if d1 not in em or em[d1] is None: continue
        x = {"above": lv[d1] > em[d1], "n": len(mem)}
        for nm in ("m7", "m28"):
            v = [f[nm] for _, _, f in mem if nm in f]
            if len(v) >= MIN_N: x[nm] = sum(v) / len(v)
        for side in ("L", "S"):
            x[side + "g"] = {h: sum(w[side + "g"][h] for _, w, _ in mem) / len(mem) for h in HZ}
        x["cost"] = sum(w["cost"] for _, w, _ in mem) / len(mem); x["uf"] = {h: sum(w["uf"][h] for _, w, _ in mem) / len(mem) for h in HZ}
        B[F] = x
    return B


def events():
    res = load(); forms = sorted({F for _, fm, _ in res.values() for F in fm}); ev = []
    B = basket(res)
    for hyp, (hk, _, kind) in HYPS.items():
        if kind != "T": continue
        for F, x in B.items():
            if hk not in x or x[hk] == 0: continue
            side = "L" if x[hk] > 0 else "S"; rng = random.Random(f"FG-{hyp}-{F}"); yr = YEAR(F)
            pool = [t for t, y in B.items() if YEAR(t) == yr and abs(t - F) > 14 * DAY and y["above"] == x["above"]]
            same = [t for t in B if YEAR(t) == yr and t != F]
            ev.append({"symbol": "COS", "t": F, "hyp": hyp, "dir": 1 if side == "L" else -1, "val": x[hk], "cost": x["cost"],
                       **{"r" + nm: x[side + "g"][nm] for nm in HZ}, **{"u" + nm: x["uf"][nm] for nm in HZ}, **{"f" + nm: 0.0 for nm in HZ},
                       "nullB": {nm: [B[pool[rng.randrange(len(pool))]][side + "g"][nm] - x["cost"] for _ in range(NNULL)] if pool else [] for nm in HZ},
                       "nullC": {nm: [B[t][side + "g"][nm] - x["cost"] for t in same] for nm in HZ}})
    for F in forms:
        cs = {fk: [(ft[F][fk], s) for s, (ft, fm, _) in res.items() if F in fm and fk in ft.get(F, {})] for fk in ("fu",)}
        for fk, lst in cs.items():
            n = len(lst)
            if n < MIN_N: continue
            lst.sort(); dec = {s: min(4, k * 5 // n) for k, (_, s) in enumerate(lst)}
            mid = [s for s, q in dec.items() if q == 2]
            for hyp, (hk, hq, side) in HYPS.items():
                if hk != fk or HYPS[hyp][2] == "T": continue
                for val, s in lst:
                    if dec[s] != hq: continue
                    fm = res[s][1]; w = fm[F]; rng = random.Random(f"FG-{hyp}-{s}-{F}"); yr = YEAR(F)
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
        out[tag] = K.mde(s, [PRIM, "24"], ckey=K.day_key, m_lot=len(HYPS), m_cum=M_CUM)
        g = {}
        for e in s: g.setdefault(e["t"], []).append(e["u" + PRIM])
        mu = [sum(v) / len(v) for v in g.values()]; G = len(mu); sdc = math.sqrt(sum(x * x for x in mu) / G)
        out[tag]["mde_72_clustere"] = (z(1 - 0.05 / (2 * len(HYPS))) + z(0.8)) * sdc / math.sqrt(G); out[tag]["G_formari"] = G
        out[tag]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_FG.json"), "w"), indent=1); print(json.dumps(out, indent=1))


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
    hl = K.stats2.holm(ps, 0.05, len(HYPS)); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in HYPS:
        v = out[tag][PRIM]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotFG.json"), "w"), indent=1); print(json.dumps(info))
    for tag in HYPS:
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"]
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | nullB %.4f pct %.2f -nullB %.4f p=%.3g | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], v["nullB_mean"], v["nullB_pct"], b["mean"], b["p"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    for h in sys.argv[2:]: HYPS.pop(h)  # ipoteze sarite la putere
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
