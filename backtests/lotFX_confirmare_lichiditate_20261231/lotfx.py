"""Lot FX (2026-12-31): confirmarea lui FS-H1 (lichiditate TGA + RRP injectata -> LONG BTC/ETH, 72h) pe 2016-06 -> 2020-05, spot Coinbase.
Reguli: preinregistrare-lotFX.md. Semnal identic cu FS: L = TGA + RRP (mil. USD) pe zilele lucratoare DTS, X = L - L(cu 5 zile lucratoare
inainte), procentila fata de 252 de zile anterioare (min. 120), X <= p20 -> LONG, intrare D+2 00:00 UTC, racire 5 zile, primar 72h."""
import bisect, json, math, os, random, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY; COST = 0.0014; NNULL = 100
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, "..", "perp_univ", ".cache")
ms = lambda s: int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
A, B = ms("2016-06-01"), ms("2020-05-31"); HZ = {"24": 24 * H, "72": 72 * H}; PRIM = "72"
SEAS = lambda t: (lambda d: d.year if d.month >= 6 else d.year - 1)(datetime.fromtimestamp(t / 1000, timezone.utc))


def score():
    tga = {}
    for f in (os.path.join(C, "lotFX", "tga_old.json"), os.path.join(C, "lotFS", "tga.json")):
        rows = json.load(open(f)); rows = rows["data"] if isinstance(rows, dict) else rows
        for r in rows:
            at, d = r["account_type"], r["record_date"]
            if at in ("Federal Reserve Account", "Treasury General Account (TGA)") and r["close_today_bal"] not in (None, "null"):
                tga[ms(d)] = float(r["close_today_bal"])
            elif at == "Treasury General Account (TGA) Closing Balance" and r["open_today_bal"] not in (None, "null"):
                tga[ms(d)] = float(r["open_today_bal"])
    rrp = {}
    for f in (os.path.join(C, "lotFX", "rrp_old.json"), os.path.join(C, "lotFS", "rrp.json")):
        for o in json.load(open(f)):
            D = ms(o["operationDate"]); rrp[D] = rrp.get(D, 0.0) + float(o.get("totalAmtAccepted") or 0) / 1e6
    ks = sorted(tga); L = [tga[k] + rrp.get(k, 0.0) for k in ks]
    x = {ks[i]: L[i] - L[i - 5] for i in range(5, len(ks))}; kk = sorted(x); sc = {}
    for i, D in enumerate(kk):
        prev = sorted(x[k] for k in kk[max(0, i - 252):i])
        if len(prev) >= 120: sc[D] = bisect.bisect_left(prev, x[D]) / len(prev)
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
            if sc[D] > 0.2 or D - last < 5 * DAY: continue
            d = 1; e0 = D + 2 * DAY
            r = {nm: px.ret(e0, h, d) for nm, h in HZ.items()}
            if any(v is None for v in r.values()): continue
            last = D; rng = random.Random(f"FX-{n}-{D}"); pool = [t for t in days if SEAS(t) == SEAS(D) and abs(t - D) > 14 * DAY]
            nb = {nm: [] for nm in HZ}
            for _ in range(NNULL):
                t = pool[rng.randrange(len(pool))]; y = {nm: px.ret(t + 2 * DAY, h, d) for nm, h in HZ.items()}
                if all(v is not None for v in y.values()):
                    for nm in HZ: nb[nm].append(y[nm])
            ev.append({"sym": n, "t": D, "dir": d, "r": r, "nullB": nb})
    return ev


def main(mode):
    import statistics as st
    ev = build(); keys = [e["t"] // DAY for e in ev]; out = {"n": len(ev), "G": len(set(keys))}
    if mode == "mde":
        z = st.NormalDist().inv_cdf; out["years"] = {}
        for e in ev: out["years"][SEAS(e["t"])] = out["years"].get(SEAS(e["t"]), 0) + 1
        for nm in HZ:
            v = [e["r"][nm] for e in ev]; m = sum(v) / len(v); sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
            out["mde_%s_deff3" % nm] = (z(0.975) + z(0.8)) * sd * math.sqrt(3 / len(v))
        print(out); json.dump(out, open(os.path.join(HERE, "mde_FX.json"), "w"), indent=1); return
    for nm in HZ:
        net = [e["r"][nm] for e in ev]; pr = K.cl(net, keys)
        pb = [(e["r"][nm] - sum(e["nullB"][nm]) / len(e["nullB"][nm]), e["t"] // DAY) for e in ev if e["nullB"][nm]]
        yrs = {}
        for e, v in zip(ev, net): yrs.setdefault(SEAS(e["t"]), []).append(v)
        out[nm] = {"primary": pr, "minus_nullB": K.cl([a for a, _ in pb], [b for _, b in pb]), "years": {y: [len(v), sum(v) / len(v)] for y, v in sorted(yrs.items())}}
        b = out[nm]["minus_nullB"]
        print(nm, "n", pr["n"], "net %.4f [%.4f;%.4f] p=%.3g | -nullB %.4f p=%.3g" % (pr["mean"], *pr["ci"], pr["p"], b["mean"], b["p"]),
              {y: (a, round(m, 4)) for y, (a, m) in out[nm]["years"].items()})
    v = out[PRIM]; c = {"net_p05": v["primary"]["mean"] > 0 and v["primary"]["p"] < 0.05,
                        "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
                        "ani_3din4": sum(1 for n, m in v["years"].values() if m > 0) >= 3}
    c["CONFIRMAT"] = all(c.values()); out["verdict"] = c; print("VERDICT", c)
    json.dump(out, open(os.path.join(HERE, "results_lotFX.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1])
