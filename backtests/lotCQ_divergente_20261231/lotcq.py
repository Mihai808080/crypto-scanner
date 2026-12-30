"""Lot CQ (2026-12-31): familia divergentelor (lista lui Mihai). Reguli: preinregistrare-lotCQ.md.
Motor comun: pivoti mecanici (fractal 3+3), confirmare la inchiderea barei P2+3, intrare la open-ul barei urmatoare,
stop dincolo de extrem (+0,1 ATR14), tinta fixa 2R, iesire dupa 48 de bare; costuri evkit (2x0,05% + alunecare) + funding;
rezultat in R = bani pe riscul alocat (o singura intrare, money.py). Univers A U seif, perpetue Binance USDT-M."""
import gzip, json, math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY
C = os.path.join(REPO, "backtests", "perp_univ", ".cache")
START, LAST = int(1583020800000), K.END_MS - 4 * DAY      # 2020-03-01
KP, GMIN, GMAX, TR, TS, BUF = 3, 5, 60, 2.0, 48, 0.1
RMIN, RMAX, NB, NC = 0.003, 0.10, 5, 10
M_LOT, M_CUM, GATE_R = 26, 260, 0.10
OI_SYMS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT", "ADAUSDT", "AVAXUSDT", "LINKUSDT", "LTCUSDT", "DOTUSDT", "BCHUSDT"]
OSC = ["rsi", "macd", "srsi", "obv", "ad"]
HYPS = ([("rsi", "1h", "reg"), ("rsi", "1h", "hid"), ("rsi", "4h", "hid")] +
        [(o, tf, k) for o in ("macd", "srsi", "obv", "ad") for tf in ("1h", "4h") for k in ("reg", "hid")] +
        [("cvdsp", "4h", "reg"), ("oi", "4h", "reg"), ("fund", "4h", "reg"),
         ("smt", "1h", "reg"), ("smt", "4h", "reg"), ("volf", "1h", "reg"), ("volf", "4h", "reg")])
NAME = lambda h: f"{h[0]}-{h[1]}-{h[2]}"
YEAR = lambda t: 1970 + int(t // (365.2425 * DAY))


# ---------- bare si indicatori ----------
def bars(rows, tf):
    if tf == "1h":
        a = np.array(rows, dtype=float); return a
    out, cur = [], []
    for r in rows:
        if r[0] % (4 * H) == 0: cur = [r]
        elif cur and r[0] - cur[-1][0] == H: cur.append(r)
        else: cur = []
        if len(cur) == 4:
            out.append([cur[0][0], cur[0][1], max(x[2] for x in cur), min(x[3] for x in cur), cur[-1][4],
                        sum(x[5] for x in cur), sum(x[6] for x in cur)]); cur = []
    return np.array(out, dtype=float) if out else np.zeros((0, 7))


def ema(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n: return out
    a = 2 / (n + 1); e = x[:n].mean(); out[n - 1] = e
    for i in range(n, len(x)): e = a * x[i] + (1 - a) * e; out[i] = e
    return out


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0]); up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
    out = np.full(len(c), np.nan)
    if len(c) <= n: return out
    au, ad = up[1:n + 1].mean(), dn[1:n + 1].mean()
    for i in range(n + 1, len(c)):
        au = (au * (n - 1) + up[i]) / n; ad = (ad * (n - 1) + dn[i]) / n
        out[i] = 100 - 100 / (1 + au / ad) if ad > 0 else 100.0
    return out


def indicators(B):
    o, h, l, c, v, tb = B[:, 1], B[:, 2], B[:, 3], B[:, 4], B[:, 5], B[:, 6]
    R = rsi(c); m = ema(c, 12) - ema(c, 26); sig = ema(np.nan_to_num(m), 9); mh = m - sig
    lo = np.array([np.nanmin(R[max(0, i - 13):i + 1]) if i >= 13 else np.nan for i in range(len(R))])
    hi = np.array([np.nanmax(R[max(0, i - 13):i + 1]) if i >= 13 else np.nan for i in range(len(R))])
    st = np.where(hi - lo > 0, (R - lo) / np.where(hi - lo > 0, hi - lo, 1), 0.5)
    sk = np.convolve(np.nan_to_num(st, nan=0.5), np.ones(3) / 3, "full")[:len(st)]
    obv = np.cumsum(np.sign(np.diff(c, prepend=c[0])) * v)
    rng = np.where(h - l > 0, h - l, np.nan); clv = np.nan_to_num(((c - l) - (h - c)) / rng)
    ad = np.cumsum(clv * v)
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1)))); tr[0] = h[0] - l[0]
    atr = np.full(len(c), np.nan)
    if len(c) > 14:
        a = tr[:14].mean(); atr[13] = a
        for i in range(14, len(c)): a = (a * 13 + tr[i]) / 14; atr[i] = a
    cvd = np.cumsum(2 * tb - v)
    return {"rsi": R, "macd": mh, "srsi": sk, "obv": obv, "ad": ad, "atr": atr, "ema": ema(c, 200), "cvd": cvd}


