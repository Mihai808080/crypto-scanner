"""Lot BK (2026-12-30): decalajul fata de grupul de monede corelate. Reguli: preinregistrare-lotBK.md.
Grup = 10 monede cu cea mai mare corelatie a randamentelor zilnice pe 90 de zile anterioare (recalculat lunea).
g = media grupului in ziua D - randamentul propriu; z pe 60 de zile anterioare (>= 40).
H1: z >= ZT -> LONG (recuperare); H2: z <= -ZT -> SHORT. Intrare D+1 01:00 UTC, iesire 72h (primar)."""
import json, math, os, random, sys, glob
from datetime import datetime, timezone
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}
ZT = 2.5; NNULL = 100; NCTL = 20; COOL = 3; WIN = 60; MINW = 40; M_CUM = 173; NPEER = 10; CWIN = 90; CMIN = 60
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
RUN_HYPS = ("H2",)   # H1 sarit fara putere (MDE 2,15% > 2%), nerulat cu semn
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def flows():
    syms = K.universe("A") + K.universe("B"); opens = {}
    for s in syms:
        try:
            rows = K.data.klines(s)
        except Exception:
            continue
        o = {r[0]: r[1] for r in rows if r[0] % DAY == 0}
        opens[s] = o
    t0 = min(min(o) for o in opens.values() if o) // DAY * DAY; t1 = K.END_MS
    days = list(range(t0, t1, DAY)); di = {d: k for k, d in enumerate(days)}
    S = sorted(s for s in opens if opens[s]); R = np.full((len(S), len(days)), np.nan)
    for a, s in enumerate(S):
        o = opens[s]
        for d in days:
            if d in o and d + DAY in o and o[d] > 0: R[a, di[d]] = o[d + DAY] / o[d] - 1
    G = np.full_like(R, np.nan)
    mondays = [k for k, d in enumerate(days) if datetime.fromtimestamp(d / 1000, timezone.utc).weekday() == 0 and k >= CWIN]
    for m in mondays:
        W = R[:, m - CWIN:m]; ok = np.isfinite(W); cnt = ok.sum(1); act = np.where(cnt >= CMIN)[0]
        if len(act) < NPEER + 2: continue
        X = W[act]; M = np.isfinite(X); Xz = np.where(M, X, 0.0)
        n = M.astype(float) @ M.T.astype(float); sx = Xz @ M.T.astype(float); sxx = (Xz * Xz) @ M.T.astype(float)
        sxy = Xz @ Xz.T
        mx = sx / np.maximum(n, 1); my = mx.T
        cov = sxy / np.maximum(n, 1) - mx * my
        vx = sxx / np.maximum(n, 1) - mx ** 2; vy = vx.T
        C = cov / np.sqrt(np.maximum(vx * vy, 1e-18)); C[n < CMIN] = -9; np.fill_diagonal(C, -9)
        peers = np.argsort(-C, axis=1)[:, :NPEER]
        for k in range(m, min(m + 7, len(days))):
            col = R[act, k]
            for a in range(len(act)):
                own = R[act[a], k]
                if not np.isfinite(own): continue
                pv = col[peers[a]]; pv = pv[np.isfinite(pv)]
                if len(pv) >= 7: G[act[a], k] = pv.mean() - own
    out = {}
    for a, s in enumerate(S):
        out[s] = (s, {days[k]: float(G[a, k]) for k in np.where(np.isfinite(G[a]))[0]})
    return out, len(S)


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def job(arg):
    sy, sym, x = arg
    c = K.Coin(sym); R = c.rows; em = ema([r[4] for r in R])
    days = sorted(x); zs = {}
    for k, D in enumerate(days):
        prev = [x[d] for d in days[max(0, k - 60):k] if D - WIN * DAY <= d < D]
        if len(prev) < MINW: continue
        m = sum(prev) / len(prev); sd = math.sqrt(sum((v - m) ** 2 for v in prev) / (len(prev) - 1))
        if sd > 0: zs[D] = (x[D] - m) / sd
    ret = {}
    for D in zs:                      # randamentul monedei in ziua D (D 00:00 -> D+1 00:00)
        a, b = c.open_at(D), c.open_at(D + DAY)
        if a and b: ret[D] = b / a - 1
    ev, last = [], {"H1": -10 ** 15, "H2": -10 ** 15}
    for D in sorted(zs):
        if not (START <= D <= LAST) or D not in ret: continue
        z = zs[D]
        if z >= ZT: d, hyp = 1, "H1"
        elif z <= -ZT: d, hyp = -1, "H2"
        else: continue
        if D - last[hyp] < COOL * DAY: continue
        e0 = D + DAY + H; e = c.event(D + DAY, e0, d, HZ)
        if e is None: continue
        last[hyp] = D; e.update({"hyp": hyp, "z": z, "y": x[D], "ret_D": ret[D]})
        i0 = c.idx[e0]; above = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
        rng = random.Random(f"BK-{sy}-{D}"); yr = YEAR(D)
        pool = [t for t in ret if YEAR(t) == yr and abs(t - D) > 14 * DAY and (t + DAY + H) in c.idx]
        pool = [t for t in pool if em[c.idx[t + DAY + H] - 1] is not None and
                (R[c.idx[t + DAY + H] - 1][4] > em[c.idx[t + DAY + H] - 1]) == above]
        e["nullB"] = {nm: [] for nm in HZ}
        for _ in range(NNULL if pool else 0):
            t = pool[rng.randrange(len(pool))]; y = c.event(t + DAY, t + DAY + H, d, HZ)
            if y:
                for nm in HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
        band = max(0.01, 0.25 * abs(ret[D]))
        cp = [t for t in ret if abs(zs.get(t, 9)) < 1 and abs(ret[t] - ret[D]) <= band and abs(t - D) > 7 * DAY]
        rng.shuffle(cp); e["nullC"] = {nm: [] for nm in HZ}
        for t in cp[:NCTL * 2]:
            y = c.event(t + DAY, t + DAY + H, d, HZ)
            if y:
                for nm in HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
            if len(e["nullC"]["72"]) >= NCTL: break
        ev.append(e)
    return ev, len(zs)


