"""Lot EF (2026-12-31): "regula 80%" din Market Profile, pe volume profile, bare de 5m (cache k5_*, 323 de perpetue A).
Reguli: preinregistrare-lotEF.md. Profilul zilei D-1 (UTC): 100 de intervale egale pe [min, max], volumul quote al fiecarei bare
impartit egal pe intervalele atinse; POC = intervalul maxim; zona de valoare (VA) = extindere din POC spre vecinul cu volum mai mare
pana la >= 70% din volum. Daca deschiderea lui D (00:00) e peste VAH (sub VAL) si apoi doua inchideri consecutive de 30 min sunt in VA,
intrare la open-ul barei urmatoare (cel tarziu 18:00 UTC), SHORT (LONG), tinta = marginea opusa a VA, stop = extrema zilei dinaintea intrarii
(stopul se verifica primul in aceeasi bara), altfel iesire la close-ul ultimei bare a zilei. Funding real intre intrare si iesire.
Null B: 100 de zile aleatoare ale monedei (acelasi an, > 14 zile), aceeasi ora de intrare, acelasi sens, aceleasi distante tinta/stop.
Null C: pana la 20 de zile ale monedei din acelasi an cu deschiderea in VA, aceeasi ora, sens si geometrie."""
import bisect, glob, gzip, json, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sig2 as S  # noqa
K = S.K; DAY = K.DAY; M5 = 300000; NB = 100; VA = 0.70; LAST_E = 216  # 18:00 UTC
NNULL, NCTL, M_LOT, M_CUM = 100, 20, 1, 320
CACHE = os.path.join(S.REPO, "backtests", "perp_univ", ".cache")


def profile(h, l, v):
    lo, hi = l.min(), h.max()
    if not hi > lo: return None
    w = (hi - lo) / NB; vb = np.zeros(NB)
    i0 = np.clip(((l - lo) / w).astype(int), 0, NB - 1); i1 = np.clip(((h - lo) / w).astype(int), 0, NB - 1)
    for a, b, x in zip(i0, i1, v): vb[a:b + 1] += x / (b - a + 1)
    p = int(vb.argmax()); a = b = p; tot = vb[p]; T = vb.sum()
    while tot < VA * T:
        va = vb[a - 1] if a > 0 else -1; vbb = vb[b + 1] if b < NB - 1 else -1
        if va < 0 and vbb < 0: break
        if vbb >= va: b += 1; tot += vbb
        else: a -= 1; tot += va
    return lo + a * w, lo + (b + 1) * w


def sim(o, h, l, c, e, d, tp, sl):
    """Intrare la o[e] in sensul d; tp, sl = distante relative. Intoarce (u, indexul barei de iesire, timp de iesire relativ)."""
    p0 = o[e]; T = p0 * (1 + d * tp); Sl = p0 * (1 - d * sl)
    hs, ls = h[e:], l[e:]
    hitS = np.nonzero(ls <= Sl)[0] if d > 0 else np.nonzero(hs >= Sl)[0]
    hitT = np.nonzero(hs >= T)[0] if d > 0 else np.nonzero(ls <= T)[0]
    kS = hitS[0] if len(hitS) else 10 ** 9; kT = hitT[0] if len(hitT) else 10 ** 9
    if kS == 10 ** 9 and kT == 10 ** 9: return c[-1] / p0 - 1, len(c) - 1
    if kS <= kT: return Sl / p0 - 1, e + kS
    return T / p0 - 1, e + kT