def pivots(h, l):
    n = len(h); ph, pl = [], []
    for i in range(KP, n - KP):
        if h[i] >= h[i - KP:i].max() and h[i] > h[i + 1:i + KP + 1].max(): ph.append(i)
        if l[i] <= l[i - KP:i].min() and l[i] < l[i + 1:i + KP + 1].min(): pl.append(i)
    return ph, pl


# ---------- tranzactia ----------
class Sim:
    def __init__(self, coin, B, ind, tf):
        self.c, self.B, self.ind = coin, B, ind
        self.t, self.o, self.h, self.l = B[:, 0], B[:, 1], B[:, 2], B[:, 3]
        self.step = H if tf == "1h" else 4 * H

    def trade(self, e, d, stop):
        """R net (bani pe risc alocat) si indexul de iesire; None daca nu e valid."""
        n = len(self.o)
        if e >= n - 1 or e < 1: return None
        en = self.o[e]; risk = abs(en - stop)
        if not (RMIN <= risk / en <= RMAX) or (d > 0 and stop >= en) or (d < 0 and stop <= en): return None
        liq = self.c.liq(int(self.t[e]))
        if liq is None or liq < K.MIN_LIQ: return None
        tgt = en + d * TR * risk; j1 = min(n - 1, e + TS)
        if self.t[j1] - self.t[e] != (j1 - e) * self.step: return None  # fara goluri in fereastra
        hh, ll, oo = self.h[e:j1], self.l[e:j1], self.o[e:j1]
        hs = np.nonzero(ll <= stop)[0] if d > 0 else np.nonzero(hh >= stop)[0]
        ht = np.nonzero(hh >= tgt)[0] if d > 0 else np.nonzero(ll <= tgt)[0]
        ks = hs[0] if len(hs) else 10 ** 9; kt = ht[0] if len(ht) else 10 ** 9
        if ks == 10 ** 9 and kt == 10 ** 9: k, px = j1 - e, self.o[j1]
        elif ks <= kt:  # stopul primul (si la egalitate in aceeasi bara: cazul cel mai rau)
            k = ks; px = oo[k] if (d > 0 and oo[k] < stop) or (d < 0 and oo[k] > stop) else stop
        else:
            k = kt; px = oo[k] if (d > 0 and oo[k] > tgt) or (d < 0 and oo[k] < tgt) else tgt
        hit = k < j1 - e
        xi = e + k if hit else j1
        t_exit = int(self.t[xi]) + (self.step if hit else 0)  # iesire in bara: socotita la sfarsitul barei (funding conservator)
        gross = d * (px - en) / risk; rp = risk / en
        cost = (2 * K.FEE + 2 * K.slip_for(liq)) / rp
        fund = d * self.c.fund_long(int(self.t[e]), t_exit) / rp
        return {"R": gross - cost + fund, "g": gross, "cost": cost, "fund": fund, "xi": xi, "rp": rp}


def null_b(S, e, d, rp, tag):
    """NB intrari aleatoare: aceeasi moneda si TF, acelasi an, aceeasi parte a EMA200, aceeasi directie si acelasi stop %."""
    yr = YEAR(S.t[e]); em = S.ind["ema"]; side = S.B[e - 1, 4] > em[e - 1]
    rng = random.Random(tag); out = []; tries = 0
    n = len(S.o)
    while len(out) < NB and tries < NB * 20:
        tries += 1; j = rng.randrange(201, n - TS - 1)
        if abs(j - e) * S.step < 14 * DAY or YEAR(S.t[j]) != yr or np.isnan(em[j - 1]) or (S.B[j - 1, 4] > em[j - 1]) != side: continue
        r = S.trade(j, d, S.o[j] * (1 - d * rp))
        if r: out.append(r["R"])
    return out


