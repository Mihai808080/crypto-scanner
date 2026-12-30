"""Lot DM (2026-12-31): momentumul intraday (Gao, Han, Li, Zhou 2018), pe perpetue lichide, bare de 5 minute.
Reguli: preinregistrare-lotDM.md. H1: semnul r(00:00-00:30 UTC) -> pozitie 23:30-24:00 UTC. H2: semnul r(00:00-23:30) ->
pozitie 23:30-24:00. H3: sesiunea New York, zile lucratoare: semnul r(09:30-10:00 ET) -> pozitie 15:30-16:00 ET.
Intrare la open-ul primei bare de 5m a ferestrei, iesire la close-ul ultimei (fara decontare de funding in fereastra).
Cost = 2 x 0,05% + 2 x slippage dupa lichiditate (evkit). Null B: zile aleatoare ale monedei, acelasi an, acelasi sens.
Null C: zilele monedei din acelasi an cu |semnal| in treimea de jos, acelasi sens."""
import glob, gzip, json, math, os, sys
import statistics as st
from datetime import datetime, timezone, timedelta
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "perp_univ"))
import evkit as K  # noqa
DAY, M5 = K.DAY, 300000
NNULL, NCTL, M_LOT, M_CUM = 100, 20, 3, 320
CACHE = os.path.join(HERE, "..", "perp_univ", ".cache")
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def ny_offset_h(day_ms):
    """Ore UTC - ET: 4 in perioada DST SUA (a doua duminica din martie - prima duminica din noiembrie), altfel 5."""
    d = datetime.fromtimestamp(day_ms / 1000, timezone.utc).date(); y = d.year
    mar = datetime(y, 3, 8).date(); mar += timedelta(days=(6 - mar.weekday()) % 7)
    nov = datetime(y, 11, 1).date(); nov += timedelta(days=(6 - nov.weekday()) % 7)
    return 4 if mar <= d < nov else 5


def windows(D):
    """(semnal_start, semnal_end, trade_start, trade_end) in ms; *_end = start-ul ultimei bare + 5m."""
    w = {"H1": (D, D + 30 * 60000, D + 23 * 3600000 + 30 * 60000, D + DAY),
         "H2": (D, D + 23 * 3600000 + 30 * 60000, D + 23 * 3600000 + 30 * 60000, D + DAY)}
    if datetime.fromtimestamp(D / 1000, timezone.utc).weekday() < 5:
        o = ny_offset_h(D) * 3600000; a = D + o + 9 * 3600000 + 30 * 60000; b = D + o + 15 * 3600000 + 30 * 60000
        w["H3"] = (a, a + 30 * 60000, b, b + 30 * 60000)
    return w


def coin(path):
    rows = json.load(gzip.open(path, "rt"))
    rows = [r for r in rows if r[0] < K.END_MS]
    if len(rows) < 288 * 60: return []
    ts = np.array([r[0] for r in rows], dtype=np.int64); op = np.array([r[1] for r in rows]); cl = np.array([r[4] for r in rows])
    qv = np.array([r[5] for r in rows]); idx = {int(t): i for i, t in enumerate(ts)}
    dk = ts // DAY; days = np.unique(dk); dvol = {int(d): float(qv[dk == d].sum()) for d in days}; dl = sorted(dvol)
    out = []
    for j, d in enumerate(dl):
        prev = [dvol[x] for x in dl[max(0, j - 30):j] if x >= d - 30]
        if len(prev) < 20: continue
        liq = sorted(prev)[len(prev) // 2]
        if liq < K.MIN_LIQ: continue
        D = d * DAY; cost = 2 * K.FEE + 2 * K.slip_for(liq)
        for h, (s0, s1, t0, t1) in windows(D).items():
            i0, i1, j0, j1 = idx.get(s0), idx.get(s1 - M5), idx.get(t0), idx.get(t1 - M5)
            if None in (i0, i1, j0, j1) or i1 - i0 != (s1 - s0) // M5 - 1 or j1 - j0 != (t1 - t0) // M5 - 1: continue
            sig = cl[i1] / op[i0] - 1 if h != "H2" else op[j0] / op[i0] - 1
            out.append((h, D, sig, cl[j1] / op[j0] - 1, cost))
    return out


def load():
    p = os.path.join(CACHE, "lotDM", "jobs.json"); os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p): return json.load(open(p))
    from multiprocessing import Pool
    fs = sorted(glob.glob(os.path.join(CACHE, "k5_*.json.gz")))
    with Pool(4) as pool: res = pool.map(coin, fs)
    d = {os.path.basename(f)[3:-8]: r for f, r in zip(fs, res) if r}
    json.dump(d, open(p, "w")); return d


