"""Lot BR (2026-12-31): momentum saptamanal transversal. Reguli: preinregistrare-lotBR.md.
In fiecare luni M (00:00 UTC): r = open(M) / open(M - 7 zile) - 1 pe monedele lichide (>= 50). Decila de sus -> LONG,
decila de jos -> SHORT; intrare M 01:00 UTC, iesire 168h (primar), 72h descriptiv.
Null B: alte luni din aceeasi moneda si an, aceeasi parte a EMA200 1h, acelasi sens. Null C: media monedelor din decilele
5-6 in aceeasi saptamana, acelasi sens (scoate piata)."""
import json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"72": 72 * H, "168": 168 * H}
NNULL = 100; MIN_N = 50; M_CUM = 187
START = int(datetime(2020, 3, 2, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def job(sym):
    """Pentru fiecare luni: randamentul trecut, partea EMA si castigul net long/short pe orizonturi."""
    try:
        c = K.Coin(sym)
    except Exception:
        return sym, {}
    R = c.rows; em = ema([r[4] for r in R]); out = {}
    M = START
    while M <= LAST:
        e0 = M + H; a, b = c.open_at(M - 7 * DAY), c.open_at(M)
        if a and b and e0 in c.idx:
            lo = c.event(M, e0, 1, HZ); sh = c.event(M, e0, -1, HZ)
            if lo and sh:
                i0 = c.idx[e0]
                out[M] = {"past": b / a - 1, "above": em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1],
                          "L": {nm: lo["r" + nm] - lo["cost"] for nm in HZ}, "S": {nm: sh["r" + nm] - sh["cost"] for nm in HZ},
                          "Lg": {nm: lo["r" + nm] for nm in HZ}, "Sg": {nm: sh["r" + nm] for nm in HZ}, "cost": lo["cost"],
                          "uf": {nm: lo["u" + nm] + lo["f" + nm] for nm in HZ}}
        M += 7 * DAY
    return sym, out


def events():
    from multiprocessing import Pool
    with Pool(4) as p: res = dict(p.map(job, K.universe("A") + K.universe("B")))
    weeks = sorted({m for v in res.values() for m in v}); ev = []
    for m in weeks:
        cs = sorted(((v[m]["past"], s) for s, v in res.items() if m in v))
        n = len(cs)
        if n < MIN_N: continue
        dec = {s: min(9, k * 10 // n) for k, (_, s) in enumerate(cs)}
        mid = [s for s, q in dec.items() if q in (4, 5)]
        for s, q in dec.items():
            if q not in (0, 9): continue
            hyp, side = ("H1", "L") if q == 9 else ("H2", "S")
            w = res[s][m]; rng = random.Random(f"BR-{s}-{m}"); yr = YEAR(m)
            pool = [t for t, x in res[s].items() if YEAR(t) == yr and abs(t - m) > 14 * DAY and x["above"] == w["above"]]
            e = {"symbol": s, "t": m, "hyp": hyp, "dir": 1 if side == "L" else -1, "past": w["past"], "cost": w["cost"],
                 **{"r" + nm: w[side + "g"][nm] for nm in HZ}, **{"u" + nm: w["uf"][nm] for nm in HZ}, **{"f" + nm: 0.0 for nm in HZ},
                 "nullB": {nm: [res[s][pool[rng.randrange(len(pool))]][side][nm] for _ in range(NNULL)] if pool else [] for nm in HZ},
                 "nullC": {nm: [res[x][m][side][nm] for x in mid] for nm in HZ}}
            ev.append(e)
    return ev, {"coins": len(res), "weeks": len(weeks), "events": len(ev),
                "H1": sum(1 for e in ev if e["hyp"] == "H1"), "H2": sum(1 for e in ev if e["hyp"] == "H2")}


def stage_mde():
    ev, info = events(); out = {"info": info}
    for tag in ("H1", "H2"):
        s = [e for e in ev if e["hyp"] == tag]
        out[tag] = K.mde(s, ["168"], ckey=K.day_key, m_lot=2, m_cum=M_CUM)
        # varianta pe clustere saptamanale (toate evenimentele dintr-o saptamana au aceeasi zi de intrare)
        g = {}
        for e in s: g.setdefault(e["t"], []).append(e["u168"])       # nesemnat: RMS al mediilor pe saptamana, in jurul lui 0
        mu = [sum(v) / len(v) for v in g.values()]; G = len(mu)
        sdc = math.sqrt(sum(x * x for x in mu) / G)
        out[tag]["mde_168_clustere_saptamanale"] = 2.8 * sdc / math.sqrt(G); out[tag]["G_saptamani"] = G
    json.dump(out, open(os.path.join(HERE, "mde_BR.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run():
    ev, info = events(); out = {"info": info}; ps = {}
    for tag in ("H1", "H2"):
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
                     "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB) if mB else 0,
                     "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
                     "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]),
                     "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
                     "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
                     "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
                     "win": sum(1 for v in net if v > 0) / len(net)}
        out[tag] = o; ps[tag] = o["168"]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, 2); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in ("H1", "H2"):
        v = out[tag]["168"]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotBR.json"), "w"), indent=1); print(json.dumps(info))
    for tag in ("H1", "H2"):
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"]
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
