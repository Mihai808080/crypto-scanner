"""Lot AY (2026-12-29): revenirea dupa listarea pe piata KRW a Upbit, pe perpetuele Binance. Reguli: preinregistrare-lotAY.md.
Eveniment: prima lumanare 1h a pietei KRW-XXX pe Upbit (fetch_upbit.py), pentru monedele care aveau deja perpetua pe
Binance (date >= 30 de zile inainte, lichiditate >= 10 mil. USDT/zi). Intrare SHORT la open-ul barei Binance 1h de dupa
ora deschiderii Upbit (t0 + 1h), iesire la open dupa 24h / 72h (primar) / 168h. Bani: % din notional (fara stop),
comision + slippage + funding real (evkit). Null B: ora aleatorie din aceeasi moneda si acelasi an, de aceeasi parte a
EMA200 (1h) ca la intrare, acelasi sens, aceleasi orizonturi si costuri (200 de extrageri pe eveniment)."""
import json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H = K.H; HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; NNULL = 200; M_CUM = 162
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000)
LAST = K.END_MS - 8 * 86400000
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
LIST = json.load(open(os.path.join(K.data.CACHE, "upbit", "listings.json")))


def binance_symbol(up, uni):
    for c in (up + "USDT", "1000" + up + "USDT", "1000000" + up + "USDT"):
        if c in uni: return c
    return None


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def job(arg):
    up, sym, t0 = arg
    try:
        c = K.Coin(sym)
    except Exception:
        return None
    if not c.rows or c.rows[0][0] > t0 - 30 * 86400000: return {"skip": "perp_prea_noua", "up": up}
    e0 = (t0 // H + 1) * H
    if e0 not in c.idx: return {"skip": "fara_bara", "up": up}
    ev = c.event(t0, e0, -1, HZ)
    if ev is None: return {"skip": "lichiditate_sau_date", "up": up}
    i0 = c.idx[e0]; R = c.rows
    ev["up"] = up
    pre = c.open_at(e0 - 24 * H)
    ev["runup_24h"] = (R[i0][1] / pre - 1) if pre else None              # de la 24h inainte pana la intrare
    ev["mae72"] = max(r[2] for r in R[i0:i0 + 72]) / R[i0][1] - 1        # cea mai rea excursie (short) in 72h
    em = ema([r[4] for r in R]); above = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
    yr = YEAR(e0); pool = [i for i in range(201, len(R) - 170) if YEAR(R[i][0]) == yr and em[i - 1] is not None
                           and (R[i - 1][4] > em[i - 1]) == above and abs(R[i][0] - e0) > 14 * 86400000]
    rng = random.Random(f"AY-{up}"); ev["null"] = {nm: [] for nm in HZ}
    for _ in range(NNULL):
        for _try in range(5):
            if not pool: break
            i = pool[rng.randrange(len(pool))]
            x = c.event(R[i][0], R[i][0], -1, HZ)
            if x is None: continue
            for nm in HZ: ev["null"][nm].append(x["r" + nm] - x["cost"])
            break
    return ev


def events():
    uni = set(K.universe("A")) | set(K.universe("B"))
    args, miss = [], []
    for up, v in LIST.items():
        t0 = v["t_ms"]
        if not (START <= t0 <= LAST): continue
        sym = binance_symbol(up, uni)
        if sym is None: miss.append(up); continue
        args.append((up, sym, t0))
    from multiprocessing import Pool
    with Pool(4) as p: res = [r for r in p.map(job, args) if r]
    ev = [r for r in res if "skip" not in r]
    skips = {}
    for r in res:
        if "skip" in r: skips[r["skip"]] = skips.get(r["skip"], 0) + 1
    return ev, {"candidates_in_window": len(args) + len(miss), "no_binance_perp": len(miss), "skips": skips, "events": len(ev)}


def stage_mde():
    ev, info = events()
    m = K.mde(ev, list(HZ), ckey=K.day_key, m_lot=2, m_cum=M_CUM); m.update(info)
    m["years"] = {y: sum(1 for e in ev if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in ev})}
    json.dump(m, open(os.path.join(HERE, "mde.json"), "w"), indent=1); print(json.dumps(m, indent=1))


