"""Lot CZ (2026-12-31): regimul de dispersie transversala. Reguli: preinregistrare-lotCZ.md.
r(i,D) = open(D+1)/open(D) - 1 la 00:00 UTC; DS(D) = abaterea standard transversala a lui r(i,D) pe monedele eligibile
(>= 50). Zi cu dispersie mare: DS(D) >= percentila 80 a lui DS pe D-365..D-1 (>= 200 valide); mica: DS(D) <= mediana.
In zilele cu dispersie mare, decila de sus (castigatoarele zilei) si cea de jos (perdantele):
H1 castigatoare -> SHORT, H2 perdante -> LONG (revenire); H3 castigatoare -> LONG, H4 perdante -> SHORT (momentum).
Intrare D+1 01:00 UTC, iesire 24h (primar), 72h descriptiv. Null B: zile aleatoare ale monedei (acelasi an, aceeasi parte
a EMA200 1h, acelasi sens). Null C: aceeasi moneda, aceeasi decila si acelasi sens in zile cu dispersie MICA din acelasi an."""
import json, math, os, random, sys
import statistics as st
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H}; PRIM = "24"
NNULL, NCTL, MIN_N, M_LOT, M_CUM = 100, 20, 50, 4, 280
HYPS = {"H1": (9, "S"), "H2": (0, "L"), "H3": (9, "L"), "H4": (0, "S")}
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 4 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCZ"); os.makedirs(CACHE, exist_ok=True)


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
    R = c.rows; em = ema([r[4] for r in R]); out = {}
    D = START - DAY
    while D <= LAST:
        a, b = c.open_at(D), c.open_at(D + DAY); e0 = D + DAY + H
        if a and b and e0 in c.idx:
            lo = c.event(D + DAY, e0, 1, HZ)
            if lo:
                i0 = c.idx[e0]  # compact: [r zi, deasupra EMA200, cost, brut long 24h, brut long 72h] (brut = pret + funding)
                out[D] = [b / a - 1, 1 if (em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]) else 0, lo["cost"], lo["r24"], lo["r72"]]
        D += DAY
    return sym, out


def load():
    f = os.path.join(CACHE, "jobs.json")
    if os.path.exists(f):
        return {s: {int(k): v for k, v in d.items()} for s, d in json.load(open(f)).items()}
    from multiprocessing import Pool
    with Pool(4) as p: res = dict(p.map(job, K.universe("A") + K.universe("B")))
    json.dump(res, open(f, "w")); return {s: {int(k): v for k, v in d.items()} for s, d in res.items()}


GI = {"24": 3, "72": 4}
net = lambda x, side, nm: (x[GI[nm]] if side == "L" else -x[GI[nm]]) - x[2]
gross = lambda x, side, nm: x[GI[nm]] if side == "L" else -x[GI[nm]]


def regimes(res):
    days = sorted({D for d in res.values() for D in d})
    DS, dec = {}, {}
    for D in days:
        xs = [(d[D][0], s) for s, d in res.items() if D in d]
        if len(xs) < MIN_N: continue
        v = [x for x, _ in xs]; DS[D] = st.pstdev(v)
        xs.sort(); n = len(xs); dec[D] = {s: min(9, k * 10 // n) for k, (_, s) in enumerate(xs)}
    reg = {}
    for D in DS:
        pr = [DS[D - k * DAY] for k in range(1, 366) if D - k * DAY in DS]
        if len(pr) < 200: continue
        pr.sort(); p80 = pr[int(0.8 * len(pr))]; p50 = pr[len(pr) // 2]
        reg[D] = "hi" if DS[D] >= p80 else ("lo" if DS[D] <= p50 else "mid")
    return DS, dec, reg


def events():
    res = load(); DS, dec, reg = regimes(res); ev = []
    lo_days = {}; pools = {}
    for D, g in reg.items():
        if g == "lo": lo_days.setdefault(YEAR(D), []).append(D)
    for D in sorted(reg):
        if reg[D] != "hi": continue
        for hyp, (q, side) in HYPS.items():
            for s, qq in dec[D].items():
                if qq != q: continue
                d = res[s]; w = d[D]; rng = random.Random(f"CZ-{hyp}-{s}-{D}"); yr = YEAR(D)
                key = (s, yr, w[1])
                if key not in pools: pools[key] = [t for t, x in d.items() if YEAR(t) == yr and x[1] == w[1]]
                pool = [t for t in pools[key] if abs(t - D) > 14 * DAY]
                pc = [t for t in lo_days.get(yr, []) if t in d and dec[t].get(s) == q and abs(t - D) > 7 * DAY]
                rng.shuffle(pc)
                pb = [pool[rng.randrange(len(pool))] for _ in range(NNULL)] if pool else []
                ev.append({"symbol": s, "t": D, "hyp": hyp, "dir": 1 if side == "L" else -1, "cost": w[2], "ds": DS[D],
                           **{"r" + nm: gross(w, side, nm) for nm in HZ}, **{"u" + nm: w[GI[nm]] for nm in HZ}, **{"f" + nm: 0.0 for nm in HZ},
                           "nullB": {nm: [net(d[t], side, nm) for t in pb] for nm in HZ},
                           "nullC": {nm: [net(d[t], side, nm) for t in pc[:NCTL]] for nm in HZ}})
    info = {"coins": len(res), "days_with_regime": len(reg), "hi_days": sum(1 for g in reg.values() if g == "hi"),
            "lo_days": sum(1 for g in reg.values() if g == "lo"), "events": len(ev), **{h: sum(1 for e in ev if e["hyp"] == h) for h in HYPS}}
    return ev, info


def stage_mde():
    ev, info = events(); out = {"info": info}; z = st.NormalDist().inv_cdf
    for tag in HYPS:
        s = [e for e in ev if e["hyp"] == tag]
        out[tag] = K.mde(s, [PRIM, "72"], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM)
        g = {}
        for e in s: g.setdefault(e["t"], []).append(e["u" + PRIM])
        mu = [sum(v) / len(v) for v in g.values()]; G = len(mu); sdc = math.sqrt(sum(x * x for x in mu) / G)
        out[tag]["mde_24_clustere"] = (z(1 - 0.05 / (2 * M_LOT)) + z(0.8)) * sdc / math.sqrt(G); out[tag]["G_zile"] = G
        out[tag]["with_nullC"] = sum(1 for e in s if e["nullC"][PRIM])
        out[tag]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_CZ.json"), "w"), indent=1)
    print(json.dumps(info))
    for tag in HYPS:
        v = out[tag]; print(tag, "n", v["n_events"], "G", v["G_zile"], "sig24 %.4f MDE24 deff3 %.4f clustere %.4f" % (v["sigma_24"], v["mde_24_deff3_lot"], v["mde_24_clustere"]), "nC", v["with_nullC"], v["years"])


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
                     "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]), "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]),
                     "nullC_mean": K.mean([K.mean(e["nullC"][nm]) for e in s if e["nullC"][nm]]),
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
    json.dump(out, open(os.path.join(HERE, "results_lotCZ.json"), "w"), indent=1); print(json.dumps(info))
    for tag in HYPS:
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"]
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | nullB %.4f pct %.2f -nullB %.4f p=%.3g | nullC %.4f -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], v["nullB_mean"], v["nullB_pct"], b["mean"], b["p"], v["nullC_mean"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
