"""Lot CY (2026-12-31): squeeze de volatilitate pe 4h (Bollinger 20/2 in interiorul Keltner 20/1,5, varianta publica
LazyBear/TTM) -> spargere a canalului de 20 de bare -> intrare in directia spargerii. Reguli: preinregistrare-lotCY.md.
Executie ca B2 din registru: intrare la open-ul barei urmatoare, stop 1,5 x ATR14, iesire la open-ul de dupa prima inchidere
inapoi dincolo de SMA20 sau dupa 30 de bare; R = bani pe riscul alocat (o singura intrare), net de cost si funding.
Null B: intrari aleatoare (acelasi an, aceeasi parte a EMA200, acelasi sens, acelasi stop %).
Null C: spargeri ale canalului de 20 de bare FARA squeeze in ultimele 10 bare, acelasi sens, aceeasi executie."""
import gzip, json, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY; STEP = 4 * H
C = os.path.join(REPO, "backtests", "perp_univ", ".cache")
START, LAST = int(1583020800000), K.END_MS - 8 * DAY      # 2020-03-01
N, BBK, KCK, SM, TS, CTLW = 20, 2.0, 1.5, 1.5, 30, 10
RMIN, RMAX, NB, NC = 0.003, 0.10, 10, 10
M_LOT, M_CUM, GATE_R = 2, 280, 0.10
HYPS = {"H1": +1, "H2": -1}
YEAR = lambda t: 1970 + int(t // (365.2425 * DAY))


def bars4(rows):
    out, cur = [], []
    for r in rows:
        if r[0] % STEP == 0: cur = [r]
        elif cur and r[0] - cur[-1][0] == H: cur.append(r)
        else: cur = []
        if len(cur) == 4:
            out.append([cur[0][0], cur[0][1], max(x[2] for x in cur), min(x[3] for x in cur), cur[-1][4]]); cur = []
    return np.array(out, dtype=float) if out else np.zeros((0, 5))


def ema(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n: return out
    a = 2 / (n + 1); e = x[:n].mean(); out[n - 1] = e
    for i in range(n, len(x)): e = a * x[i] + (1 - a) * e; out[i] = e
    return out


def roll_mean(x, n):
    out = np.full(len(x), np.nan); cs = np.cumsum(np.insert(x, 0, 0.0))
    out[n - 1:] = (cs[n:] - cs[:-n]) / n
    return out


def indicators(B):
    h, l, c = B[:, 2], B[:, 3], B[:, 4]
    sma = roll_mean(c, N); sd = np.sqrt(np.maximum(roll_mean(c * c, N) - sma * sma, 0))
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1)))); tr[0] = h[0] - l[0]
    rng = roll_mean(tr, N)
    sq = (sma - BBK * sd > sma - KCK * rng) & (sma + BBK * sd < sma + KCK * rng)
    atr = np.full(len(c), np.nan)
    if len(c) > 14:
        a = tr[:14].mean(); atr[13] = a
        for i in range(14, len(c)): a = (a * 13 + tr[i]) / 14; atr[i] = a
    hh = np.full(len(c), np.nan); ll = np.full(len(c), np.nan)
    for i in range(N, len(c)): hh[i] = h[i - N:i].max(); ll[i] = l[i - N:i].min()
    return {"sma": sma, "sq": sq & ~np.isnan(sma) & ~np.isnan(rng), "atr": atr, "hh": hh, "ll": ll, "ema": ema(c, 200)}