def stage_run():
    ev, info = events()
    out = {"info": info}
    for nm in HZ:
        net = [e["r" + nm] - e["cost"] for e in ev]; keys = [K.day_key(e) for e in ev]
        prim = K.cl(net, keys)
        nm_means = []
        for r in range(NNULL):
            v = [e["null"][nm][r] for e in ev if len(e["null"][nm]) > r]
            if v: nm_means.append(sum(v) / len(v))
        pr = [(e["r" + nm] - e["cost"] - K.mean(e["null"][nm]), K.day_key(e)) for e in ev if e["null"][nm]]
        yrs = {}
        for e, x in zip(ev, net): yrs.setdefault(YEAR(e["t"]), []).append(x)
        yok = [K.mean(v) for v in yrs.values() if len(v) >= 10]
        srt = sorted(net)
        out[nm] = {"primary": prim, "gross": K.mean([e["r" + nm] for e in ev]), "cost": K.mean([e["cost"] for e in ev]),
                   "nullB_mean": K.mean(nm_means), "nullB_p95": sorted(nm_means)[int(0.95 * len(nm_means))],
                   "nullB_pct": sum(1 for x in nm_means if x < prim["mean"]) / len(nm_means),
                   "paired_minus_nullB": K.cl([a for a, _ in pr], [b for _, b in pr]),
                   "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
                   "years_pos_share_n10": sum(1 for x in yok if x > 0) / len(yok) if yok else 0,
                   "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
                   "win": sum(1 for x in net if x > 0) / len(net)}
    ps = {nm: out[nm]["primary"]["p"] for nm in ("24", "72")}
    hl = K.stats2.holm(ps, 0.05, 2); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for nm in ("24", "72"):
        v = out[nm]
        c = {"holm_lot": bool(hl[nm]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["paired_minus_nullB"]["mean"] > 0 and v["paired_minus_nullB"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n10"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[nm]); v["verdict"] = c
    ru = [e["runup_24h"] for e in ev if e["runup_24h"] is not None]; mae = sorted(e["mae72"] for e in ev)
    out["desc"] = {"runup_24h_median": sorted(ru)[len(ru) // 2], "runup_24h_mean": K.mean(ru),
                   "mae72_median": mae[len(mae) // 2], "mae72_p90": mae[int(0.9 * len(mae))], "mae72_max": mae[-1],
                   "by_runup": {}}
    q = sorted(ru); med = q[len(q) // 2]
    for tag, f in (("runup_peste_mediana", lambda e: e["runup_24h"] is not None and e["runup_24h"] > med),
                   ("runup_sub_mediana", lambda e: e["runup_24h"] is not None and e["runup_24h"] <= med)):
        s = [e for e in ev if f(e)]
        out["desc"]["by_runup"][tag] = K.cl([e["r72"] - e["cost"] for e in s], [K.day_key(e) for e in s])
    json.dump(out, open(os.path.join(HERE, "results_lotAY.json"), "w"), indent=1)
    print(json.dumps(info))
    for nm in HZ:
        v = out[nm]; p = v["primary"]; q2 = v["paired_minus_nullB"]
        print(nm + "h n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]), "brut %.4f cost %.4f" % (v["gross"], v["cost"]),
              "| nullB %.4f pct %.2f | dif %.4f p=%.3g" % (v["nullB_mean"], v["nullB_pct"], q2["mean"], q2["p"]),
              "| median %.4f castig %.0f%% fara top5 %.4f" % (v["median"], 100 * v["win"], v["mean_without_top5pct"]))
        print("   ani", {y: (a[0], round(a[1], 4)) for y, a in v["years"].items()}, "VERDICT", v.get("verdict"))
    print("desc", json.dumps(out["desc"], default=lambda o: round(o, 4) if isinstance(o, float) else o))


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
