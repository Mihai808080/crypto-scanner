"""Unelte comune pentru studiile de eveniment pe perpetue (loturile J, K, L, M din 2026-12-28).
Costuri: comision 0,05%/parte, slippage dupa mediana volumului zilnic pe 30 de zile, funding real.
Statistica: medie neta, CI grupat (zi sau luna), null cu directie aleatorie, Holm, criteriile planului."""
import bisect, json, math, os, random, statistics as st, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, HERE)
import data  # noqa
from backtests.search import stats2  # noqa

H = 3600000; DAY = 86400000
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]
MIN_LIQ = 10e6


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def universe(half="A"):
    u = json.load(open(os.path.join(HERE, "universe.json"), encoding="utf-8"))
    return [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]


class Coin:
    def __init__(self, sym):
        self.sym = sym
        self.rows = [r for r in data.klines(sym) if r[0] < END_MS]
        self.idx = {r[0]: i for i, r in enumerate(self.rows)}
        v = {}
        for r in self.rows: v[r[0] // DAY] = v.get(r[0] // DAY, 0.0) + r[5]
        self.dv = v; self.dk = sorted(v)
        f = data.funding(sym); self.fts = [x[0] for x in f]; self.frs = [x[1] for x in f]

    def liq(self, t):
        j = bisect.bisect_left(self.dk, t // DAY)
        prev = [self.dv[x] for x in self.dk[max(0, j - 30):j]]
        return sorted(prev)[len(prev) // 2] if len(prev) >= 20 else None

    def open_at(self, t):
        i = self.idx.get(t); return self.rows[i][1] if i is not None else None

    def fund_long(self, a, b):
        return -sum(self.frs[bisect.bisect_right(self.fts, a):bisect.bisect_right(self.fts, b)])

    def event(self, t_sig, e0, d, horizons, **extra):
        """Intrare la open-ul barei de la e0, iesiri la open-ul barelor e0+h. None daca lipsesc bare sau lichiditate."""
        o0 = self.open_at(e0); liq = self.liq(e0)
        if o0 is None or liq is None or liq < MIN_LIQ: return None
        ev = {"symbol": self.sym, "t": t_sig, "e0": e0, "dir": d, "liq": liq, "cost": 2 * FEE + 2 * slip_for(liq)}
        for name, h in horizons.items():
            o1 = self.open_at(e0 + h)
            if o1 is None: return None
            u = o1 / o0 - 1; f = self.fund_long(e0, e0 + h)
            ev["u" + name], ev["f" + name], ev["r" + name] = u, f, d * (u + f)
        ev.update(extra)
        return ev


mean = lambda xs: sum(xs) / len(xs) if xs else None
day_key = lambda e: e["t"] // DAY
month_key = lambda e: datetime.fromtimestamp(e["t"] / 1000, timezone.utc).strftime("%Y-%m")
year_key = lambda e: datetime.fromtimestamp(e["t"] / 1000, timezone.utc).year


def cl(vals, keys):
    g = {}
    for v, k in zip(vals, keys): g.setdefault(k, []).append(v)
    n = len(vals); m = sum(vals) / n; G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


def mde(ev, names, ckey=day_key, m_lot=2, m_cum=100):
    Z = st.NormalDist().inv_cdf; zs = lambda a: Z(1 - a / 2) + Z(0.80)
    n = len(ev); G = len({ckey(e) for e in ev}); mbar = n / G
    out = {"n_events": n, "clusters_G": G, "per_cluster": mbar, "mean_cost": mean([e["cost"] for e in ev]),
           "share_long": mean([1.0 if e["dir"] == 1 else 0.0 for e in ev])}
    for nm in names:
        sd = math.sqrt(sum((e["u" + nm] + e["f" + nm]) ** 2 for e in ev) / n); out["sigma_" + nm] = sd
        for lab, deff in (("deff3", 3.0), ("icc0.2", 1 + (mbar - 1) * 0.2)):
            out[f"mde_{nm}_{lab}_lot"] = zs(0.05 / m_lot) * sd * math.sqrt(deff / n)
            out[f"mde_{nm}_{lab}_cum"] = zs(0.05 / m_cum) * sd * math.sqrt(deff / n)
    return out


def analyze(ev, names, ckey, seed, m_cum, nnull=200):
    out = {"n_events": len(ev)}
    for nm in names:
        net = [e["r" + nm] - e["cost"] for e in ev]; keys = [ckey(e) for e in ev]
        prim = cl(net, keys)
        rng = random.Random(f"{seed}-{nm}")
        nmn = [mean([rng.choice((1, -1)) * (e["u" + nm] + e["f" + nm]) - e["cost"] for e in ev]) for _ in range(nnull)]
        yrs = {}
        for e, x in zip(ev, net): yrs.setdefault(year_key(e), []).append(x)
        yrs = {y: [len(v), mean(v)] for y, v in sorted(yrs.items())}
        yok = [v for v in yrs.values() if v[0] >= 30]
        srt = sorted(net)
        side = {}
        for e, x in zip(ev, net): side.setdefault("long" if e["dir"] == 1 else "short", []).append((x, ckey(e)))
        out[nm] = {"primary": prim, "gross": cl([e["r" + nm] for e in ev], keys), "mean_cost": mean([e["cost"] for e in ev]),
                   "funding": mean([e["dir"] * e["f" + nm] for e in ev]),
                   "null": {"mean": mean(nmn), "p95": sorted(nmn)[int(0.95 * nnull)], "real_percentile": sum(1 for x in nmn if x < prim["mean"]) / nnull},
                   "years": yrs, "years_pos_share_n30": sum(1 for v in yok if v[1] > 0) / len(yok) if yok else 0,
                   "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]),
                   "sides": {k: cl([a for a, _ in v], [b for _, b in v]) for k, v in side.items() if len(v) > 30},
                   "stress_2x_costs": mean([x - e["cost"] for e, x in zip(ev, net)])}
    ps = {nm: out[nm]["primary"]["p"] for nm in names}
    hl = stats2.holm(ps, 0.05, len(names)); hc = stats2.holm(ps, 0.05, m_cum)
    for nm in names:
        v = out[nm]; v["holm_lot"] = bool(hl[nm]); v["holm_cum"] = bool(hc[nm])
        c = {"holm_lot": bool(hl[nm]) and v["primary"]["mean"] > 0, "beats_null_95": v["null"]["real_percentile"] >= 0.95,
             "years_2of3": v["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values())
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and v["primary"]["mean"] > 0 and v["primary"]["p"] >= 0.05
        v["verdict"] = c
    return out


def collect(fn, half="A", procs=4):
    from multiprocessing import Pool
    with Pool(procs) as p: res = p.map(fn, universe(half))
    return [e for r in res for e in r]
