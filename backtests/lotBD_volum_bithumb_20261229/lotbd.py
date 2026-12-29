"""Lot BD (2026-12-29): CONFIRMAREA lotului BC pe Bithumb (ziua 15:00-15:00 UTC). Reguli: preinregistrare-lotBD.md.
Copie a lotbc.py; difera sursa (Bithumb), fereastra zilei (decalaj OFF = 15h) si doar orizontul 72h decide.
v(i,D) = log(valoare tranzactionata Upbit KRW in ziua D / volum quote perpetua Binance in ziua D, USDT).
y(i,D) = v(i,D) - mediana_j v(j,D) (scoate cursul KRW/USD si activitatea coreeana generala).
z(i,D) = (y(i,D) - media y pe 30 de zile anterioare) / abaterea lor standard (>= 20 de zile valide).
Verificare ca e aceeasi moneda: prima de pret fata de mediana zilei, medie pe 30 de zile in +-20% (ca la AZ).
Eveniment: z >= ZT -> SHORT; H1 = iesire 24h, H2 = iesire 72h (aceleasi evenimente), intrare la D+1 01:00 UTC. Bani: % din notional, net (evkit). Null B: zile aleatorii din aceeasi moneda si an, de
aceeasi parte a EMA200 1h, aceeasi ora de intrare si acelasi sens. Null C: zile din aceeasi moneda cu |z|<1 si
randament Binance in ziua D apropiat de al evenimentului (scoate efectul "moneda tocmai a pompat")."""
import json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotBC_volum_coreean_20261229"))  # pentru evenimentele BC (noi vs vazute)
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"24": 24 * H, "72": 72 * H}
ZT = float(os.environ.get("BD_ZT", "2.5")); NNULL = 100; NCTL = 20; COOL = 3; M_CUM = 167
MIN_KRW = float(os.environ.get("BD_MINKRW", "1e9")); WIN = 30; MINW = 20; SAME_ASSET = math.log(1.2); MIN_COINS = 10
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000)
LAST = K.END_MS - 5 * DAY
UPDIR = os.path.join(K.data.CACHE, "bithumb"); OFF = 15 * H
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def pairs():
    u = json.load(open(os.path.join(K.HERE, "universe.json"), encoding="utf-8"))
    out = {}
    for r in u["A"] + u["B_seif"]:
        sym = r["symbol"] if isinstance(r, dict) else r
        scale = 1e6 if sym.startswith("1000000") else 1e3 if sym.startswith("1000") else 1.0
        base = r["base"] if isinstance(r, dict) else sym[:-4][{1e6: 7, 1e3: 4, 1.0: 0}[scale]:]
        if os.path.exists(os.path.join(UPDIR, f"days_{base}.json")) and base not in out:
            out[base] = (sym, scale)
    return out


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def premium(arg):
    base, sym, scale = arg
    try:
        c = K.Coin(sym)
    except Exception:
        return base, {}
    up = json.load(open(os.path.join(UPDIR, f"days_{base}.json")))
    p = {}
    bv = {}
    for r in c.rows:
        k = (r[0] - OFF) // DAY * DAY + OFF; bv[k] = bv.get(k, 0.0) + r[5]
    for t, o, h, l, cl, krw in up:
        if not (START - 40 * DAY <= t <= LAST) or krw < MIN_KRW or cl <= 0: continue
        b = c.open_at(t + DAY)
        if b and bv.get(t, 0) > 0: p[t] = (math.log(cl / b) + math.log(scale), math.log(krw / bv[t]))
    return base, p


def job(arg):
    base, sym, x = arg
    c = K.Coin(sym); R = c.rows
    em = ema([r[4] for r in R])
    days = sorted(x); ev, zs = [], {}
    for k, D in enumerate(days):
        prev = [x[d] for d in days[max(0, k - 60):k] if D - WIN * DAY <= d < D]
        if len(prev) < MINW: continue
        if abs(sum(q[0] for q in prev) / len(prev)) > SAME_ASSET: continue     # aceeasi moneda (prima de pret)
        ys = [q[1] for q in prev]; m = sum(ys) / len(ys); sd = math.sqrt(sum((v - m) ** 2 for v in ys) / (len(ys) - 1))
        if sd <= 0: continue
        zs[D] = (x[D][1] - m) / sd
    # randamentul Binance in ziua D (pentru null C) si bara de intrare
    ret = {}
    for D in zs:
        a, b = c.open_at(D), c.open_at(D + DAY)
        if a and b: ret[D] = b / a - 1
    last = {1: -10 ** 15, -1: -10 ** 15}
    for D in sorted(zs):
        z = zs[D]
        if D < START or D not in ret: continue
        d = -1 if z >= ZT else 0
        if d == 0 or D - last[d] < COOL * DAY: continue
        e0 = D + DAY + H
        e = c.event(D + DAY, e0, d, HZ)
        if e is None: continue
        last[d] = D
        e.update({"base": base, "z": z, "prem": x[D][0], "vshare": x[D][1], "ret_D": ret[D]})
        i0 = c.idx[e0]; above = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
        rng = random.Random(f"BD-{base}-{D}")
        yr = YEAR(D)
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
            if len(e["nullC"]["24"]) >= NCTL: break
        ev.append(e)
    return ev, len(zs)


