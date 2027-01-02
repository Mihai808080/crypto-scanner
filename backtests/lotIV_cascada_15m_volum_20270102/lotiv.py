"""Lot IV (2027-01-02): revenire dupa cascada de lichidari pe bare de 15 minute, cu filtru de volum. Reguli: preinregistrare-lotIV.md.
Date: bare 5m + open interest la 5 minute (arhiva publica Binance, cache-ul lotului S: k5_/o5_), jumatatea A (320 de perpetue).
Bara 15m [ts, ts+15m) (ts multiplu de 15 min, 3 bare 5m complete): r = close/open - 1; dO = OI(ts+15m)/OI(ts) - 1 (OI in monede);
v = volumul in $ al celor 3 bare. Pragurile zilei D = cuantilele barelor din [D-30z, D) (>= 2000 de bare), fara ziua D.
JOS (cascada de vanzare): r <= q01(r), dO <= q05(dO), v >= q95(v)  -> H1 LONG (revenire).
SUS (short squeeze):       r >= q99(r), dO <= q05(dO), v >= q95(v)  -> H2 SHORT (revenire).
Intrare la open-ul barei 5m de la ts+20m (o bara de siguranta pentru publicarea OI, ca in S); iesiri la 1h, 4h (PRIMAR), 24h.
Pauza 4h pe moneda si ipoteza de la intrare. Lichiditate >= $10 mil; costuri evkit; funding real.
Null B: bare 15m din acelasi an, aceeasi parte a EMA200 pe 15m, la > 3 zile. Null C: bare cu OI normal (q30 <= dO <= q70 ale zilei)
si randament 15m apropiat (banda max(0,25%, 25% din |r|)), la > 1 zi."""
import bisect, glob, gzip, json, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
K = S.K; H, DAY = S.H, S.DAY; M5, M15 = 300000, 900000
M_LOT, M_CUM = 2, 600
S.HZ = {"1": H, "4": 4 * H, "24": 24 * H}; S.PRIMS = {"H1": "4", "H2": "4"}; S.PRIM = "4"
START = S.ms("2022-01-01"); LAST = K.END_MS - 2 * DAY
CD = K.data.CACHE; OUT = os.path.join(CD, "lotIV"); os.makedirs(OUT, exist_ok=True)
ld = lambda p: json.load(gzip.open(p, "rt"))


def bars(sym):
    k5 = ld(os.path.join(CD, f"k5_{sym}.json.gz")); o5 = {r[0]: r[1] for r in ld(os.path.join(CD, f"o5_{sym}.json.gz")) if r[1]}
    ki = {r[0]: r for r in k5}; b = []
    for r in k5:
        t = r[0]
        if t % M15: continue
        a2, a3 = ki.get(t + M5), ki.get(t + 2 * M5); o0, o1 = o5.get(t), o5.get(t + M15)
        if not a2 or not a3 or not o0 or not o1 or r[1] <= 0: continue
        b.append((t, a3[4] / r[1] - 1, o1 / o0 - 1, r[5] + a2[5] + a3[5], a3[4]))
    op = {r[0]: r[1] for r in k5}
    return b, op, k5, o5