def events():
    from multiprocessing import Pool
    F, nprot = flows()
    byday = {}
    for sy, (_, d) in F.items():
        for t, v in d.items(): byday.setdefault(t, []).append(v)
    med = {t: 0.0 for t in byday}   # BK: decalajul e deja relativ la grup, fara mediana zilei
    args = [(sy, b, {t: v - med[t] for t, v in d.items() if t in med}) for sy, (b, d) in F.items()]
    args = [a for a in args if len(a[2]) > MINW + 5]
    with Pool(4) as p: res = p.map(job, args)
    ev = [e for r, _ in res for e in r]
    return ev, {"coins": nprot, "coins_with_x": len(args), "coin_days_with_z": sum(n for _, n in res),
                "days_with_median": len(med), "events": len(ev),
                "H1": sum(1 for e in ev if e["hyp"] == "H1"), "H2": sum(1 for e in ev if e["hyp"] == "H2")}


def stage_mde():
    ev, info = events(); out = {"info": info}
    for tag in ("H1", "H2"):
        s = [e for e in ev if e["hyp"] == tag]
        if len(s) > 20:
            out[tag] = K.mde(s, ["72"], ckey=K.day_key, m_lot=2, m_cum=M_CUM)
            out[tag]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_BK.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def summarize(s, nm):
    net = [e["r" + nm] - e["cost"] for e in s]; keys = [K.day_key(e) for e in s]; prim = K.cl(net, keys); mB = []
    for r in range(NNULL):
        v = [e["nullB"][nm][r] for e in s if len(e["nullB"][nm]) > r]
        if v: mB.append(sum(v) / len(v))
    pB = [(e["r" + nm] - e["cost"] - K.mean(e["nullB"][nm]), K.day_key(e)) for e in s if e["nullB"][nm]]
    pC = [(e["r" + nm] - e["cost"] - K.mean(e["nullC"][nm]), K.day_key(e)) for e in s if e["nullC"][nm]]
    yrs = {}
    for e, v in zip(s, net): yrs.setdefault(YEAR(e["t"]), []).append(v)
    yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
    return {"primary": prim, "gross": K.mean([e["r" + nm] for e in s]), "cost": K.mean([e["cost"] for e in s]),
            "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB) if mB else 0,
            "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
            "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None,
            "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
            "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
            "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
            "win": sum(1 for v in net if v > 0) / len(net)}


def stage_run():
    ev, info = events(); out = {"info": info}; ps = {}
    for tag in RUN_HYPS:
        s = [e for e in ev if e["hyp"] == tag]
        out[tag] = {nm: summarize(s, nm) for nm in HZ}; ps[tag] = out[tag]["72"]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, 2); hc = K.stats2.holm(ps, 0.05, M_CUM)   # m = 2 in lot, conservator
    for tag in RUN_HYPS:
        v = out[tag]["72"]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotBK.json"), "w"), indent=1)
    print(json.dumps(info))
    for tag in RUN_HYPS:
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
