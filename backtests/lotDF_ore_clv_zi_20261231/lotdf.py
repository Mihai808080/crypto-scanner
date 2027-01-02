"""Lot DF (2026-12-31): trei caracteristici transversale din lumanarile orare. Reguli: preinregistrare-lotDF.md.
La fiecare 3 zile F (00:00 UTC), pe grila CS:
TOW = suma randamentelor log orare 13-21 UTC (orele SUA) - suma 00-08 UTC (orele Asiei), pe F-30..F-1 (>= 25 de zile complete).
CLV = media pe F-7..F-1 a (2c - h - l) / (h - l) zilnic (>= 6 zile).
WDS = media randamentului zilei cu aceeasi zi a saptamanii ca F, pe ultimele 52 de saptamani (>= 40 de valori).
H1 TOW decila de sus -> LONG 72h; H2 CLV decila de sus -> LONG 72h; H3 WDS decila de sus -> LONG 24h (primar).
Randamente, null B, null C (decilele 5-6): mecanica si cache-ul CS."""
import json, math, os, random, sys
import statistics as st
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; PRIM = "72"
NNULL = 100; MIN_N = 50; M_CUM = 280; M_LOT = 3
HYPS = {"H1": ("tow", 9, "L"), "H2": ("clv", 9, "L"), "H3": ("wds", 9, "L")}
PH = {"H1": "72", "H2": "72", "H3": "24"}
START = int(datetime(2020, 6, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
CS_CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCS")
CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotDF"); os.makedirs(CACHE, exist_ok=True)


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def job(sym):
    try:
        c = K.Coin(sym)
    except Exception:
        return sym, {}
    days = {}
    for r in c.rows:
        D = r[0] // DAY * DAY; hr = (r[0] - D) // H; x = days.setdefault(D, {"n": 0, "us": 0.0, "as": 0.0, "h": -1e18, "l": 1e18, "o": None, "c": None})
        x["n"] += 1; lr = math.log(r[4] / r[1]) if r[1] > 0 and r[4] > 0 else 0.0
        if 13 <= hr < 21: x["us"] += lr
        if hr < 8: x["as"] += lr
        x["h"] = max(x["h"], r[2]); x["l"] = min(x["l"], r[3])
        if hr == 0: x["o"] = r[1]
        if hr == 23: x["c"] = r[4]
    full = {D: x for D, x in days.items() if x["n"] == 24 and x["o"] and x["c"]}
    out = {}; F = START
    while F <= LAST:
        f = {}
        w = [full[D] for D in range(F - 30 * DAY, F, DAY) if D in full]
        if len(w) >= 25: f["tow"] = sum(x["us"] for x in w) - sum(x["as"] for x in w)
        w = [full[D] for D in range(F - 7 * DAY, F, DAY) if D in full and full[D]["h"] > full[D]["l"]]
        if len(w) >= 6: f["clv"] = sum((2 * x["c"] - x["h"] - x["l"]) / (x["h"] - x["l"]) for x in w) / len(w)
        w = [full[F - k * 7 * DAY]["c"] / full[F - k * 7 * DAY]["o"] - 1 for k in range(1, 53) if F - k * 7 * DAY in full]
        if len(w) >= 40: f["wds"] = sum(w) / len(w)
        if f: out[F] = f
        F += 3 * DAY
    return sym, out


def load():
    d = json.load(open(os.path.join(CS_CACHE, "jobs.json")))
    f = os.path.join(CACHE, "feats.json")
    if not os.path.exists(f):
        from multiprocessing import Pool
        with Pool(4) as p: json.dump(dict(p.map(job, K.universe("A") + K.universe("B"))), open(f, "w"))
    ft = {s: {int(k): v for k, v in x.items()} for s, x in json.load(open(f)).items()}
    return {s: (ft.get(s, {}), {int(k): v for k, v in fm.items()}) for s, (rd, fm, dv) in d.items()}


def events():
    res = load(); forms = sorted({F for _, fm in res.values() for F in fm}); ev = []
    for F in forms:
        cs = {fk: [(ft[F][fk], s) for s, (ft, fm) in res.items() if F in fm and fk in ft.get(F, {})] for fk in ("tow", "clv", "wds")}
        for fk, lst in cs.items():
            n = len(lst)
            if n < MIN_N: continue
            lst.sort(); dec = {s: min(9, k * 10 // n) for k, (_, s) in enumerate(lst)}
            mid = [s for s, q in dec.items() if q in (4, 5)]
            for hyp, (hk, hq, side) in HYPS.items():
                if hk != fk: continue
                for val, s in lst:
                    if dec[s] != hq: continue
                    fm = res[s][1]; w = fm[F]; rng = random.Random(f"DF-{hyp}-{s}-{F}"); yr = YEAR(F)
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
        PRIM = PH[tag]; out[tag] = K.mde(s, [PRIM], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM)
        g = {}
        for e in s: g.setdefault(e["t"], []).append(e["u" + PRIM])
        mu = [sum(v) / len(v) for v in g.values()]; G = len(mu); sdc = math.sqrt(sum(x * x for x in mu) / G)
        out[tag]["mde_72_clustere"] = (z(1 - 0.05 / (2 * M_LOT)) + z(0.8)) * sdc / math.sqrt(G); out[tag]["G_formari"] = G
        out[tag]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_DF.json"), "w"), indent=1); print(json.dumps(out, indent=1))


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
        out[tag] = o; ps[tag] = o[PH[tag]]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in HYPS:
        v = out[tag][PH[tag]]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotDF.json"), "w"), indent=1); print(json.dumps(info))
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
