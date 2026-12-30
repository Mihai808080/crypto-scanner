"""Lot CX (2026-12-31): Ichimoku Kinko Hyo pe 4h, regula clasica publica (9/26/52, deplasare 26). Reguli: preinregistrare-lotCX.md.
H1 long-only: intrare la open-ul barei urmatoare dupa o inchidere peste nor (max(Senkou A, Senkou B) deplasate 26),
cu Tenkan > Kijun si inchidere peste inchiderea de acum 26 de bare (Chikou); iesire la open-ul urmator dupa inchidere sub Kijun.
H2 (decisiva): diferenta pereche zilnica fata de filtrul EMA200 pe 4h (intrare peste EMA200, iesire sub).
H3: long + short (oglinda: sub nor, Tenkan < Kijun, sub inchiderea de acum 26; iesire peste Kijun).
Bani = % din notional per tranzactie (risc alocat = notionalul, fara stop), net de cost si funding."""
import json, math, os, random, sys
from math import comb
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY
START, LAST = 1583020800000, K.END_MS - 2 * DAY   # 2020-03-01
TK, KJ, SB, SH, WARM = 9, 26, 52, 26, 300
STEP = 4 * 3600000
NNULL = 50
M_LOT, M_CUM = 3, 280
GATE_T, GATE_D = 0.02, 0.0003       # MDE per tranzactie (H1/H3) si per zi-moneda (H2)
YEAR = lambda t: 1970 + int(t // (365.2425 * DAY))


def daily(rows):
    """bare 4h aliniate la 00/04/.../20 UTC, doar complete: [ts, o, h, l, c] (numele pastrat din lotul CR)."""
    out, cur = [], []
    for r in rows:
        if r[0] % STEP == 0: cur = [r]
        elif cur and r[0] - cur[-1][0] == H: cur.append(r)
        else: cur = []
        if len(cur) == 4:
            out.append([cur[0][0], cur[0][1], max(x[2] for x in cur), min(x[3] for x in cur), cur[-1][4]]); cur = []
    return out


def ichimoku(D):
    """Tenkan, Kijun si norul vizibil la bara i (Senkou A/B calculate la i-26)."""
    n = len(D); hi = [r[2] for r in D]; lo = [r[3] for r in D]
    mid = lambda i, p: (max(hi[i - p + 1:i + 1]) + min(lo[i - p + 1:i + 1])) / 2 if i >= p - 1 else None
    tk = [mid(i, TK) for i in range(n)]; kj = [mid(i, KJ) for i in range(n)]
    sa = [(tk[i] + kj[i]) / 2 if tk[i] is not None and kj[i] is not None else None for i in range(n)]
    sb = [mid(i, SB) for i in range(n)]
    top = [None] * n; bot = [None] * n
    for i in range(SH, n):
        a, b = sa[i - SH], sb[i - SH]
        if a is not None and b is not None: top[i], bot[i] = max(a, b), min(a, b)
    return tk, kj, top, bot


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def trades(c, D, cond_in, cond_out, d):
    """cond_in(i)/cond_out(i): conditie la inchiderea zilei i; intrare/iesire la open-ul zilei i+1. Intoarce tranzactii."""
    out, i, n = [], WARM, len(D)
    while i < n - 1:
        if D[i + 1][0] < START or not cond_in(i): i += 1; continue
        e = i + 1; t0 = D[e][0]
        if t0 > LAST: break
        liq = c.liq(t0)
        if liq is None or liq < K.MIN_LIQ: i += 1; continue
        j = e
        while j < n - 1 and not cond_out(j): j += 1
        if not cond_out(j) or j + 1 > n - 1: x = n - 1  # deschisa la final (sau iesire pe ultima bara): inchisa la ultimul open (marcata)
        else: x = j + 1
        if D[x][0] - D[e][0] != (x - e) * STEP: i = x; continue  # gol in date
        u = D[x][1] / D[e][1] - 1; f = c.fund_long(D[e][0], D[x][0])
        cost = 2 * K.FEE + 2 * K.slip_for(liq)
        out.append({"sym": c.sym, "t": t0, "e": e, "x": x, "d": d, "days": x - e, "u": u, "f": f, "cost": cost,
                    "net": d * (u + f) - cost, "open_end": x == n - 1 and not (cond_out(j) and j + 1 == n - 1)})
        i = x
    return out


def daily_pnl(c, D, tr):
    """P&L zilnic open->open al pozitiei (net de cost in zilele de intrare/iesire si de funding)."""
    p = {}
    for t in tr:
        for k in range(t["e"], t["x"]):
            r = t["d"] * (D[k + 1][1] / D[k][1] - 1 + c.fund_long(D[k][0], D[k + 1][0]))
            dk = D[k][0] // DAY * DAY; p[dk] = p.get(dk, 0.0) + r
        de = D[t["e"]][0] // DAY * DAY; p[de] = p.get(de, 0.0) - t["cost"]  # ambele picioare ale costului in ziua intrarii
    return p


def null_b(c, D, em, tr, tag):
    """NNULL intrari aleatoare: aceeasi moneda, acelasi an, aceeasi parte a EMA200, aceeasi directie si aceeasi durata."""
    rng = random.Random(tag); yr = YEAR(tr["t"]); side = D[tr["e"] - 1][4] > (em[tr["e"] - 1] or 0)
    pool = [k for k in range(WARM + 1, len(D) - tr["days"] - 1) if YEAR(D[k][0]) == yr and em[k - 1] is not None
            and (D[k - 1][4] > em[k - 1]) == side and abs(k - tr["e"]) > 84 and D[k + tr["days"]][0] - D[k][0] == tr["days"] * STEP]
    out = []
    for _ in range(NNULL if pool else 0):
        k = pool[rng.randrange(len(pool))]; liq = c.liq(D[k][0])
        if liq is None or liq < K.MIN_LIQ: continue
        u = D[k + tr["days"]][1] / D[k][1] - 1; f = c.fund_long(D[k][0], D[k + tr["days"]][0])
        out.append(tr["d"] * (u + f) - 2 * K.FEE - 2 * K.slip_for(liq))
    return out


def job(sym):
    c = K.Coin(sym); D = daily(c.rows)
    res = {"sym": sym, "H1": [], "E": [], "H3": [], "pG": {}, "pE": {}}
    if len(D) < WARM + 30: return res
    tk, kj, top, bot = ichimoku(D); cl = [r[4] for r in D]; em = ema(cl)
    ok = lambda i: top[i] is not None and tk[i] is not None and i >= SH
    G = trades(c, D, lambda i: ok(i) and cl[i] > top[i] and tk[i] > kj[i] and cl[i] > cl[i - SH], lambda i: kj[i] is not None and cl[i] < kj[i], +1)
    E = trades(c, D, lambda i: em[i] is not None and cl[i] > em[i], lambda i: em[i] is not None and cl[i] < em[i], +1)
    S = trades(c, D, lambda i: ok(i) and cl[i] < bot[i] and tk[i] < kj[i] and cl[i] < cl[i - SH], lambda i: kj[i] is not None and cl[i] > kj[i], -1)
    for t in G + S: t["nB"] = null_b(c, D, em, t, f"CX-{sym}-{t['d']}-{t['e']}")
    res.update(H1=G, E=E, H3=G + S, pG=daily_pnl(c, D, G), pE=daily_pnl(c, D, E))
    # zilele active ale monedei (dupa incalzire si lichide) - pentru perechea zilnica, zilele fara pozitie = 0
    res["days"] = sorted({D[k][0] // DAY * DAY for k in range(WARM + 1, len(D) - 1) if START <= D[k][0] <= LAST})
    return res


def collect(half):
    p = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCX", f"res_{half}.json")
    if os.path.exists(p): return json.load(open(p))
    from multiprocessing import Pool
    with Pool(4) as pool: R = pool.map(job, K.universe(half))
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(R, open(p, "w")); return R


def pairs(R):
    """diferenta zilnica G - E pe zi-moneda, doar zilele in care macar o strategie are pozitie (in rest 0 - 0)."""
    vals, keys = [], []
    for r in R:
        pg, pe = {int(k): v for k, v in r["pG"].items()}, {int(k): v for k, v in r["pE"].items()}
        for t in r.get("days", []):
            if t in pg or t in pe: vals.append(pg.get(t, 0.0) - pe.get(t, 0.0)); keys.append(t // DAY)
    return vals, keys


def mde_of(vals, keys, m):
    from statistics import NormalDist
    n = len(vals)
    if n < 30: return None
    z = NormalDist().inv_cdf(1 - 0.05 / m / 2) + NormalDist().inv_cdf(0.8)
    return z * math.sqrt(sum(v * v for v in vals) / n) * math.sqrt(3.0 / n)


def trade_summary(T):
    net = [t["net"] for t in T]; keys = [t["t"] // DAY for t in T]; prim = K.cl(net, keys)
    mB = [K.mean([t["nB"][r] for t in T if len(t["nB"]) > r]) for r in range(NNULL)]
    pB = [(t["net"] - K.mean(t["nB"]), t["t"] // DAY) for t in T if t["nB"]]
    yrs = {}
    for t in T: yrs.setdefault(YEAR(t["t"]), []).append(t["net"])
    srt = sorted(net); yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]
    return {"n": len(T), "primary": prim, "gross": K.mean([t["d"] * t["u"] for t in T]), "fund": K.mean([t["d"] * t["f"] for t in T]),
            "cost": K.mean([t["cost"] for t in T]), "days_med": sorted(t["days"] for t in T)[len(T) // 2],
            "nullB_pct": sum(1 for v in mB if v is not None and v < prim["mean"]) / max(1, sum(1 for v in mB if v is not None)),
            "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]) if pB else None,
            "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())}, "years_pos_share": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
            "without_top5": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2], "win": sum(1 for v in net if v > 0) / len(net),
            "open_end": sum(1 for t in T if t["open_end"])}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["check"]:
        c = K.Coin("BTCUSDT"); D = daily(c.rows); tk, kj, top, bot = ichimoku(D)
        from datetime import datetime, timezone
        for k in (len(D) - 400, len(D) - 200, len(D) - 1):
            print(datetime.fromtimestamp(D[k][0] / 1000, timezone.utc), "close %.0f tenkan %.0f kijun %.0f nor %.0f-%.0f" % (D[k][4], tk[k], kj[k], bot[k], top[k]))
    elif a == ["mde"]:
        out = {}
        for half in ("A", "B"):
            R = collect(half); o = {}
            for h in ("H1", "H3"):
                T = [t for r in R for t in r[h]]
                o[h] = {"n": len(T), "coins": sum(1 for r in R if r[h]), "sigma": math.sqrt(sum((t["u"] + t["f"]) ** 2 for t in T) / len(T)),
                        "mde": mde_of([t["d"] * (t["u"] + t["f"]) for t in T], [t["t"] // DAY for t in T], M_LOT)}
                o[h]["ruleaza"] = o[h]["mde"] is not None and o[h]["mde"] <= GATE_T
            v, k = pairs(R); m = mde_of(v, k, M_LOT)
            o["H2"] = {"n_coin_days": len(v), "days": len(set(k)), "sigma": math.sqrt(sum(x * x for x in v) / len(v)), "mde": m, "ruleaza": m is not None and m <= GATE_D}
            out[half] = o; print(half, json.dumps(o, indent=1))
        json.dump(out, open(os.path.join(HERE, "mde_CX.json"), "w"), indent=1)
    elif a == ["run"]:
        md = json.load(open(os.path.join(HERE, "mde_CX.json"))); out = {}
        for half in ("A", "B"):
            R = collect(half); o = {}
            for h in ("H1", "H3"):
                if md[half][h]["ruleaza"]: o[h] = trade_summary([t for r in R for t in r[h]])
            o["EMA200_trades"] = trade_summary([dict(t, nB=[]) for r in R for t in r["E"]]) if any(r["E"] for r in R) else None
            if md[half]["H2"]["ruleaza"]:
                v, k = pairs(R); o["H2"] = {"pair_daily": K.cl(v, k), "n": len(v)}
                yrs = {}
                for x, kk in zip(v, k): yrs.setdefault(YEAR(kk * DAY), []).append(x)
                o["H2"]["years"] = {y: [len(q), K.mean(q)] for y, q in sorted(yrs.items())}
            out[half] = o
        ps = {h: out["A"][h]["primary"]["p"] if h != "H2" else out["A"]["H2"]["pair_daily"]["p"] for h in ("H1", "H2", "H3") if h in out["A"]}
        hl, hc = K.stats2.holm(ps, 0.05, M_LOT), K.stats2.holm(ps, 0.05, M_CUM)
        out["holm_lot_A"] = {h: bool(v) for h, v in hl.items()}; out["holm_cum_A"] = {h: bool(v) for h, v in hc.items()}
        json.dump(out, open(os.path.join(HERE, "results_lotCX.json"), "w"), indent=1)
        print(json.dumps({h: {k: (v[k] if k != "years" else v[k]) for k in v} for h, v in out.items()}, indent=1, default=str)[:20000])