# ---------- semnale ----------
def div_signals(S, ph, pl, val, kind):
    """val: functie index -> valoarea oscilatorului. Intoarce (semnale, controale): (index_intrare, directie, stop)."""
    h, l, atr = S.h, S.l, S.ind["atr"]; sig, ctl = [], []
    def add(lst, P2, d):
        cb = P2 + KP; e = cb + 1
        if e >= len(h) or np.isnan(atr[cb]): return
        stop = (h[P2:cb + 1].max() + BUF * atr[cb]) if d < 0 else (l[P2:cb + 1].min() - BUF * atr[cb])
        lst.append((e, d, stop))
    for P1, P2 in zip(ph, ph[1:]):
        if not GMIN <= P2 - P1 <= GMAX: continue
        a, b = val(P1), val(P2)
        if a is None or b is None or np.isnan(a) or np.isnan(b): continue
        if kind == "reg" and h[P2] > h[P1]: add(sig if b < a else ctl, P2, -1)
        if kind == "hid" and h[P2] < h[P1]: add(sig if b > a else ctl, P2, -1)
    for P1, P2 in zip(pl, pl[1:]):
        if not GMIN <= P2 - P1 <= GMAX: continue
        a, b = val(P1), val(P2)
        if a is None or b is None or np.isnan(a) or np.isnan(b): continue
        if kind == "reg" and l[P2] < l[P1]: add(sig if b > a else ctl, P2, +1)
        if kind == "hid" and l[P2] > l[P1]: add(sig if b < a else ctl, P2, +1)
    return sig, ctl


def volf_signals(S):
    h, l, c, v, atr = S.h, S.l, S.B[:, 4], S.B[:, 5], S.ind["atr"]; sig, ctl = [], []
    for i in range(20, len(c) - 1):
        if np.isnan(atr[i]): continue
        med = np.median(v[i - 20:i])
        if c[i] > h[i - 20:i].max(): (sig if v[i] < med else ctl).append((i + 1, -1, h[i] + BUF * atr[i]))
        elif c[i] < l[i - 20:i].min(): (sig if v[i] < med else ctl).append((i + 1, +1, l[i] - BUF * atr[i]))
    return sig, ctl


def run_list(S, sig, ctl, tag):
    ev, nxt = [], -1
    ctl_r = {}
    for e, d, stop in sig:
        if e <= nxt or not (START <= S.t[e] <= LAST): continue
        r = S.trade(e, d, stop)
        if r is None: continue
        nxt = r["xi"]
        rng = random.Random(f"{tag}-C-{e}")
        cands = [x for x in ctl if x[1] == d and abs(x[0] - e) * S.step > 7 * DAY]
        rng.shuffle(cands); nc = []
        for x in cands[:NC * 3]:
            if x[0] not in ctl_r: ctl_r[x[0]] = S.trade(*x)
            if ctl_r[x[0]]: nc.append(ctl_r[x[0]]["R"])
            if len(nc) >= NC: break
        ev.append({"t": int(S.t[e]), "d": d, "R": r["R"], "g": r["g"], "cost": r["cost"], "fund": r["fund"], "rp": r["rp"],
                   "nB": null_b(S, e, d, r["rp"], f"{tag}-B-{e}"), "nC": nc})
    return ev


_SPOT = os.path.join(C, "lotCP", "spot4h"); _OI = os.path.join(C, "lotCQ", "oi")