def events(hyp):
    """Intoarce matrici numpy pentru ipoteza: zi, an, dir, u (randamentul ferestrei), cost, nullB (n x NNULL), nullC medie."""
    res = load(); rng = np.random.default_rng(abs(hash(("DM", hyp))) % 2 ** 32 if False else {"H1": 11, "H2": 12, "H3": 13}[hyp])
    T, Y, Dd, U, C, NB, NC, S = [], [], [], [], [], [], [], []
    for s, rows in sorted(res.items()):
        rows = [r for r in rows if r[0] == hyp and r[2] != 0]
        if not rows: continue
        by = {}
        for r in rows: by.setdefault(YEAR(r[1]), []).append(r)
        for y, rr in by.items():
            if len(rr) < 30: continue
            u = np.array([r[3] for r in rr]); sg = np.array([r[2] for r in rr]); c = np.array([r[4] for r in rr])
            d = np.sign(sg); thr = np.quantile(np.abs(sg), 1 / 3); calm = np.where(np.abs(sg) <= thr)[0]
            n = len(rr); draws = rng.integers(0, n, size=(n, NNULL))
            nb = d[:, None] * u[draws] - c[:, None]
            cd = calm[rng.integers(0, len(calm), size=(n, NCTL))]
            nc = (d[:, None] * u[cd] - c[:, None]).mean(1)
            T += [r[1] for r in rr]; Y += [y] * n; Dd.append(d); U.append(u); C.append(c); NB.append(nb); NC.append(nc); S += [s] * n
    return (np.array(T, dtype=np.int64), np.array(Y), np.concatenate(Dd), np.concatenate(U), np.concatenate(C),
            np.concatenate(NB), np.concatenate(NC), S)


def clus(v, t):
    """Medie, CI95 si p cu erori grupate pe zi."""
    _, inv = np.unique(t, return_inverse=True); G = inv.max() + 1; n = len(v); m = v.mean()
    sums = np.bincount(inv, weights=v, minlength=G); cnt = np.bincount(inv, minlength=G)
    se = math.sqrt(G / (G - 1) * ((sums - m * cnt) ** 2).sum()) / n; tq = K.stats2.t_ppf(0.975, G - 1)
    return {"n": int(n), "mean": float(m), "ci": [float(m - tq * se), float(m + tq * se)], "G": int(G), "p": float(K.stats2.t_two_sided_p(m / se, G - 1))}


def stage_mde():
    out = {}; z = st.NormalDist().inv_cdf
    for h in ("H1", "H2", "H3"):
        T, Y, d, u, c, nb, nc, S = events(h); n = len(u); sd = float(np.sqrt((u ** 2).mean()))
        _, inv = np.unique(T, return_inverse=True); G = inv.max() + 1
        mu = np.bincount(inv, weights=u, minlength=G) / np.bincount(inv, minlength=G); sdc = float(np.sqrt((mu ** 2).mean()))
        k = z(1 - 0.05 / (2 * M_LOT)) + z(0.8)
        out[h] = {"n_events": n, "coins": len(set(S)), "G_zile": int(G), "sigma": sd, "mde_deff3_lot": k * sd * math.sqrt(3 / n),
                  "mde_clustere": k * sdc / math.sqrt(G), "cost_mediu": float(c.mean()),
                  "years": {int(y): int((Y == y).sum()) for y in np.unique(Y)}}
        print(h, {a: (round(b, 5) if isinstance(b, float) else b) for a, b in out[h].items()})
    json.dump(out, open(os.path.join(HERE, "mde_DM.json"), "w"), indent=1)


RUN = ["H1", "H2"]  # H3 sarita la etapa de putere (MDE pe clustere 0,054% > 0,05%)


def stage_run():
    out = {}; ps = {}
    for h in RUN:
        T, Y, d, u, c, nb, nc, S = events(h); g = d * u; net = g - c
        prim = clus(net, T); mB = nb.mean(0); srt = np.sort(net)
        yrs = {int(y): [int((Y == y).sum()), float(net[Y == y].mean())] for y in np.unique(Y)}
        yok = [v[1] for v in yrs.values() if v[0] >= 20]
        o = {"primary": prim, "gross": float(g.mean()), "cost": float(c.mean()), "nullB_mean": float(mB.mean()),
             "nullB_pct": float((mB < prim["mean"]).mean()), "minus_nullB": clus(net - nb.mean(1), T),
             "nullC_mean": float(nc.mean()), "minus_nullC": clus(net - nc, T), "years": yrs,
             "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok), "mean_without_top5pct": float(srt[: int(len(srt) * 0.95)].mean()),
             "median": float(srt[len(srt) // 2]), "win": float((net > 0).mean()),
             "gross_by_liq": {f"cost<={q:.4f}": float(g[c <= q + 1e-12].mean()) for q in sorted(set(np.round(c, 6)))}}
        out[h] = o; ps[h] = prim["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for h in RUN:
        v = out[h]
        cc = {"holm_lot": bool(hl[h]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
              "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
              "dif_nullC_p05": v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
              "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        cc["CASTIGATOR"] = all(cc.values()); cc["holm_cum"] = bool(hc[h]); v["verdict"] = cc
        p = v["primary"]; b = v["minus_nullB"]; q = v["minus_nullC"]
        print(h, "n", p["n"], "G", p["G"], "net %.5f [%.5f;%.5f] p=%.3g brut %.5f cost %.5f | nullB %.5f pct %.2f -nullB %.5f p=%.3g | nullC %.5f -nullC %.5f p=%.3g | med %.5f castig %.0f%% fara top5 %.5f" % (
            p["mean"], *p["ci"], p["p"], v["gross"], v["cost"], v["nullB_mean"], v["nullB_pct"], b["mean"], b["p"], v["nullC_mean"], q["mean"], q["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
        print("    ani", {y: (a, round(m, 5)) for y, (a, m) in v["years"].items()}); print("    brut pe cost", {k: round(x, 5) for k, x in v["gross_by_liq"].items()})
        print(h, "VERDICT", cc)
    json.dump(out, open(os.path.join(HERE, "results_lotDM.json"), "w"), indent=1)


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