def events():
    from multiprocessing import Pool
    pr = pairs()
    with Pool(4) as pool:
        P = dict(pool.map(premium, [(b, s, sc) for b, (s, sc) in pr.items()]))
    byday = {}
    for b, p in P.items():
        for t, v in p.items(): byday.setdefault(t, []).append(v)
    med = {t: (sorted(q[0] for q in v)[len(v) // 2], sorted(q[1] for q in v)[len(v) // 2])
           for t, v in byday.items() if len(v) >= MIN_COINS}
    X = {b: {t: (v[0] - med[t][0], v[1] - med[t][1]) for t, v in p.items() if t in med} for b, p in P.items()}
    args = [(b, pr[b][0], X[b]) for b in X if len(X[b]) > MINW + 5]
    with Pool(4) as pool:
        res = pool.map(job, args)
    ev = [e for r, _ in res for e in r]
    info = {"pairs": len(pr), "coins_with_x": len(args), "coin_days_with_z": sum(n for _, n in res),
            "days_with_median": len(med), "ZT": ZT, "events": len(ev)}
    return ev, info


def stage_mde():
    ev, info = events()
    out = {"info": info}
    out["SHORT"] = K.mde(ev, list(HZ), ckey=K.day_key, m_lot=2, m_cum=M_CUM)
    out["SHORT"]["years"] = {y: sum(1 for e in ev if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in ev})}
    json.dump(out, open(os.path.join(HERE, f"mde_BD_ZT{ZT:g}_V{MIN_KRW:g}.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run():
    ev, info = events()
    out = {"info": info}; ps = {}
    for tag, d in (("SHORT", -1),):
        s = [e for e in ev if e["dir"] == d]; o = {}
        for nm in HZ:
            net = [e["r" + nm] - e["cost"] for e in s]; keys = [K.day_key(e) for e in s]
            prim = K.cl(net, keys)
            mB = []
            for r in range(NNULL):
                v = [e["nullB"][nm][r] for e in s if len(e["nullB"][nm]) > r]
                if v: mB.append(sum(v) / len(v))
            pB = [(e["r" + nm] - e["cost"] - K.mean(e["nullB"][nm]), K.day_key(e)) for e in s if e["nullB"][nm]]
            pC = [(e["r" + nm] - e["cost"] - K.mean(e["nullC"][nm]), K.day_key(e)) for e in s if e["nullC"][nm]]
            yrs = {}
            for e, v in zip(s, net): yrs.setdefault(YEAR(e["t"]), []).append(v)
            yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]
            srt = sorted(net)
            o[nm] = {"primary": prim, "gross": K.mean([e["r" + nm] for e in s]), "cost": K.mean([e["cost"] for e in s]),
                     "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB),
                     "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
                     "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None,
                     "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
                     "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
                     "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
                     "win": sum(1 for v in net if v > 0) / len(net)}
        out[tag] = o
    v = out["SHORT"]["72"]
    c = {"medie_p05": v["primary"]["mean"] > 0 and v["primary"]["p"] < 0.05,
         "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
         "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
         "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
    c["CONFIRMAT"] = all(c.values()); out["verdict_C1"] = c
    # evenimente noi: fara eveniment BC (Upbit) pe aceeasi moneda in +-3 zile
    import lotbc
    bc, _ = lotbc.events(); seen = {}
    for e in bc: seen.setdefault(e["base"], []).append(e["t"])
    new = [e for e in ev if not any(abs(e["t"] - t) <= 3 * DAY + 15 * H for t in seen.get(e["base"], []))]
    out["new_events_72"] = K.cl([e["r72"] - e["cost"] for e in new], [K.day_key(e) for e in new]) if len(new) > 20 else {"n": len(new)}
    out["overlap"] = {"bd_events": len(ev), "new": len(new), "bc_events": len(bc)}
    json.dump(out, open(os.path.join(HERE, f"results_lotBD_ZT{ZT:g}_V{MIN_KRW:g}.json"), "w"), indent=1)
    print(json.dumps(info))
    for tag in ("SHORT",):
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f" % (v["gross"], v["cost"]),
                  "| -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g" % (b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"]),
                  "| med %.4f castig %.0f%% fara top5 %.4f" % (v["median"], 100 * v["win"], v["mean_without_top5pct"]))
            print("    ani", {y: (a[0], round(a[1], 4)) for y, a in v["years"].items()})
    print("C1 (72h) VERDICT", out["verdict_C1"]); print("overlap", out["overlap"]); print("noi 72h", out["new_events_72"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