def thresholds(b):
    """pentru fiecare zi D: cuantilele din [D-30z, D)."""
    ts = np.array([x[0] for x in b]); R = np.array([x[1] for x in b]); O = np.array([x[2] for x in b]); V = np.array([x[3] for x in b])
    th = {}
    for D in sorted({t // DAY * DAY for t in ts}):
        i, j = np.searchsorted(ts, D - 30 * DAY), np.searchsorted(ts, D)
        if j - i < 2000: continue
        r, o, v = R[i:j], O[i:j], V[i:j]
        th[D] = (np.quantile(r, 0.01), np.quantile(r, 0.99), np.quantile(o, 0.05), np.quantile(v, 0.95), np.quantile(o, 0.30), np.quantile(o, 0.70))
    return th


def classify(b, th):
    ev = {"H1": [], "H2": []}; norm = []
    for (t, r, o, v, c) in b:
        q = th.get(t // DAY * DAY)
        if q is None: continue
        if q[4] <= o <= q[5]: norm.append((r, t))
        if o <= q[2] and v >= q[3]:
            if r <= q[0] and r < 0: ev["H1"].append((t, r))
            elif r >= q[1] and r > 0: ev["H2"].append((t, r))
    return ev, sorted(norm)


def one_event(c, op, t, d):
    e0 = t + M15 + M5; p0 = op.get(e0); liq = c.liq(e0)
    if p0 is None or liq is None or liq < K.MIN_LIQ: return None
    e = {"symbol": c.sym, "t": t, "e0": e0, "dir": d, "liq": liq, "cost": 2 * K.FEE + 2 * K.slip_for(liq)}
    for nm, h in S.HZ.items():
        p1 = op.get(e0 + h)
        if p1 is None: return None
        u = p1 / p0 - 1; f = c.fund_long(e0, e0 + h); e["u" + nm], e["f" + nm], e["r" + nm] = u, f, d * (u + f)
    return e


def build(sym, nulls):
    b, op, k5, o5 = bars(sym)
    if len(b) < 5000: return {"H1": [], "H2": []}
    th = thresholds(b); raw, norm = classify(b, th); nk = [x[0] for x in norm]
    c = K.Coin(sym)
    closes = [x[4] for x in b]; em = S.ema(closes); bi = {x[0]: i for i, x in enumerate(b)}
    side = lambda t: (closes[bi[t]] > em[bi[t]]) if em[bi[t]] is not None else None
    pools = {}
    if nulls:
        for x in b:
            s_ = side(x[0])
            if s_ is not None: pools.setdefault((S.YEAR(x[0]), s_), []).append(x[0])
    out = {}
    for h, d in (("H1", 1), ("H2", -1)):
        lst, busy = [], -1
        for t, r in raw[h]:
            if not (START <= t <= LAST) or t + M15 + M5 < busy: continue
            e = one_event(c, op, t, d)
            if e is None: continue
            busy = e["e0"] + 4 * H; e["ret15"] = r; e["s"] = r
            if nulls:
                rng = random.Random(f"IV-{h}-{sym}-{t}"); sd = side(t); pool = pools.get((S.YEAR(t), sd), [])
                e["nullB"] = {nm: [] for nm in S.HZ}; tries = 0
                while pool and len(e["nullB"]["4"]) < S.NNULL and tries < 4 * S.NNULL:
                    tries += 1; u = pool[rng.randrange(len(pool))]
                    if abs(u - t) <= 3 * DAY: continue
                    y = one_event(c, op, u, d)
                    if y:
                        for nm in S.HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
                band = max(0.0025, 0.25 * abs(r)); a, z = bisect.bisect_left(nk, r - band), bisect.bisect_right(nk, r + band)
                cand = [norm[k][1] for k in range(a, z) if abs(norm[k][1] - t) > DAY]; rng.shuffle(cand)
                e["nullC"] = {nm: [] for nm in S.HZ}
                for u in cand[:2 * S.NCTL]:
                    y = one_event(c, op, u, d)
                    if y:
                        for nm in S.HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
                    if len(e["nullC"]["4"]) >= S.NCTL: break
            lst.append(e)
        out[h] = lst
    if not nulls:   # conditiile lotului S (5m) si J (1h), pentru suprapunere
        ks = sorted(k5, key=lambda r: r[0]); absr = [abs(r[4] / r[1] - 1) if r[1] > 0 else 0.0 for r in ks]
        sbar = []
        for i in range(288, len(ks)):
            r = ks[i]; t = r[0]
            if ks[i - 288][0] != t - 288 * M5: continue
            o0, o1 = o5.get(t), o5.get(t + M5)
            if not o0 or not o1 or o1 / o0 - 1 > -0.015: continue
            sig = sorted(absr[i - 288:i])[144]; ret = r[4] / r[1] - 1
            if sig > 0 and abs(ret) >= 8 * sig: sbar.append((t, 1 if ret < 0 else -1))
        hr = [r for r in c.rows if r[0] >= ks[0][0]]; habs = [abs(r[4] / r[1] - 1) if r[1] > 0 else 0.0 for r in hr]; jbar = []
        for i in range(168, len(hr)):
            r = hr[i]; o0, o1 = o5.get(r[0]), o5.get(r[0] + H)
            if not o0 or not o1 or o1 / o0 - 1 > -0.03: continue
            sig = sorted(habs[i - 168:i])[84]; ret = r[4] / r[1] - 1
            if sig > 0 and abs(ret) >= 4 * sig: jbar.append((r[0], 1 if ret < 0 else -1))
        for h in out:
            for e in out[h]:
                t = e["t"]
                e["ovS"] = any(t - 45 * 60000 <= u < t + M15 and dd == e["dir"] for u, dd in sbar[bisect.bisect_left(sbar, (t - 45 * 60000, -9)):bisect.bisect_left(sbar, (t + M15, -9))])
                e["ovJ"] = any(t - H <= u <= t and dd == e["dir"] for u, dd in jbar[bisect.bisect_left(jbar, (t - H, -9)):bisect.bisect_right(jbar, (t, 9))])
    return out


def pooled(nulls):
    p = os.path.join(OUT, f"events_{'run' if nulls else 'mde'}.json.gz")
    if os.path.exists(p): return ld(p)
    allv = {"H1": [], "H2": []}
    for i, s in enumerate(K.universe("A")):
        if not os.path.exists(os.path.join(CD, f"o5_{s}.json.gz")) or not os.path.exists(os.path.join(CD, f"k5_{s}.json.gz")): continue
        r = build(s, nulls)
        for h in allv: allv[h] += r[h]
        if i % 20 == 0: print(i, s, {h: len(v) for h, v in allv.items()}, flush=True)
    for h in allv: allv[h].sort(key=lambda e: e["t"])
    with gzip.open(p + ".tmp", "wt") as f: json.dump(allv, f)
    os.replace(p + ".tmp", p); return allv


def hyps(nulls):
    A = pooled(nulls)
    return {h: (lambda h=h: (A[h], {"events": len(A[h]), "monede": len({e["symbol"] for e in A[h]})})) for h in ("H1", "H2")}


if __name__ == "__main__":
    st = sys.argv[1]
    if st == "dup":
        A = pooled(False); out = {}
        for h, v in A.items():
            out[h] = {"n": len(v), "suprapunere_S": sum(e["ovS"] for e in v) / len(v), "suprapunere_J": sum(e["ovJ"] for e in v) / len(v),
                      "oricare": sum(e["ovS"] or e["ovJ"] for e in v) / len(v)}
        json.dump(out, open(os.path.join(HERE, "dup_IV.json"), "w"), indent=1); print(out)
    elif st == "mde":
        S.NNULL = 0; S.NCTL = 0; S.stage_mde(hyps(False), M_LOT, M_CUM, os.path.join(HERE, "mde_IV.json"))
    else:
        S.stage_run(hyps(True), tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIV.json"))
