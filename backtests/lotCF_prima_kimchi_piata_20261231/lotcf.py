"""Lot CF (2026-12-31): prima coreeana la nivelul pietei (kimchi). Reguli: preinregistrare-lotCF.md.
K(D) = media ln(Upbit KRW-X / (Binance X la D+1 00:00 * USD/KRW BCE)) pe X = BTC, ETH; p = percentila in 90 de zile.
p >= 0,90 -> H1 SHORT BTC (intrare D+1 01:00, 24h), H2 SHORT cos A+B (intrare D+1 00:00, 24h; cache BZ)."""
import csv, json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H}; PRIM = "24"
PT = 0.90; WIN = 90; MINW = 60; NNULL = 100; NCTL = 20; COOL = 1; M_CUM = 215; M_LOT = 2
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
C = os.path.join(REPO, "backtests", "perp_univ", ".cache")
ms = lambda s: int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)


def fx():
    def rd(c):
        out = {}
        for r in csv.DictReader(open(os.path.join(C, "lotCF", f"ecb_{c}.csv"), encoding="utf-8")):
            if r["OBS_VALUE"]: out[ms(r["TIME_PERIOD"])] = float(r["OBS_VALUE"])
        return out
    krw, usd = rd("KRW"), rd("USD"); days = sorted(set(krw) & set(usd)); out, last = {}, None
    D = days[0]
    while D <= days[-1] + 10 * DAY:
        if D in krw and D in usd: last = krw[D] / usd[D]
        out[D] = last; D += DAY
    return out


def kimchi():
    f = fx(); P = {}
    for x in ("BTC", "ETH"):
        c = K.Coin(x + "USDT"); up = json.load(open(os.path.join(C, "upbit", f"days_{x}.json")))
        for t, o, h, l, cl, v in up:
            b = c.open_at(t + DAY)
            if b and cl > 0 and f.get(t): P.setdefault(t, {})[x] = math.log(cl / (b * f[t]))
    k = {t: (v["BTC"] + v["ETH"]) / 2 for t, v in P.items() if len(v) == 2}
    pc = {}
    for D in k:
        prev = [k[d] for d in range(D - WIN * DAY, D, DAY) if d in k]
        if len(prev) >= MINW: pc[D] = sum(1 for v in prev if v < k[D]) / len(prev)
    return k, pc


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def events_btc():
    k, pc = kimchi(); d = -1
    c = K.Coin("BTCUSDT"); R = c.rows; em = ema([r[4] for r in R]); ret = {}
    for D in pc:
        a, b = c.open_at(D), c.open_at(D + DAY)
        if a and b: ret[D] = b / a - 1
    ev, last = [], -10 ** 15
    for D in sorted(pc):
        if not (START <= D <= LAST) or D not in ret or pc[D] < PT or D - last < COOL * DAY: continue
        e0 = D + DAY + H; e = c.event(D + DAY, e0, d, HZ)
        if e is None: continue
        last = D; e.update({"p": pc[D], "k": k[D], "ret_D": ret[D]})
        i0 = c.idx[e0]; above = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
        rng = random.Random(f"CF-H1-{D}"); yr = YEAR(D)
        pool = [t for t in ret if YEAR(t) == yr and abs(t - D) > 14 * DAY and (t + DAY + H) in c.idx]
        pool = [t for t in pool if em[c.idx[t + DAY + H] - 1] is not None and
                (R[c.idx[t + DAY + H] - 1][4] > em[c.idx[t + DAY + H] - 1]) == above]
        e["nullB"] = {nm: [] for nm in HZ}
        for _ in range(NNULL if pool else 0):
            t = pool[rng.randrange(len(pool))]; y = c.event(t + DAY, t + DAY + H, d, HZ)
            if y:
                for nm in HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
        band = max(0.01, 0.25 * abs(ret[D]))
        cp = [t for t in ret if 0.25 <= pc.get(t, -1) <= 0.75 and abs(ret[t] - ret[D]) <= band and abs(t - D) > 7 * DAY]
        rng.shuffle(cp); e["nullC"] = {nm: [] for nm in HZ}
        for t in cp[:NCTL * 2]:
            y = c.event(t + DAY, t + DAY + H, d, HZ)
            if y:
                for nm in HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
            if len(e["nullC"][PRIM]) >= NCTL: break
        ev.append(e)
    return ev, {"days_with_p": len(pc), "events": len(ev)}


def events_basket():
    k, pc = kimchi()
    d = json.load(open(os.path.join(C, "lotBZ", "daily.json")))
    S = {int(t): v for t, v in d["basket"].items()}; side = {int(t): v for t, v in d["side"].items()}
    sh = lambda t: -S[t][3] - S[t][2]  # short pe cos in ziua t: -(u+f) - cost
    days = [D for D in sorted(pc) if START <= D <= LAST and (D + DAY) in S and (D + DAY) in side]
    ev, last = [], -10 ** 15
    for D in days:
        if pc[D] < PT or D - last < COOL * DAY: continue
        last = D; t1 = D + DAY
        e = {"t": D, "dir": -1, "cost": S[t1][2], "r24": -S[t1][3], "u24": S[t1][3], "f24": 0.0, "p": pc[D]}
        rng = random.Random(f"CF-H2-{D}"); yr = YEAR(D)
        pool = [t for t in days if YEAR(t) == yr and abs(t - D) > 14 * DAY and side[t + DAY] == side[t1]]
        e["nullB"] = {PRIM: [sh(pool[rng.randrange(len(pool))] + DAY) for _ in range(NNULL)] if pool else []}
        rD = S[t1][4]  # randamentul cosului in ziua D (= "prev" al zilei D+1)
        band = max(0.01, 0.25 * abs(rD))
        cp = [t for t in days if 0.25 <= pc[t] <= 0.75 and abs(S[t + DAY][4] - rD) <= band and abs(t - D) > 7 * DAY]
        rng.shuffle(cp); e["nullC"] = {PRIM: [sh(t + DAY) for t in cp[:NCTL]]}
        ev.append(e)
    return ev, {"days": len(days), "events": len(ev)}


def stage_mde():
    out = {}
    for hyp, fn in (("H1", events_btc), ("H2", events_basket)):
        s, info = fn()
        names = [PRIM, "72"] if hyp == "H1" else [PRIM]
        out[hyp] = {"info": info, **K.mde(s, names, ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM)}
        out[hyp]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_CF.json"), "w"), indent=1); print(json.dumps(out, indent=1))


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
    for hyp, fn in (("H1", events_btc), ("H2", events_basket)):
        s, info = fn(); names = list(HZ) if hyp == "H1" else [PRIM]
        out[hyp] = {"info": info, **{nm: summarize(s, nm) for nm in names}}; ps[hyp] = out[hyp][PRIM]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for hyp in ("H1", "H2"):
        v = out[hyp][PRIM]
        c = {"holm_lot": bool(hl[hyp]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[hyp]); out[hyp]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotCF.json"), "w"), indent=1)
    for hyp in ("H1", "H2"):
        print(hyp, out[hyp]["info"])
        for nm in [k for k in HZ if k in out[hyp]]:
            v = out[hyp][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(hyp, nm + "h n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(hyp, "VERDICT", out[hyp]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
