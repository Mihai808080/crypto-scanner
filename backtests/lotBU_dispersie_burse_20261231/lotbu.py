"""Lot BU (2026-12-31): dispersia de pret intre burse (Binance/Bybit/OKX spot) la nivel de piata. Reguli: preinregistrare-lotBU.md.
I(t) = mediana peste monede a (max - min log inchidere peste burse); z pe 168h anterioare; z >= 3 -> eveniment.
H1: cosul egal ponderat (perpetue Binance) in directia -semn(r6), iesire 12h (primar)."""
import bisect, json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
HZ = {"4": 4 * H, "12": 12 * H, "24": 24 * H}; PRIM = "12"
ZT = 3.0; WIN = 168; MINW = 120; MIN_COINS = 15; MIN_BASKET = 10; COOL = 24 * H; NNULL = 100; NCTL = 20; M_CUM = 190
START = int(datetime(2021, 1, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotBU")
COINS = ("BTC ETH XRP SOL DOGE ADA TRX LINK AVAX DOT LTC BCH XLM UNI ATOM ETC FIL NEAR APT ARB OP SUI AAVE ICP HBAR VET "
         "ALGO SAND MANA AXS XTZ THETA CHZ CRV SUSHI GRT 1INCH COMP SNX INJ").split()


def index():
    per = {}
    for c in COINS:
        vs = []
        for v in ("binance", "bybit", "okx"):
            p = os.path.join(CACHE, f"{v}_{c}.json")
            if os.path.exists(p): vs.append({int(k): x for k, x in json.load(open(p)).items()})
        for t in set().union(*[set(d) for d in vs]) if vs else ():
            ls = [math.log(d[t][0]) for d in vs if t in d and d[t][1] > 0 and d[t][0] > 0]
            if len(ls) >= 2: per.setdefault(t, []).append(max(ls) - min(ls))
    I = {t: sorted(v)[len(v) // 2] for t, v in per.items() if len(v) >= MIN_COINS}
    z, ts = {}, sorted(I)
    for t in ts:
        prev = [math.log(max(I[s], 1e-6)) for s in range(t - WIN * H, t, H) if s in I]
        if len(prev) < MINW: continue
        m = sum(prev) / len(prev); sd = math.sqrt(sum((x - m) ** 2 for x in prev) / (len(prev) - 1))
        if sd > 0: z[t] = (math.log(max(I[t], 1e-6)) - m) / sd
    return I, z


class Basket:
    def __init__(self):
        self.cs = []
        for c in COINS:
            try:
                k = K.Coin(c + "USDT")
                if k.rows: self.cs.append(k)
            except Exception:
                pass
        self.memo = {}; btc = next(k for k in self.cs if k.sym == "BTCUSDT"); self.btc = btc
        cl = [r[4] for r in btc.rows]; a = 2 / 201; e = None; self.em = {}
        for i, r in enumerate(btc.rows):
            e = cl[i] if e is None else a * cl[i] + (1 - a) * e
            if i >= 200: self.em[r[0]] = (r[4], e)

    def comp(self, e0):
        """Rezultatul coșului fara directie: u, f, cost medii peste monede + r6."""
        if e0 in self.memo: return self.memo[e0]
        legs, r6 = [], []
        for k in self.cs:
            ev = k.event(e0, e0, 1, HZ)
            if ev is None: continue
            a = k.open_at(e0 - 6 * H)
            if a is None: continue
            legs.append(ev); r6.append(k.open_at(e0) / a - 1)
        out = None
        if len(legs) >= MIN_BASKET:
            out = {"n": len(legs), "cost": K.mean([x["cost"] for x in legs]), "r6": K.mean(r6)}
            for nm in HZ:
                out["u" + nm] = K.mean([x["u" + nm] for x in legs]); out["f" + nm] = K.mean([x["f" + nm] for x in legs])
        self.memo[e0] = out
        return out

    def above(self, e0):
        x = self.em.get(e0 - H)
        return None if x is None else x[0] > x[1]


def make(b, e0, t):
    c = b.comp(e0)
    if c is None or c["r6"] == 0: return None
    d = -1 if c["r6"] > 0 else 1
    e = {"t": t, "e0": e0, "dir": d, "cost": c["cost"], "r6": c["r6"], "nlegs": c["n"]}
    for nm in HZ:
        e["u" + nm], e["f" + nm] = c["u" + nm], c["f" + nm]; e["r" + nm] = d * (c["u" + nm] + c["f" + nm])
    return e


def events():
    I, z = index(); b = Basket()
    hours = [t for t in sorted(z) if START <= t <= LAST]
    ev, last = [], -10 ** 15
    for t in hours:
        if z[t] < ZT or t - last < COOL: continue
        e0 = t + H; e = make(b, e0, t)
        if e is None: continue
        last = t; e["z"] = z[t]; e["I"] = I[t]; ev.append(e)
    by_year = {}
    for t in hours: by_year.setdefault(YEAR(t), []).append(t)
    for e in ev:
        rng = random.Random(f"BU-{e['t']}"); ab = b.above(e["e0"])
        pool = [t for t in by_year[YEAR(e["t"])] if abs(t - e["t"]) > 3 * DAY and b.above(t + H) == ab]
        e["nullB"] = {nm: [] for nm in HZ}; e["volB"] = []
        for _ in range(NNULL if pool else 0):
            y = make(b, pool[rng.randrange(len(pool))] + H, 0)
            if y:
                for nm in HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
                e["volB"].append(abs(y["u" + PRIM]))
        band = max(0.005, 0.25 * abs(e["r6"]))
        cand = [t for t in hours if abs(z[t]) < 1 and abs(t - e["t"]) > 2 * DAY]
        rng.shuffle(cand); e["nullC"] = {nm: [] for nm in HZ}; e["volC"] = []
        for t in cand:
            c = b.comp(t + H)
            if c is None or abs(c["r6"] - e["r6"]) > band: continue
            y = make(b, t + H, 0)
            for nm in HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
            e["volC"].append(abs(y["u" + PRIM]))
            if len(e["nullC"][PRIM]) >= NCTL: break
    return ev, {"hours_with_index": len(I), "hours_with_z": len(z), "events": len(ev), "basket_coins": len(b.cs)}


def stage_mde():
    I, z = index(); b = Basket(); ev, last = [], -10 ** 15
    for t in sorted(z):
        if not (START <= t <= LAST) or z[t] < ZT or t - last < COOL: continue
        e = make(b, t + H, t)
        if e: last = t; ev.append(e)
    out = {"info": {"hours_with_index": len(I), "hours_with_z": len(z), "basket_coins": len(b.cs)},
           **K.mde(ev, [PRIM], ckey=lambda e: e["t"], m_lot=1, m_cum=M_CUM),
           "years": {y: sum(1 for e in ev if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in ev})},
           "median_legs": sorted(e["nlegs"] for e in ev)[len(ev) // 2] if ev else 0}
    json.dump(out, open(os.path.join(HERE, "mde_BU.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run():
    ev, info = events(); key = lambda e: e["t"]; out = {"info": info}
    for nm in HZ:
        net = [e["r" + nm] - e["cost"] for e in ev]; prim = K.cl(net, [key(e) for e in ev]); mB = []
        for r in range(NNULL):
            v = [e["nullB"][nm][r] for e in ev if len(e["nullB"][nm]) > r]
            if v: mB.append(sum(v) / len(v))
        pB = [e["r" + nm] - e["cost"] - K.mean(e["nullB"][nm]) for e in ev if e["nullB"][nm]]
        pC = [e["r" + nm] - e["cost"] - K.mean(e["nullC"][nm]) for e in ev if e["nullC"][nm]]
        yrs = {}
        for e, v in zip(ev, net): yrs.setdefault(YEAR(e["t"]), []).append(v)
        yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
        out[nm] = {"primary": prim, "gross": K.mean([e["r" + nm] for e in ev]), "cost": K.mean([e["cost"] for e in ev]),
                   "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB),
                   "minus_nullB": K.cl(pB, list(range(len(pB)))), "minus_nullC": K.cl(pC, list(range(len(pC)))) if len(pC) > 20 else None,
                   "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
                   "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
                   "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
                   "win": sum(1 for v in net if v > 0) / len(net)}
    v = out[PRIM]; p = v["primary"]["p"]
    c = {"holm_lot": p < 0.05 and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
         "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
         "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
         "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
    c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(K.stats2.holm({"H1": p}, 0.05, M_CUM)["H1"]); out["verdict"] = c
    vol = {"event": K.mean([abs(e["u" + PRIM]) for e in ev]),
           "nullB": K.mean([K.mean(e["volB"]) for e in ev if e["volB"]]), "nullC": K.mean([K.mean(e["volC"]) for e in ev if e["volC"]])}
    out["vol_descriptiv_abs_u12"] = vol
    json.dump(out, open(os.path.join(HERE, "results_lotBU.json"), "w"), indent=1)
    print(json.dumps(info))
    for nm in HZ:
        v = out[nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
        print(nm + "h n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
              "brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                  v["gross"], v["cost"], b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
        print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
    print("VOLATILITATE |u12|", vol); print("VERDICT", out["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
