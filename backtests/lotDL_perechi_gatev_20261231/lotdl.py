"""Lot DL (2026-12-31): pairs trading prin metoda distantei (Gatev, Goetzmann, Rouwenhorst 2006), varianta cu orizont fix.
Reguli: preinregistrare-lotDL.md. La fiecare 3 zile F: pe monedele lichide la F cu 120 de zile complete de randamente (cache CS),
pretul normalizat p = suma log(1+r); cele 20 de perechi cu SSD minim. z = (s_F - media s) / abaterea s, s = p_a - p_b pe fereastra.
H1: |z| >= 2 -> LONG pe piciorul ieftin + SHORT pe cel scump, 50/50, iesire 72h. Null B: alte formari ale aceleiasi perechi
(acelasi an, aceleasi picioare). Null C: formari ale aceleiasi perechi cu |z| < 1 (aceleasi picioare)."""
import json, math, os, random, sys
import statistics as st
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
import numpy as np

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; PRIM = "72"
NNULL = 100; MIN_N = 50; M_CUM = 320; M_LOT = 1; WIN = 120; NPAIR = 20; ZIN = 2.0
HYPS = {"H1": None}
START = int(datetime(2020, 6, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
CS_CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCS")


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def load():
    d = json.load(open(os.path.join(CS_CACHE, "jobs.json")))
    return {s: ({int(k): v for k, v in rd.items()}, {int(k): v for k, v in fm.items()}) for s, (rd, fm, dv) in d.items()}


def pair_ev(fa, fb, nm):
    """Picior long a, short b, 50/50; net = media celor doua randamente nete."""
    return 0.5 * (fa["L"][nm] + fb["S"][nm])


def events():
    res = load(); forms = sorted({F for _, fm in res.values() for F in fm}); ev = []; info_pairs = 0
    zs = {}  # (a,b) -> {F: z}
    sel = {}
    for F in forms:
        days = list(range(F - WIN * DAY, F, DAY))
        coins = [s for s, (rd, fm) in res.items() if F in fm and all(d in rd for d in days)]
        if len(coins) < MIN_N: continue
        M = np.array([[res[s][0][d] for d in days] for s in coins]); P = np.cumsum(np.log1p(np.clip(M, -0.99, None)), axis=1)
        sq = (P ** 2).sum(1); G = P @ P.T; SSD = sq[:, None] + sq[None, :] - 2 * G
        iu = np.triu_indices(len(coins), 1); vals = SSD[iu]; top = np.argsort(vals)[:NPAIR]
        sel[F] = []
        for k in top:
            i, j = iu[0][k], iu[1][k]; sp = P[i] - P[j]; sd = sp.std()
            if sd <= 0: continue
            z = (sp[-1] - sp.mean()) / sd; a, b = coins[i], coins[j]
            sel[F].append((a, b, float(z)))
        # z pentru toate perechile vazute vreodata, la aceasta formare (pentru null B/C)
        idx = {s: n for n, s in enumerate(coins)}
        for (a, b) in list(zs):
            if a in idx and b in idx:
                sp = P[idx[a]] - P[idx[b]]; sd = sp.std()
                if sd > 0: zs[(a, b)][F] = float((sp[-1] - sp.mean()) / sd)
        for a, b, z in sel[F]: zs.setdefault((a, b), {})[F] = z
    last = {}
    for F in forms:
        for a, b, z in sel.get(F, []):
            if abs(z) < ZIN or F - last.get((a, b), -10 ** 15) < 3 * DAY: continue
            last[(a, b)] = F; info_pairs += 1
            lo, hi = (a, b) if z < 0 else (b, a)  # z<0: a e ieftin fata de b
            fl, fh = res[lo][1], res[hi][1]; yr = YEAR(F); rng = random.Random(f"DL-{lo}-{hi}-{F}")
            other = [t for t in zs[(a, b)] if t != F and YEAR(t) == yr and abs(t - F) > 14 * DAY and t in fl and t in fh]
            calm = [t for t in other if abs(zs[(a, b)][t]) < 1.0]
            ev.append({"symbol": f"{lo}/{hi}", "t": F, "hyp": "H1", "dir": 1, "val": z,
                       "cost": 0.5 * (fl[F]["cost"] + fh[F]["cost"]),
                       **{"r" + nm: 0.5 * (fl[F]["Lg"][nm] + fh[F]["Sg"][nm]) for nm in HZ},
                       **{"u" + nm: 0.5 * (fl[F]["uf"][nm] - fh[F]["uf"][nm]) for nm in HZ}, **{"f" + nm: 0.0 for nm in HZ},
                       "nullB": {nm: [pair_ev(fl[t], fh[t], nm) for t in [other[rng.randrange(len(other))] for _ in range(NNULL)]] if other else [] for nm in HZ},
                       "nullC": {nm: [pair_ev(fl[t], fh[t], nm) for t in calm[:20]] for nm in HZ}})
    return ev, {"coins": len(res), "formations_with_pairs": len(sel), "events": len(ev), "H1": len(ev),
                "pairs_distinct": len({e["symbol"] for e in ev})}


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
    json.dump(out, open(os.path.join(HERE, "mde_DL.json"), "w"), indent=1); print(json.dumps(out, indent=1))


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
    json.dump(out, open(os.path.join(HERE, "results_lotDL.json"), "w"), indent=1); print(json.dumps(info))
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
