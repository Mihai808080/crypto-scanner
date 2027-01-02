"""Lot CT (2026-12-31): deriva dupa listarea unui perpetuu nou pe Binance USDT-M. Reguli: preinregistrare-lotCT.md.
Listare = prima bara orara a monedei in cache, daca e >= 2020-01-01. Intrare la open-ul barei listare+24h, SHORT.
H1 iesire dupa 7 zile, H2 iesire dupa 30 de zile (3 zile descriptiv). Slippage dupa volumul zilelor de dinainte de intrare.
Null B: aceeasi moneda, intrari la zile aleatoare intre 60 si 365 de zile dupa listare, acelasi sens.
Null C: piata egal ponderata (toate perpetuele cu date) pe aceeasi fereastra, acelasi sens."""
import json, math, os, random, sys
import statistics as st
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"3": 3 * DAY, "7": 7 * DAY, "30": 30 * DAY}; HYPS = {"H1": "7", "H2": "30"}
NNULL = 100; M_CUM = 260; M_LOT = 2
START = int(datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCT"); os.makedirs(CACHE, exist_ok=True)


def job(sym):
    try:
        c = K.Coin(sym)
    except Exception:
        return sym, None
    R = c.rows
    if not R: return sym, None
    t0 = R[0][0]; daily = {}
    for r in R:
        if r[0] % DAY == 0 and r[0] + DAY in c.idx: daily[r[0]] = c.open_at(r[0] + DAY) / r[1] - 1
    out = {"t0": t0, "daily": daily, "ev": None, "nb": []}
    e0 = t0 + 24 * H
    if t0 >= START and e0 in c.idx:
        vol = sum(r[5] for r in R[:24]); o0 = c.open_at(e0); ev = {"liq": vol, "cost": 2 * K.FEE + 2 * K.slip_for(vol)}
        ok = True
        for nm, h in HZ.items():
            o1 = c.open_at(e0 + h)
            if o1 is None: ok = False; break
            ev["u" + nm] = o1 / o0 - 1; ev["f" + nm] = c.fund_long(e0, e0 + h)
        if ok: out["ev"] = {"e0": e0, **ev}
    # null B: intrari la ore 00:00 intre 60 si 365 de zile de la listare
    for d in range(60, 366):
        e = (t0 // DAY + d) * DAY + H; o0 = c.open_at(e); liq = c.liq(e)
        if o0 is None or liq is None or liq < K.MIN_LIQ: continue
        x = {"cost": 2 * K.FEE + 2 * K.slip_for(liq)}; ok = True
        for nm, h in HZ.items():
            o1 = c.open_at(e + h)
            if o1 is None: ok = False; break
            x["r" + nm] = -((o1 / o0 - 1) + c.fund_long(e, e + h)) - x["cost"]
        if ok: out["nb"].append(x)
    return sym, out


def load():
    f = os.path.join(CACHE, "jobs.json")
    if os.path.exists(f): return json.load(open(f))
    from multiprocessing import Pool
    with Pool(2) as p: res = {s: o for s, o in p.map(job, K.universe("A") + K.universe("B")) if o}
    json.dump(res, open(f, "w")); return res


def events():
    res = load(); mk = {}
    for s, o in res.items():
        for d, v in o["daily"].items(): mk.setdefault(int(d), []).append(v)
    mkt = {d: st.fmean(v) for d, v in mk.items() if len(v) >= 10}
    ev = []
    for s, o in res.items():
        e = o["ev"]
        if not e or e["liq"] < K.MIN_LIQ: continue
        rng = random.Random(f"CT-{s}"); x = {"symbol": s, "t": e["e0"], "cost": e["cost"], "liq": e["liq"]}
        d0 = (e["e0"] // DAY + 1) * DAY  # piata: de la ziua urmatoare intreaga (aproximare de 23h)
        for nm, h in HZ.items():
            x["u" + nm] = e["u" + nm] + e["f" + nm]; x["r" + nm] = -x["u" + nm]
            ds = [d0 + k * DAY for k in range(h // DAY)]
            x["nullC" + nm] = -(math.prod(1 + mkt[d] for d in ds if d in mkt) - 1) - e["cost"] if all(d in mkt for d in ds) else None
            x["nullB" + nm] = [o["nb"][rng.randrange(len(o["nb"]))]["r" + nm] for _ in range(NNULL)] if o["nb"] else []
        ev.append(x)
    return ev


def stage_mde():
    ev = events(); z = st.NormalDist().inv_cdf; out = {"n_listari": len(ev), "years": {}}
    for e in ev: out["years"][YEAR(e["t"])] = out["years"].get(YEAR(e["t"]), 0) + 1
    for tag, nm in HYPS.items():
        u = [e["u" + nm] for e in ev]; sd = math.sqrt(sum(v * v for v in u) / len(u))
        g = {}
        for e in ev: g.setdefault(K.month_key(e), []).append(e["u" + nm])
        mu = [sum(v) / len(v) for v in g.values()]; G = len(mu); sdc = math.sqrt(sum(v * v for v in mu) / G)
        zz = z(1 - 0.05 / (2 * M_LOT)) + z(0.8)
        out[tag] = {"n": len(u), "sigma": sd, "mde_iid": zz * sd / math.sqrt(len(u)), "mde_deff3": zz * sd * math.sqrt(3 / len(u)),
                    "mde_clustere_luna": zz * sdc / math.sqrt(G), "G_luni": G}
    json.dump(out, open(os.path.join(HERE, "mde_CT.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run():
    ev = events(); out = {"n": len(ev)}; ps = {}
    for tag, prim in HYPS.items():
        o = {}
        for nm in HZ:
            net = [e["r" + nm] - e["cost"] for e in ev]; keys = [K.month_key(e) for e in ev]; p = K.cl(net, keys); mB = []
            for r in range(NNULL):
                v = [e["nullB" + nm][r] for e in ev if len(e["nullB" + nm]) > r]
                if v: mB.append(sum(v) / len(v))
            pB = [(a - K.mean(e["nullB" + nm]), K.month_key(e)) for e, a in zip(ev, net) if e["nullB" + nm]]
            pC = [(a - e["nullC" + nm], K.month_key(e)) for e, a in zip(ev, net) if e["nullC" + nm] is not None]
            yrs = {}
            for e, v in zip(ev, net): yrs.setdefault(YEAR(e["t"]), []).append(v)
            yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
            o[nm] = {"primary": p, "gross": K.mean([e["r" + nm] for e in ev]), "cost": K.mean([e["cost"] for e in ev]),
                     "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < p["mean"]) / len(mB) if mB else 0,
                     "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]), "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]),
                     "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
                     "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
                     "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
                     "win": sum(1 for v in net if v > 0) / len(net)}
        out[tag] = o; ps[tag] = o[prim]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag, prim in HYPS.items():
        v = out[tag][prim]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, "results_lotCT.json"), "w"), indent=1)
    for tag, prim in HYPS.items():
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"]
            print(tag, nm + "z n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f | nullB %.4f pct %.2f -nullB %.4f p=%.3g | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                      v["gross"], v["cost"], v["nullB_mean"], v["nullB_pct"], b["mean"], b["p"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
