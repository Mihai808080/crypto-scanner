"""Lot DA (2026-12-31): deblocari mari de tokeni (>= 2% din oferta in circulatie, toate categoriile cliff in afara de
"noncirculating") -> SHORT 72h in jurul deblocarii (intrare D-1 01:00 UTC, iesire D+2 01:00 UTC). Reguli: preinregistrare-lotDA.md.
Mecanica (date DeFiLlama din cache-ul lotului BM, null B regim, null C aceeasi tendinta fara deblocare) copiata din lotul BM."""
import json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HYP = {"H1": (-1, 72)}          # (zi de intrare fata de D, orizont primar in ore)
HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}
EXCL = {"noncirculating"}; MIN_SIZE = 0.02; COOL = 21; NNULL = 100; NCTL = 20; M_CUM = 280; M_LOT = 1
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def unlock_days():
    out = {}
    for r in json.load(open(os.path.join(K.data.CACHE, "lotBM", "unlocks.json"))):
        sup = {int(t) * 1000 // DAY * DAY: v for t, v in r["unlocked"]}
        n = {}
        for e in r["events"]:
            if e["cat"] not in EXCL and e["n"] > 0:
                d = int(e["t"]) * 1000 // DAY * DAY; n[d] = n.get(d, 0.0) + e["n"]
        ev, last = [], -10 ** 15
        for d in sorted(n):
            s0 = sup.get(d - DAY)
            if not s0 or s0 <= 0: continue
            size = n[d] / s0
            if size >= MIN_SIZE and d - last >= COOL * DAY: ev.append((d, size)); last = d
        if ev: out.setdefault(r["binance"], []).extend(ev)
    return {s: sorted(set(v)) for s, v in out.items()}


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def job(arg):
    sym, evd = arg
    try:
        c = K.Coin(sym)
    except Exception:
        return []
    R = c.rows; em = ema([r[4] for r in R]); evdays = [d for d, _ in evd]
    def ret30(t):
        a, b = c.open_at(t - 30 * DAY), c.open_at(t)
        return b / a - 1 if a and b else None
    days = sorted({r[0] // DAY * DAY for r in R}); out = []
    for D, size in evd:
        for hyp, (off, hp) in HYP.items():
            e0 = D + off * DAY + H
            if not (START <= e0 <= LAST) or e0 not in c.idx: continue
            e = c.event(e0, e0, -1, HZ)
            if e is None: continue
            e.update({"hyp": hyp, "sym": sym, "size": size, "D": D})
            i0 = c.idx[e0]; above = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
            rng = random.Random(f"DA-{sym}-{D}-{hyp}"); yr = YEAR(e0)
            pool = [t + H for t in days if YEAR(t) == yr and abs(t - D) > 21 * DAY and (t + H) in c.idx]
            pool = [t for t in pool if em[c.idx[t] - 1] is not None and (R[c.idx[t] - 1][4] > em[c.idx[t] - 1]) == above]
            e["nullB"] = {nm: [] for nm in HZ}
            for _ in range(NNULL if pool else 0):
                t = pool[rng.randrange(len(pool))]; y = c.event(t, t, -1, HZ)
                if y:
                    for nm in HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
            r0 = ret30(e0); e["nullC"] = {nm: [] for nm in HZ}
            if r0 is not None:
                band = max(0.03, 0.25 * abs(r0))
                cp = [t + H for t in days if (t + H) in c.idx and all(abs(t - d) > 21 * DAY for d in evdays)]
                cp = [t for t in cp if (lambda q: q is not None and abs(q - r0) <= band)(ret30(t))]
                rng.shuffle(cp)
                for t in cp[:NCTL * 2]:
                    y = c.event(t, t, -1, HZ)
                    if y:
                        for nm in HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
                    if len(e["nullC"]["72"]) >= NCTL: break
            out.append(e)
    return out


def events():
    from multiprocessing import Pool
    U = unlock_days()
    with Pool(4) as p: res = p.map(job, sorted(U.items()))
    ev = [e for r in res for e in r]
    return ev, {"tokens_with_events": len(U), "unlock_events": sum(len(v) for v in U.values()),
                "H1": sum(1 for e in ev if e["hyp"] == "H1")}


def stage_mde():
    ev, info = events(); out = {"info": info}
    for tag, (_, hp) in HYP.items():
        s = [e for e in ev if e["hyp"] == tag]
        if len(s) > 20:
            out[tag] = K.mde(s, [str(hp)], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM)
            out[tag]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, "mde_DA.json"), "w"), indent=1); print(json.dumps(out, indent=1))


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


def stage_run(hyps):
    ev, info = events(); out = {"info": info}; ps = {}
    for tag in hyps:
        s = [e for e in ev if e["hyp"] == tag]; hp = str(HYP[tag][1])
        out[tag] = {nm: summarize(s, nm) for nm in HZ}; ps[tag] = out[tag][hp]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in hyps:
        v = out[tag][str(HYP[tag][1])]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotDA.json"), "w"), indent=1)
    print(json.dumps(info))
    for tag in hyps:
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    if sys.argv[1] == "mde": stage_mde()
    else: stage_run(sys.argv[2].split(","))