def coin(f):
    sym = os.path.basename(f)[3:-8]; R = json.load(gzip.open(f)); fu = K.data.funding(sym); fts = [x[0] for x in fu]; frs = [x[1] for x in fu]
    by = {}
    for r in R: by.setdefault(r[0] // DAY * DAY, []).append(r)
    days = {D: np.array(rr) for D, rr in by.items() if len(rr) == 288}
    dv = {D: sum(r[5] for r in rr) for D, rr in by.items()}; dk = sorted(dv)
    def liq(D):
        j = bisect.bisect_left(dk, D); prev = [dv[x] for x in dk[max(0, j - 30):j]]
        return sorted(prev)[len(prev) // 2] if len(prev) >= 20 else None
    info = {}
    for D in sorted(days):
        if D - DAY not in days or D > S.LAST: continue
        a = days[D - DAY]; va = profile(a[:, 2], a[:, 3], a[:, 5])
        if va is None: continue
        b = days[D]; o, h, l, c = b[:, 1], b[:, 2], b[:, 3], b[:, 4]; VAL, VAH = va; op = o[0]
        L = liq(D)
        if L is None or L < K.MIN_LIQ: continue
        cost = 2 * K.FEE + 2 * K.slip_for(L)
        if VAL <= op <= VAH: info[D] = {"inside": True, "cost": cost}; continue
        d = -1 if op > VAH else 1; e = None
        for j in range(1, 48):
            c1, c2 = c[6 * j - 1], c[6 * j + 5]
            if VAL <= c1 <= VAH and VAL <= c2 <= VAH: e = 6 * (j + 1); break
        if e is None or e > LAST_E: info[D] = {"inside": False, "cost": cost}; continue
        p0 = o[e]; tgt = VAH if d > 0 else VAL; stp = l[:e].min() if d > 0 else h[:e].max()
        tp, sl = d * (tgt / p0 - 1), d * (1 - stp / p0)
        if not (tp > 0 and sl > 0): info[D] = {"inside": False, "cost": cost}; continue
        info[D] = {"inside": False, "cost": cost, "ev": (d, e, float(tp), float(sl))}
    def run(D, d, e, tp, sl):
        b = days[D]; u, k = sim(b[:, 1], b[:, 2], b[:, 3], b[:, 4], e, d, tp, sl)
        t0, t1 = D + e * M5, D + (k + 1) * M5
        f = -sum(frs[bisect.bisect_right(fts, t0):bisect.bisect_left(fts, t1)])
        return float(u), float(f), float(d * (u + f))
    out = []
    for D, x in info.items():
        if "ev" not in x: continue
        d, e, tp, sl = x["ev"]; u, f, r = run(D, d, e, tp, sl); yr = S.YEAR(D); rng = random.Random(f"EF-{sym}-{D}")
        pool = [t for t in info if S.YEAR(t) == yr and abs(t - D) > 14 * DAY]
        nb = [run(pool[rng.randrange(len(pool))], d, e, tp, sl)[2] - x["cost"] for _ in range(NNULL)] if pool else []
        cp = [t for t in info if info[t]["inside"] and S.YEAR(t) == yr and abs(t - D) > 7 * DAY]; rng.shuffle(cp)
        nc = [run(t, d, e, tp, sl)[2] - x["cost"] for t in cp[:NCTL]]
        out.append({"symbol": sym, "t": D, "dir": d, "ud": u, "fd": f, "rd": r, "cost": x["cost"], "tp": tp, "sl": sl, "e": e,
                    "nullB": {"d": nb}, "nullC": {"d": nc}})
    return out


def events():
    p = os.path.join(CACHE, "lotEF", "events.json")
    if os.path.exists(p): return json.load(open(p))
    from multiprocessing import Pool
    fs = sorted(glob.glob(os.path.join(CACHE, "k5_*.json.gz")))
    with Pool(4) as pool: res = pool.map(coin, fs)
    ev = [e for r in res for e in r]; os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(ev, open(p, "w")); return ev


if __name__ == "__main__":
    ev = events(); info = {"events": len(ev), "coins": len({e["symbol"] for e in ev}), "short": sum(1 for e in ev if e["dir"] < 0),
                           "tp_med": sorted(e["tp"] for e in ev)[len(ev) // 2], "sl_med": sorted(e["sl"] for e in ev)[len(ev) // 2]}
    if sys.argv[1] == "mde":
        m = K.mde(ev, ["d"], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM)
        m["years"] = {y: sum(1 for e in ev if S.YEAR(e["t"]) == y) for y in sorted({S.YEAR(e["t"]) for e in ev})}
        import statistics as st
        Z = st.NormalDist().inv_cdf; g = {}
        for e in ev: g.setdefault(e["t"] // DAY, []).append(e["ud"] + e["fd"])
        mu = [sum(v) / len(v) for v in g.values()]; G = len(mu); m["mde_clustere"] = (Z(1 - 0.05 / 2) + Z(0.8)) * math.sqrt(sum(x * x for x in mu) / G) / math.sqrt(G); m["G"] = G
        json.dump({"info": info, **m}, open(os.path.join(HERE, "mde_EF.json"), "w"), indent=1)
        print(info, {k: (round(v, 5) if isinstance(v, float) else v) for k, v in m.items()})
    else:
        v = S.summarize(ev, "d"); p = v["primary"]
        hl = K.stats2.holm({"H1": p["p"]}, 0.05, M_LOT); hc = K.stats2.holm({"H1": p["p"]}, 0.05, M_CUM)
        c = {"holm_lot": bool(hl["H1"]) and p["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc["H1"])
        tpr = sum(1 for e in ev if abs(e["ud"] - e["dir"] * e["tp"]) < 1e-9) / len(ev)
        json.dump({"info": info, "H1": v, "verdict": c, "tinta_atinsa": tpr}, open(os.path.join(HERE, "results_lotEF.json"), "w"), indent=1)
        b = v["minus_nullB"]; q = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
        print(info); print("H1 n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g brut %.4f cost %.4f | nullB %.4f pct %.2f -nullB %.4f p=%.3g | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f tinta atinsa %.0f%%" % (
            p["mean"], *p["ci"], p["p"], v["gross"], v["cost"], v["nullB_mean"], v["nullB_pct"], b["mean"], b["p"], q["mean"], q["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"], 100 * tpr))
        print("ani", {y: (z[0], round(z[1], 4)) for y, z in v["years"].items()}); print("VERDICT", c)