def job(sym):
    out = {NAME(h): [] for h in HYPS}
    c = K.Coin(sym)
    if len(c.rows) < 3000: return sym, out
    for tf in ("1h", "4h"):
        B = bars(c.rows, tf)
        if len(B) < 600: continue
        ind = indicators(B); S = Sim(c, B, ind, tf); ph, pl = pivots(S.h, S.l)
        for o, htf, kind in HYPS:
            if htf != tf: continue
            nm = NAME((o, htf, kind)); tag = f"CQ-{nm}-{sym}"
            if o in OSC:
                arr = ind[o]; sig, ctl = div_signals(S, ph, pl, lambda i, a=arr: a[i], kind)
            elif o == "volf":
                sig, ctl = volf_signals(S)
            elif o == "fund":
                fts, frs = np.array(c.fts), np.array(c.frs)
                if len(fts) < 100: continue
                def fv(i):
                    k = np.searchsorted(fts, S.t[i] + S.step, "right") - 1
                    return frs[k] if k >= 0 else None
                sig, ctl = div_signals(S, ph, pl, fv, "reg")
            elif o == "cvdsp":
                p = os.path.join(_SPOT, sym + ".json.gz")
                if not os.path.exists(p): continue
                sp = json.load(gzip.open(p, "rt"))
                if len(sp) < 600: continue
                spc = {}; acc = 0.0
                for r in sp: acc += 2 * r[6] - r[5]; spc[int(r[0])] = acc
                pc = ind["cvd"]
                def two(i): return (pc[i], spc.get(int(S.t[i])))
                sig, ctl = [], []
                for P1, P2 in zip(ph, ph[1:]):
                    a, b = two(P1), two(P2)
                    if not GMIN <= P2 - P1 <= GMAX or a[1] is None or b[1] is None or not S.h[P2] > S.h[P1] or not b[0] > a[0]: continue
                    lst = sig if b[1] < a[1] else ctl; cb = P2 + KP
                    if cb + 1 < len(S.h) and not np.isnan(ind["atr"][cb]): lst.append((cb + 1, -1, S.h[P2:cb + 1].max() + BUF * ind["atr"][cb]))
                for P1, P2 in zip(pl, pl[1:]):
                    a, b = two(P1), two(P2)
                    if not GMIN <= P2 - P1 <= GMAX or a[1] is None or b[1] is None or not S.l[P2] < S.l[P1] or not b[0] < a[0]: continue
                    lst = sig if b[1] > a[1] else ctl; cb = P2 + KP
                    if cb + 1 < len(S.h) and not np.isnan(ind["atr"][cb]): lst.append((cb + 1, +1, S.l[P2:cb + 1].min() - BUF * ind["atr"][cb]))
            elif o == "oi":
                if sym not in OI_SYMS or not os.path.exists(os.path.join(_OI, sym + ".json")): continue
                oi = {int(k): v for k, v in json.load(open(os.path.join(_OI, sym + ".json")))["oi"].items()}
                def ov(i):  # OI la sfarsitul barei (ultima ora a barei)
                    return oi.get(int(S.t[i] + S.step - H))
                sig, ctl = div_signals(S, ph, pl, ov, "reg")
            elif o == "smt":
                if sym != "BTCUSDT": continue
                e2 = bars(K.Coin("ETHUSDT").rows, tf); idx2 = {int(t): k for k, t in enumerate(e2[:, 0])}
                def ewin(i, hi):
                    ks = [idx2.get(int(S.t[j])) for j in range(max(0, i - KP), min(len(S.t), i + KP + 1)) if j <= i + KP]
                    ks = [k for k in ks if k is not None]
                    if not ks: return None
                    return e2[ks, 2].max() if hi else e2[ks, 3].min()
                sig, ctl = [], []
                for P1, P2 in zip(ph, ph[1:]):
                    if not GMIN <= P2 - P1 <= GMAX or not S.h[P2] > S.h[P1]: continue
                    a, b = ewin(P1, True), ewin(P2, True)
                    if a is None or b is None: continue
                    cb = P2 + KP
                    if cb + 1 < len(S.h) and not np.isnan(ind["atr"][cb]):
                        (sig if b < a else ctl).append((cb + 1, -1, S.h[P2:cb + 1].max() + BUF * ind["atr"][cb]))
                for P1, P2 in zip(pl, pl[1:]):
                    if not GMIN <= P2 - P1 <= GMAX or not S.l[P2] < S.l[P1]: continue
                    a, b = ewin(P1, False), ewin(P2, False)
                    if a is None or b is None: continue
                    cb = P2 + KP
                    if cb + 1 < len(S.h) and not np.isnan(ind["atr"][cb]):
                        (sig if b > a else ctl).append((cb + 1, +1, S.l[P2:cb + 1].min() - BUF * ind["atr"][cb]))
            out[nm] = run_list(S, sig, ctl, tag)
    return sym, out


# ---------- statistica ----------
def cl(vals, keys):
    return K.cl(vals, keys)


def mde(ev):
    from statistics import NormalDist
    n = len(ev)
    if n < 30: return None, n
    z = NormalDist().inv_cdf(1 - 0.05 / M_LOT / 2) + NormalDist().inv_cdf(0.8)
    sd = math.sqrt(sum(e["R"] ** 2 for e in ev) / n)
    return z * sd * math.sqrt(3.0 / n), n