class Sim:
    def __init__(self, coin, B, ind):
        self.c, self.B, self.ind = coin, B, ind
        self.t, self.o, self.h, self.l, self.cl = B[:, 0], B[:, 1], B[:, 2], B[:, 3], B[:, 4]

    def trade(self, e, d, stop):
        n = len(self.o)
        if e < 1 or e + TS >= n: return None
        if self.t[e + TS] - self.t[e] != TS * STEP: return None
        en = self.o[e]; risk = abs(en - stop)
        if not (RMIN <= risk / en <= RMAX) or (d > 0 and stop >= en) or (d < 0 and stop <= en): return None
        liq = self.c.liq(int(self.t[e]))
        if liq is None or liq < K.MIN_LIQ: return None
        sma = self.ind["sma"]; xi, px, t_exit = None, None, None
        for k in range(e, e + TS):
            if (d > 0 and self.l[k] <= stop) or (d < 0 and self.h[k] >= stop):
                g = (d > 0 and self.o[k] < stop) or (d < 0 and self.o[k] > stop)
                xi, px, t_exit = k, (self.o[k] if g else stop), int(self.t[k]) + STEP; break
            if not np.isnan(sma[k]) and ((d > 0 and self.cl[k] < sma[k]) or (d < 0 and self.cl[k] > sma[k])):
                xi, px, t_exit = k + 1, self.o[k + 1], int(self.t[k + 1]); break
        if xi is None: xi, px, t_exit = e + TS, self.o[e + TS], int(self.t[e + TS])
        gross = d * (px - en) / risk; rp = risk / en
        cost = (2 * K.FEE + 2 * K.slip_for(liq)) / rp
        fund = d * self.c.fund_long(int(self.t[e]), t_exit) / rp
        return {"R": gross - cost + fund, "g": gross, "cost": cost, "fund": fund, "xi": xi, "rp": rp}


def null_b(S, e, d, rp, tag):
    yr = YEAR(S.t[e]); em = S.ind["ema"]; side = S.B[e - 1, 4] > em[e - 1]
    rng = random.Random(tag); out = []; tries = 0; n = len(S.o)
    while len(out) < NB and tries < NB * 20:
        tries += 1; j = rng.randrange(201, n - TS - 1)
        if abs(j - e) * STEP < 14 * DAY or YEAR(S.t[j]) != yr or np.isnan(em[j - 1]) or (S.B[j - 1, 4] > em[j - 1]) != side: continue
        r = S.trade(j, d, S.o[j] * (1 - d * rp))
        if r: out.append(r["R"])
    return out


def job(sym):
    out = {h: [] for h in HYPS}
    c = K.Coin(sym); B = bars4(c.rows)
    if len(B) < 600: return sym, out
    ind = indicators(B); S = Sim(c, B, ind); cl, sq, atr = B[:, 4], ind["sq"], ind["atr"]
    sig = {+1: [], -1: []}; ctl = {+1: [], -1: []}
    for i in range(210, len(B) - 1):
        if np.isnan(ind["hh"][i]) or np.isnan(atr[i]): continue
        d = +1 if cl[i] > ind["hh"][i] else (-1 if cl[i] < ind["ll"][i] else 0)
        if d == 0: continue
        x = (i + 1, d, B[i + 1, 1] - d * SM * atr[i])
        if sq[i - 1]: sig[d].append(x)
        elif not sq[i - CTLW:i].any(): ctl[d].append(x)
    for h, d in HYPS.items():
        nxt = -1; ctl_r = {}
        for e, dd, stop in sig[d]:
            if e <= nxt or not (START <= S.t[e] <= LAST): continue
            r = S.trade(e, dd, stop)
            if r is None: continue
            nxt = r["xi"]; rng = random.Random(f"CY-{h}-{sym}-{e}")
            cands = [x for x in ctl[d] if abs(x[0] - e) * STEP > 7 * DAY and START <= S.t[x[0]] <= LAST]
            rng.shuffle(cands); nc = []
            for x in cands[:NC * 3]:
                if x[0] not in ctl_r: ctl_r[x[0]] = S.trade(*x)
                if ctl_r[x[0]]: nc.append(ctl_r[x[0]]["R"])
                if len(nc) >= NC: break
            out[h].append({"t": int(S.t[e]), "d": dd, "R": r["R"], "g": r["g"], "cost": r["cost"], "fund": r["fund"], "rp": r["rp"],
                           "sym": sym, "nB": null_b(S, e, dd, r["rp"], f"CY-{h}-B-{sym}-{e}"), "nC": nc})
    return sym, out


def collect():
    p = os.path.join(C, "lotCY", "events.json.gz")
    if os.path.exists(p): return json.load(gzip.open(p, "rt"))
    from multiprocessing import Pool
    U = list(dict.fromkeys(K.universe("A") + K.universe("B"))); allev = {h: [] for h in HYPS}
    with Pool(4) as pool:
        for k, (sym, out) in enumerate(pool.imap_unordered(job, U)):
            for h, v in out.items(): allev[h].extend(v)
            if k % 100 == 0: print("monede", k, sym, flush=True)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with gzip.open(p, "wt") as f: json.dump(allev, f)
    return allev


