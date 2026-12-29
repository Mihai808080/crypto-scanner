"""Lot BW (2026-12-31): emisiunea neta de stablecoin (USDT+USDC, DeFiLlama). Reguli: preinregistrare-lotBW.md.
x = S(D)/S(D-1) - 1; z pe 90 de zile anterioare; z >= 2 -> LONG. H1: BTC, H2: ETH. Intrare D+1 01:00 UTC, iesire 24h (primar)."""
import json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; PRIM = "24"
ZT = 2.0; WIN = 90; MINW = 60; NNULL = 100; NCTL = 20; COOL = 1; M_CUM = 192
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
HYP = {"H1": ("btc", "BTCUSDT"), "H2": ("eth", "ETHUSDT")}


def series(asset=None):
    d = json.load(open(os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotBW", "stable.json")))
    u = {int(k): v for k, v in d["usdt"].items()}; c = {int(k): v for k, v in d["usdc"].items()}
    S = {t: u[t] + c[t] for t in u if t in c}
    return {t: S[t] / S[t - DAY] - 1 for t in S if t - DAY in S and S[t - DAY] > 0}


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def events_for(hyp):
    asset, sym = HYP[hyp]; x = series(asset)
    c = K.Coin(sym); R = c.rows; em = ema([r[4] for r in R])
    pc = {}
    for D in x:
        prev = [x[d] for d in range(D - WIN * DAY, D, DAY) if d in x]
        if len(prev) < MINW: continue
        m = sum(prev) / len(prev); sd = math.sqrt(sum((v - m) ** 2 for v in prev) / (len(prev) - 1))
        if sd > 0: pc[D] = (x[D] - m) / sd
    ret = {}
    for D in pc:
        a, b = c.open_at(D), c.open_at(D + DAY)
        if a and b: ret[D] = b / a - 1
    ev, last = [], -10 ** 15
    for D in sorted(pc):
        if not (START <= D <= LAST) or D not in ret or pc[D] < ZT: continue
        if D - last < COOL * DAY: continue
        e0 = D + DAY + H; e = c.event(D + DAY, e0, 1, HZ)
        if e is None: continue
        last = D; e.update({"hyp": hyp, "z": pc[D], "y": x[D], "ret_D": ret[D]})
        i0 = c.idx[e0]; above = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
        rng = random.Random(f"BW-{sym}-{D}"); yr = YEAR(D)
        pool = [t for t in ret if YEAR(t) == yr and abs(t - D) > 14 * DAY and (t + DAY + H) in c.idx]
        pool = [t for t in pool if em[c.idx[t + DAY + H] - 1] is not None and
                (R[c.idx[t + DAY + H] - 1][4] > em[c.idx[t + DAY + H] - 1]) == above]
        e["nullB"] = {nm: [] for nm in HZ}
        for _ in range(NNULL if pool else 0):
            t = pool[rng.randrange(len(pool))]; y = c.event(t + DAY, t + DAY + H, 1, HZ)
            if y:
                for nm in HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
        band = max(0.01, 0.25 * abs(ret[D]))
        cp = [t for t in ret if abs(pc.get(t, 9)) < 1 and abs(ret[t] - ret[D]) <= band and abs(t - D) > 7 * DAY]
        rng.shuffle(cp); e["nullC"] = {nm: [] for nm in HZ}
        for t in cp[:NCTL * 2]:
            y = c.event(t + DAY, t + DAY + H, 1, HZ)
            if y:
                for nm in HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
            if len(e["nullC"][PRIM]) >= NCTL: break
        ev.append(e)
    return ev, {"days_with_p": len(pc), "events": len(ev)}


def stage_mde():
    out = {}
    for hyp in HYP:
        s, info = events_for(hyp)
        out[hyp] = {"info": info, **K.mde(s, [PRIM], ckey=K.day_key, m_lot=2, m_cum=M_CUM)}
        out[hyp]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_BW.json"), "w"), indent=1); print(json.dumps(out, indent=1))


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


RUN_HYPS = ("H1",)  # H2 (ETH) sarit la etapa MDE (2,71% > 2%); Holm in lot ramane pe m = 2


def stage_run():
    out, ps = {}, {}
    for hyp in RUN_HYPS:
        s, info = events_for(hyp)
        out[hyp] = {"info": info, **{nm: summarize(s, nm) for nm in HZ}}; ps[hyp] = out[hyp][PRIM]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, 2); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for hyp in RUN_HYPS:
        v = out[hyp][PRIM]
        c = {"holm_lot": bool(hl[hyp]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[hyp]); out[hyp]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotBW.json"), "w"), indent=1)
    for hyp in RUN_HYPS:
        print(hyp, out[hyp]["info"])
        for nm in HZ:
            v = out[hyp][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(hyp, nm + "h n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(hyp, "VERDICT", out[hyp]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
