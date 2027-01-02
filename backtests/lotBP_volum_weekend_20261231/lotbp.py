"""Lot BP (2026-12-31): ponderea volumului din weekend. Reguli: preinregistrare-lotBP.md.
x = log(volum sambata+duminica / volum luni-vineri) pe saptamana; y = x - mediana (>= 20 monede); z pe 12 saptamani
anterioare (>= 8). H1: z >= ZT -> SHORT (val retail de weekend); H2: z <= -ZT -> LONG. Intrare luni 01:00 UTC, 72h."""
import json, math, os, random, sys, glob
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}
ZT = 2.5; NNULL = 100; NCTL = 20; COOL = 3; WIN = 84; MINW = 8; MIN_TOK = 20; M_CUM = 184; MINRET = 0.01
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def flows():
    """x[D] (D = duminica) = log(volumul de sambata+duminica / volumul de luni-vineri din aceeasi saptamana)."""
    out = {}
    for sym in K.universe("A") + K.universe("B"):
        try:
            rows = K.data.klines(sym)
        except Exception:
            continue
        v, n = {}, {}
        for r in rows:
            k = r[0] // DAY * DAY; v[k] = v.get(k, 0.0) + r[5]; n[k] = n.get(k, 0) + 1
        full = {k: q for k, q in v.items() if n[k] == 24 and q > 0}; x = {}
        for D in full:
            if datetime.fromtimestamp(D / 1000, timezone.utc).weekday() != 6: continue
            we = [full.get(D - k * DAY) for k in (0, 1)]; wd = [full.get(D - k * DAY) for k in range(2, 7)]
            if all(we) and all(wd): x[D] = math.log(sum(we) / sum(wd))
        out[sym] = (sym, x)
    return out, len(out)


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
        a, b = c.open_at(D - 6 * DAY), c.open_at(D + DAY)   # BP: randamentul saptamanii (luni 00:00 -> luni urmatoare 00:00)
        if a and b: ret[D] = b / a - 1
    ev, last = [], {"H1": -10 ** 15, "H2": -10 ** 15}
    for D in sorted(zs):
        if not (START <= D <= LAST) or D not in ret: continue
        z = zs[D]
        if z >= ZT: d, hyp = -1, "H1"
        elif z <= -ZT: d, hyp = 1, "H2"
        else: continue
        if D - last[hyp] < COOL * DAY: continue
        e0 = D + DAY + H; e = c.event(D + DAY, e0, d, HZ)
        if e is None: continue
        last[hyp] = D; e.update({"hyp": hyp, "z": z, "y": x[D], "ret_D": ret[D]})
        i0 = c.idx[e0]; above = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
        rng = random.Random(f"BP-{sy}-{D}"); yr = YEAR(D)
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
    med = {t: sorted(v)[len(v) // 2] for t, v in byday.items() if len(v) >= MIN_TOK}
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
    json.dump(out, open(os.path.join(HERE, "mde_BP.json"), "w"), indent=1); print(json.dumps(out, indent=1))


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
    for tag in ("H1", "H2"):
        s = [e for e in ev if e["hyp"] == tag]
        out[tag] = {nm: summarize(s, nm) for nm in HZ}; ps[tag] = out[tag]["72"]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, 2); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in ("H1", "H2"):
        v = out[tag]["72"]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotBP.json"), "w"), indent=1)
    print(json.dumps(info))
    for tag in ("H1", "H2"):
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