def summarize(ev):
    net = [e["R"] for e in ev]; keys = [e["t"] // DAY for e in ev]; prim = cl(net, keys)
    mB = [K.mean([e["nB"][r] for e in ev if len(e["nB"]) > r]) for r in range(NB)]
    pB = [(e["R"] - K.mean(e["nB"]), e["t"] // DAY) for e in ev if e["nB"]]
    pC = [(e["R"] - K.mean(e["nC"]), e["t"] // DAY) for e in ev if e["nC"]]
    yrs = {}
    for e in ev: yrs.setdefault(YEAR(e["t"]), []).append(e["R"])
    yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
    return {"n": len(ev), "primary": prim, "gross": K.mean([e["g"] for e in ev]), "cost": K.mean([e["cost"] for e in ev]),
            "fund": K.mean([e["fund"] for e in ev]), "risk_pct_med": sorted(e["rp"] for e in ev)[len(ev) // 2],
            "long_share": K.mean([1.0 if e["d"] > 0 else 0.0 for e in ev]),
            "nullB_means": mB, "minus_nullB": cl([a for a, _ in pB], [b for _, b in pB]),
            "minus_nullC": cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None,
            "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
            "years_pos_share": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
            "without_top5": K.mean(srt[: int(len(srt) * 0.95)]), "win": sum(1 for v in net if v > 0) / len(net)}


def add_majors(allev, p):
    """Corectie inainte de rularea cu semn: universul A+seif exclude monedele mari, dar ipotezele OI (12 majore) si
    SMT (BTC vs ETH) sunt definite chiar pe ele. Le rulez pe OI_SYMS si pastrez doar ipotezele oi-* si smt-*."""
    keep = [NAME(h) for h in HYPS if h[0] in ("oi", "smt")]
    for sym in OI_SYMS:
        _, out = job(sym)
        for nm in keep:
            for e in out[nm]: e["sym"] = sym
            allev[nm].extend(out[nm])
        print("majore", sym, {nm: len(out[nm]) for nm in keep}, flush=True)
    allev["_majors"] = True
    with gzip.open(p, "wt") as f: json.dump(allev, f)
    return allev


def collect():
    p = os.path.join(C, "lotCQ", "events.json.gz")
    if os.path.exists(p):
        allev = json.load(gzip.open(p, "rt"))
        return allev if allev.get("_majors") else add_majors(allev, p)
    from multiprocessing import Pool
    U = list(dict.fromkeys(K.universe("A") + K.universe("B")))
    allev = {NAME(h): [] for h in HYPS}
    with Pool(4) as pool:
        for k, (sym, out) in enumerate(pool.imap_unordered(job, U)):
            for nm, v in out.items():
                for e in v: e["sym"] = sym
                allev[nm].extend(v)
            if k % 50 == 0: print("monede", k, sym, flush=True)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return add_majors(allev, p)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["mde"]:
        ev = collect(); out = {}
        for h in HYPS:
            nm = NAME(h); m, n = mde(ev[nm])
            out[nm] = {"n": n, "days": len({e["t"] // DAY for e in ev[nm]}), "sigma_R": (math.sqrt(sum(e["R"] ** 2 for e in ev[nm]) / n) if n else None),
                       "mde_R": m, "ruleaza": bool(m is not None and m <= GATE_R)}
            print(nm, out[nm])
        json.dump(out, open(os.path.join(HERE, "mde_CQ.json"), "w"), indent=1)
    elif a == ["run"]:
        ev = collect(); md = json.load(open(os.path.join(HERE, "mde_CQ.json")))
        run = [NAME(h) for h in HYPS if md[NAME(h)]["ruleaza"]]
        res = {nm: summarize(ev[nm]) for nm in run}
        ps = {nm: res[nm]["primary"]["p"] for nm in run}
        hl, hc = K.stats2.holm(ps, 0.05, M_LOT), K.stats2.holm(ps, 0.05, M_CUM)
        for nm in run:
            v = res[nm]
            c = {"holm_lot": bool(hl[nm]) and v["primary"]["mean"] > 0,
                 "bate_nullB_95": sum(1 for x in v["nullB_means"] if x < v["primary"]["mean"]) / len(v["nullB_means"]) >= 0.95,
                 "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
                 "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
                 "ani_2din3": v["years_pos_share"] >= 2 / 3, "fara_top5_pozitiv": v["without_top5"] > 0}
            c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[nm]); v["verdict"] = c
            p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(f"{nm:16s} n {v['n']:6d} net {p['mean']:+.3f}R p={p['p']:.3g} brut {v['gross']:+.3f} cost {v['cost']:.3f} fund {v['fund']:+.3f} "
                  f"| -nullB {b['mean']:+.3f} p={b['p']:.3g} | -nullC {cc['mean']:+.3f} p={cc['p']:.3g} | ani+ {v['years_pos_share']:.2f} fara top5 {v['without_top5']:+.3f} castig {v['win']:.0%} risc {v['risk_pct_med']:.2%} | {'CASTIGATOR' if c['CASTIGATOR'] else ''}")
        json.dump(res, open(os.path.join(HERE, "results_lotCQ.json"), "w"), indent=1)
