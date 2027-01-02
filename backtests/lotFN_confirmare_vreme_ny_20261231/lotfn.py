"""Lot FN (2026-12-31): confirmarea semnului opus din FM-H3/H4 (vremea New York) pe 2016-06 -> 2020-05, spot Coinbase.
Reguli: preinregistrare-lotFN.md. H1 innorat (p >= 0,8) -> LONG; H2 senin (p <= 0,2) -> SHORT; intrare D+1 05:00 UTC; 24h primar."""
import bisect, json, math, os, random, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY; COST = 0.0014; NNULL = 100
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, "..", "perp_univ", ".cache")
ms = lambda s: int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
A, B = ms("2016-06-01"), ms("2020-05-31"); HZ = {"24": 24 * H, "72": 72 * H}
SEAS = lambda t: (lambda d: d.year if d.month >= 6 else d.year - 1)(datetime.fromtimestamp(t / 1000, timezone.utc))


def pct():
    d = json.load(open(os.path.join(C, "lotFM", "newyork_2016.json")))["daily"]
    x = {ms(t): v for t, v in zip(d["time"], d["cloud_cover_mean"]) if v is not None}; ks = sorted(x); out = {}
    for D in ks:
        prev = [x[k] for k in range(D - 30 * DAY, D, DAY) if k in x]
        if len(prev) >= 25: out[D] = sum(1 for v in prev if v < x[D]) / len(prev)
    return out


class P:
    def __init__(self, n):
        r = json.load(open(os.path.join(C, "lotFN", n + ".json"))); self.t = [x[0] for x in r]; self.o = [x[1] for x in r]

    def at(self, t):
        i = bisect.bisect_left(self.t, t)
        return self.o[i] if i < len(self.t) and self.t[i] - t <= 2 * H else None

    def ret(self, e0, h, d):
        a, b = self.at(e0), self.at(e0 + h)
        return None if a is None or b is None else d * (b / a - 1) - COST


def build(hk):
    p = pct(); d = 1 if hk == "H1" else -1; f = (lambda v: v >= 0.8) if hk == "H1" else (lambda v: v <= 0.2)
    days = [D for D in sorted(p) if A <= D <= B]; ev = []
    for n in ("BTC", "ETH"):
        px = P(n); last = -10 ** 15
        for D in days:
            if not f(p[D]) or D - last < DAY: continue
            e0 = D + DAY + 5 * H; r = {nm: px.ret(e0, h, d) for nm, h in HZ.items()}
            if any(v is None for v in r.values()): continue
            last = D; rng = random.Random(f"FN-{hk}-{n}-{D}")
            pool = [t for t in days if SEAS(t) == SEAS(D) and abs(t - D) > 14 * DAY]
            nb = {nm: [] for nm in HZ}
            for _ in range(NNULL):
                t = pool[rng.randrange(len(pool))]; y = {nm: px.ret(t + DAY + 5 * H, h, d) for nm, h in HZ.items()}
                if all(v is not None for v in y.values()):
                    for nm in HZ: nb[nm].append(y[nm])
            ev.append({"sym": n, "t": D, "r": r, "nullB": nb})
    return ev


def stage(mode):
    out = {}
    for hk in ("H1", "H2"):
        ev = build(hk); keys = [e["t"] // DAY for e in ev]
        if mode == "mde":
            Z = K.stats2 if False else None
            import statistics as st
            z = st.NormalDist().inv_cdf; o = {"n": len(ev), "G": len(set(keys)), "years": {}}
            for e in ev: o["years"][SEAS(e["t"])] = o["years"].get(SEAS(e["t"]), 0) + 1
            for nm in HZ:
                v = [e["r"][nm] for e in ev]; m = sum(v) / len(v); sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
                o["mde_%s_deff3" % nm] = (z(1 - 0.05 / 4) + z(0.8)) * sd * math.sqrt(3 / len(v))
            out[hk] = o; print(hk, o)
        else:
            o = {}
            for nm in HZ:
                net = [e["r"][nm] for e in ev]; pr = K.cl(net, keys)
                pb = [(e["r"][nm] - sum(e["nullB"][nm]) / len(e["nullB"][nm]), e["t"] // DAY) for e in ev if e["nullB"][nm]]
                yrs = {}
                for e, v in zip(ev, net): yrs.setdefault(SEAS(e["t"]), []).append(v)
                o[nm] = {"primary": pr, "minus_nullB": K.cl([a for a, _ in pb], [b for _, b in pb]),
                         "years": {y: [len(v), sum(v) / len(v)] for y, v in sorted(yrs.items())}}
            out[hk] = o
    if mode == "run":
        ps = {h: out[h]["24"]["primary"]["p"] for h in out}; hl = K.stats2.holm(ps, 0.05, 2)
        for h in out:
            v = out[h]["24"]; yp = sum(1 for n, m in v["years"].values() if m > 0)
            c = {"holm_pozitiv": bool(hl[h]) and v["primary"]["mean"] > 0,
                 "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05, "ani_3din4": yp >= 3}
            c["CONFIRMAT"] = all(c.values()); out[h]["verdict"] = c
            for nm in HZ:
                q = out[h][nm]; p = q["primary"]; b = q["minus_nullB"]
                print(h, nm, "n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g | -nullB %.4f p=%.3g" % (p["mean"], *p["ci"], p["p"], b["mean"], b["p"]),
                      {y: (a, round(m, 4)) for y, (a, m) in q["years"].items()})
            print(h, "VERDICT", c)
    json.dump(out, open(os.path.join(HERE, ("mde_FN.json" if mode == "mde" else "results_lotFN.json")), "w"), indent=1, default=str)


if __name__ == "__main__":
    stage(sys.argv[1])
