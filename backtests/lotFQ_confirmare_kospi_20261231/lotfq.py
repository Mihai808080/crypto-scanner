"""Lot FQ (2026-12-31): confirmarea semnului opus din FP-H1 (soc KOSPI -> crypto contrarian) pe 2016-06 -> 2020-05, spot Coinbase.
Reguli: preinregistrare-lotFQ.md."""
import bisect, json, math, os, random, sys, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY; COST = 0.0014; NNULL = 100
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, "..", "perp_univ", ".cache"); SEO = ZoneInfo("Asia/Seoul")
ms = lambda s: int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
A, B = ms("2016-06-01"), ms("2020-05-31"); HZ = {"24": 24 * H, "72": 72 * H}
SEAS = lambda t: (lambda d: d.year if d.month >= 6 else d.year - 1)(datetime.fromtimestamp(t / 1000, timezone.utc))


def score():
    p = os.path.join(C, "lotFP", "_KS11_2015.json")
    if not os.path.exists(p):
        u = "https://query1.finance.yahoo.com/v8/finance/chart/%5EKS11?period1=1420070400&period2=1593561600&interval=1d"
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r: open(p, "wb").write(r.read())
    j = json.load(open(p, encoding="utf-8"))["chart"]["result"][0]; px = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0:
            d = datetime.fromtimestamp(t, SEO).date(); px[int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)] = c
    ks = sorted(px); x = {ks[i]: px[ks[i]] / px[ks[i - 1]] - 1 for i in range(1, len(ks))}; kk = sorted(x); sc = {}
    for i, D in enumerate(kk):
        prev = sorted(abs(x[k]) for k in kk[max(0, i - 252):i])
        if len(prev) >= 120: sc[D] = (x[D], bisect.bisect_left(prev, abs(x[D])) / len(prev))
    return sc


class P:
    def __init__(self, n):
        r = json.load(open(os.path.join(C, "lotFN", n + ".json"))); self.t = [x[0] for x in r]; self.o = [x[1] for x in r]

    def at(self, t):
        i = bisect.bisect_left(self.t, t)
        return self.o[i] if i < len(self.t) and self.t[i] - t <= 2 * H else None

    def ret(self, e0, h, d):
        a, b = self.at(e0), self.at(e0 + h)
        return None if a is None or b is None else d * (b / a - 1) - COST


def build():
    sc = score(); days = [D for D in sorted(sc) if A <= D <= B]; ev = []
    for n in ("BTC", "ETH"):
        px = P(n); last = -10 ** 15
        for D in days:
            if sc[D][1] < 0.8 or D - last < DAY: continue
            d = -1 if sc[D][0] > 0 else 1; e0 = D + 7 * H
            r = {nm: px.ret(e0, h, d) for nm, h in HZ.items()}
            if any(v is None for v in r.values()): continue
            last = D; rng = random.Random(f"FQ-{n}-{D}"); pool = [t for t in days if SEAS(t) == SEAS(D) and abs(t - D) > 14 * DAY]
            nb = {nm: [] for nm in HZ}
            for _ in range(NNULL):
                t = pool[rng.randrange(len(pool))]; y = {nm: px.ret(t + 7 * H, h, d) for nm, h in HZ.items()}
                if all(v is not None for v in y.values()):
                    for nm in HZ: nb[nm].append(y[nm])
            ev.append({"sym": n, "t": D, "dir": d, "r": r, "nullB": nb})
    return ev


def main(mode):
    import statistics as st
    ev = build(); keys = [e["t"] // DAY for e in ev]; out = {"n": len(ev), "G": len(set(keys)), "up_kospi": sum(1 for e in ev if e["dir"] == -1)}
    if mode == "mde":
        z = st.NormalDist().inv_cdf; out["years"] = {}
        for e in ev: out["years"][SEAS(e["t"])] = out["years"].get(SEAS(e["t"]), 0) + 1
        for nm in HZ:
            v = [e["r"][nm] for e in ev]; m = sum(v) / len(v); sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
            out["mde_%s_deff3" % nm] = (z(0.975) + z(0.8)) * sd * math.sqrt(3 / len(v))
        print(out); json.dump(out, open(os.path.join(HERE, "mde_FQ.json"), "w"), indent=1); return
    for nm in HZ:
        net = [e["r"][nm] for e in ev]; pr = K.cl(net, keys)
        pb = [(e["r"][nm] - sum(e["nullB"][nm]) / len(e["nullB"][nm]), e["t"] // DAY) for e in ev if e["nullB"][nm]]
        yrs = {}
        for e, v in zip(ev, net): yrs.setdefault(SEAS(e["t"]), []).append(v)
        out[nm] = {"primary": pr, "minus_nullB": K.cl([a for a, _ in pb], [b for _, b in pb]), "years": {y: [len(v), sum(v) / len(v)] for y, v in sorted(yrs.items())}}
        b = out[nm]["minus_nullB"]
        print(nm, "n", pr["n"], "net %.4f [%.4f;%.4f] p=%.3g | -nullB %.4f p=%.3g" % (pr["mean"], *pr["ci"], pr["p"], b["mean"], b["p"]),
              {y: (a, round(m, 4)) for y, (a, m) in out[nm]["years"].items()})
    v = out["24"]; c = {"net_p05": v["primary"]["mean"] > 0 and v["primary"]["p"] < 0.05,
                        "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
                        "ani_3din4": sum(1 for n, m in v["years"].values() if m > 0) >= 3}
    c["CONFIRMAT"] = all(c.values()); out["verdict"] = c; print("VERDICT", c)
    json.dump(out, open(os.path.join(HERE, "results_lotFQ.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1])