def mde(ev):
    from statistics import NormalDist
    n = len(ev)
    if n < 30: return None, n
    z = NormalDist().inv_cdf(1 - 0.05 / M_LOT / 2) + NormalDist().inv_cdf(0.8)
    return z * math.sqrt(sum(e["R"] ** 2 for e in ev) / n) * math.sqrt(3.0 / n), n


def summarize(ev):
    net = [e["R"] for e in ev]; keys = [e["t"] // DAY for e in ev]; prim = K.cl(net, keys)
    mB = [K.mean([e["nB"][r] for e in ev if len(e["nB"]) > r]) for r in range(NB)]
    pB = [(e["R"] - K.mean(e["nB"]), e["t"] // DAY) for e in ev if e["nB"]]
    pC = [(e["R"] - K.mean(e["nC"]), e["t"] // DAY) for e in ev if e["nC"]]
    yrs = {}
    for e in ev: yrs.setdefault(YEAR(e["t"]), []).append(e["R"])
    yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
    return {"n": len(ev), "primary": prim, "gross": K.mean([e["g"] for e in ev]), "cost": K.mean([e["cost"] for e in ev]),
            "fund": K.mean([e["fund"] for e in ev]), "risk_pct_med": sorted(e["rp"] for e in ev)[len(ev) // 2],
            "nullB_means": [m for m in mB if m is not None], "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
            "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None, "n_with_nC": len(pC),
            "nC_mean": K.mean([K.mean(e["nC"]) for e in ev if e["nC"]]),
            "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
            "years_pos_share": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
            "without_top5": K.mean(srt[: int(len(srt) * 0.95)]), "win": sum(1 for v in net if v > 0) / len(net)}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["mde"]:
        ev = collect(); out = {}
        for h in HYPS:
            m, n = mde(ev[h])
            out[h] = {"n": n, "days": len({e["t"] // DAY for e in ev[h]}), "coins": len({e["sym"] for e in ev[h]}),
                      "sigma_R": math.sqrt(sum(e["R"] ** 2 for e in ev[h]) / n) if n else None, "mde_R": m,
                      "with_nC": sum(1 for e in ev[h] if e["nC"]), "ruleaza": bool(m is not None and m <= GATE_R),
                      "years": {y: sum(1 for e in ev[h] if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in ev[h]})}}
            print(h, out[h])
        json.dump(out, open(os.path.join(HERE, "mde_CY.json"), "w"), indent=1)
    elif a == ["run"]:
        ev = collect(); md = json.load(open(os.path.join(HERE, "mde_CY.json")))
        run = [h for h in HYPS if md[h]["ruleaza"]]; res = {h: summarize(ev[h]) for h in run}
        ps = {h: res[h]["primary"]["p"] for h in run}
        hl, hc = K.stats2.holm(ps, 0.05, M_LOT), K.stats2.holm(ps, 0.05, M_CUM)
        for h in run:
            v = res[h]
            c = {"holm_lot": bool(hl[h]) and v["primary"]["mean"] > 0,
                 "bate_nullB_95": sum(1 for x in v["nullB_means"] if x < v["primary"]["mean"]) / max(1, len(v["nullB_means"])) >= 0.95,
                 "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
                 "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
                 "ani_2din3": v["years_pos_share"] >= 2 / 3, "fara_top5_pozitiv": v["without_top5"] > 0}
            c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[h]); v["verdict"] = c
            p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(f"{h} n {v['n']} net {p['mean']:+.3f}R p={p['p']:.3g} brut {v['gross']:+.3f} cost {v['cost']:.3f} fund {v['fund']:+.3f} "
                  f"| -nullB {b['mean']:+.3f} p={b['p']:.3g} | nullC {v['nC_mean']:+.3f} -nullC {cc['mean']:+.3f} p={cc['p']:.3g} | ani+ {v['years_pos_share']:.2f} "
                  f"fara top5 {v['without_top5']:+.3f} castig {v['win']:.0%} risc {v['risk_pct_med']:.2%} | {c}")
            print("   ani", {y: (q[0], round(q[1], 3)) for y, q in v["years"].items()})
        json.dump(res, open(os.path.join(HERE, "results_lotCY.json"), "w"), indent=1)
