"""Lot BZ (2026-12-31): efectul zilei de luni. Reguli: preinregistrare-lotBZ.md.
H1: LONG BTCUSDT luni 00:00 -> marti 00:00 UTC. H2: LONG pe cosul egal ponderat A+B, aceleasi ore.
Null B: alte zile (marti-duminica) din acelasi an, BTC de aceeasi parte a EMA200 1h. Null C: alte zile cu randamentul
zilei precedente apropiat."""
import json, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H}; PRIM = "24"
NNULL = 100; NCTL = 20; MIN_N = 50; M_CUM = 195; M_LOT = 2
START = int(datetime(2020, 3, 2, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
WD = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).weekday()  # 0 = luni
CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotBZ"); os.makedirs(CACHE, exist_ok=True)


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def job(sym):
    """Pentru fiecare zi D: castigul long 24h (net, brut, cost, u+f) si randamentul zilei precedente."""
    try:
        c = K.Coin(sym)
    except Exception:
        return sym, {}
    out, D = {}, START - DAY
    while D <= LAST:
        e = c.event(D, D, 1, HZ); a, b = c.open_at(D - DAY), c.open_at(D)
        if e and a and b:
            out[D] = (e["r24"] - e["cost"], e["r24"], e["cost"], e["u24"] + e["f24"], b / a - 1)
        D += DAY
    return sym, out


def daily():
    f = os.path.join(CACHE, "daily.json")
    if os.path.exists(f):
        d = json.load(open(f)); return {int(k): v for k, v in d["basket"].items()}, {int(k): v for k, v in d["btc"].items()}, \
            {int(k): v for k, v in d["side"].items()}
    from multiprocessing import Pool
    with Pool(4) as p: res = dict(p.map(job, K.universe("A") + K.universe("B")))
    days = sorted({d for v in res.values() for d in v}); basket = {}
    for d in days:
        xs = [v[d] for v in res.values() if d in v]
        if len(xs) >= MIN_N:
            basket[d] = [K.mean([x[i] for x in xs]) for i in range(5)] + [len(xs)]
    _, btc = job("BTCUSDT")
    c = K.Coin("BTCUSDT"); R = c.rows; em = ema([r[4] for r in R]); side = {}
    for d in days:
        if d in c.idx and c.idx[d] > 0 and em[c.idx[d] - 1] is not None:
            side[d] = R[c.idx[d] - 1][4] > em[c.idx[d] - 1]
    json.dump({"basket": basket, "btc": btc, "side": side}, open(f, "w"))
    return basket, btc, side


def events_for(hyp):
    basket, btc, side = daily()
    S = btc if hyp == "H1" else basket
    days = [d for d in sorted(S) if START <= d <= LAST and d in side]
    ev = []
    for D in days:
        if WD(D) != 0: continue
        net, gross, cost, uf, prev = S[D][:5]
        e = {"t": D, "dir": 1, "cost": cost, "r24": gross, "u24": uf, "f24": 0.0, "prev": prev}
        rng = random.Random(f"BZ-{hyp}-{D}"); yr = YEAR(D)
        pool = [t for t in days if WD(t) != 0 and YEAR(t) == yr and abs(t - D) > 7 * DAY and side[t] == side[D]]
        e["nullB"] = {PRIM: [S[pool[rng.randrange(len(pool))]][0] for _ in range(NNULL)] if pool else []}
        band = max(0.01, 0.25 * abs(prev))
        cp = [t for t in days if WD(t) != 0 and abs(t - D) > 7 * DAY and abs(S[t][4] - prev) <= band]
        rng.shuffle(cp); e["nullC"] = {PRIM: [S[t][0] for t in cp[:NCTL]]}
        ev.append(e)
    return ev, {"mondays": len(ev), "days": len(days)}


def stage_mde():
    out = {}
    for hyp in ("H1", "H2"):
        s, info = events_for(hyp)
        out[hyp] = {"info": info, **K.mde(s, [PRIM], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM)}
        out[hyp]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_BZ.json"), "w"), indent=1); print(json.dumps(out, indent=1))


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
    out, ps = {}, {}
    for hyp in ("H1", "H2"):
        s, info = events_for(hyp)
        out[hyp] = {"info": info, PRIM: summarize(s, PRIM)}; ps[hyp] = out[hyp][PRIM]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for hyp in ("H1", "H2"):
        v = out[hyp][PRIM]
        c = {"holm_lot": bool(hl[hyp]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[hyp]); out[hyp]["verdict"] = c
    basket, btc, side = daily(); tab = {}
    for nm, S in (("BTC", btc), ("cos", basket)):
        for wd in range(7):
            v = [S[d] for d in S if START <= d <= LAST and WD(d) == wd]
            tab[f"{nm}_{wd}"] = {"n": len(v), "net": K.mean([x[0] for x in v]), "brut": K.mean([x[1] for x in v])}
    out["zile_descriptiv"] = tab
    json.dump(out, open(os.path.join(HERE, "results_lotBZ.json"), "w"), indent=1)
    for hyp in ("H1", "H2"):
        v = out[hyp][PRIM]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
        print(hyp, out[hyp]["info"], "n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
              "brut %.4f cost %.4f | nullB %.4f pct %.2f -nullB %.4f p=%.3g | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                  v["gross"], v["cost"], v["nullB_mean"], v["nullB_pct"], b["mean"], b["p"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
        print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(hyp, "VERDICT", out[hyp]["verdict"])
    for k, v in tab.items(): print(k, v["n"], "net %.4f brut %.4f" % (v["net"], v["brut"]))


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
