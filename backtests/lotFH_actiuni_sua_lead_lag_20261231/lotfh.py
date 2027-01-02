"""Lot FH (2026-12-31, idee Mihai): lead-lag actiuni SUA -> crypto. Reguli: preinregistrare-lotFH.md.
Zi D = zi de tranzactionare la New York. x(D) = inchidere D / inchidere zi anterioara - 1 (Yahoo, ajustat la split-uri).
Eveniment: |x(D)| >= percentila 80 a |x| pe cele 252 de zile de tranzactionare anterioare (minimum 120). Directia = semnul lui x(D).
Intrare la prima ora UTC intreaga dupa inchiderea SUA + 1h (16:00 New York -> 21:00 / 22:00 UTC), iesire 24h (primar) si 72h (descriptiv).
H1: NVDA -> cosul tokenilor AI (lista fixa, medie egala, >= 3 membri lichizi), de la 2023-01-01.
H2: COIN -> cosul larg (20 de monede mari, lista fixa, medie egala, >= 10 membri lichizi), de la listarea COIN (2021-04).
Null B (sig2): zile aleatoare din acelasi an, la > 14 zile, aceeasi parte a EMA200 a indicelui cosului, aceeasi directie.
Null C: zile linistite (|x| < percentila 50) cu acelasi semn al lui x, potrivite pe randamentul cosului in ziua D."""
import bisect, json, os, sys, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
K = S.K

M_LOT, M_CUM = 1, 400  # H1 sarit la putere (MDE 2,30%), ramane doar H2
CDIR = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFH"); os.makedirs(CDIR, exist_ok=True)
NY = ZoneInfo("America/New_York"); H, DAY = S.H, S.DAY
S.HZ = {"24": 24 * H, "72": 72 * H}; S.PRIM = "24"
AI = ["FET", "AGIX", "OCEAN", "RNDR", "RENDER", "TAO", "WLD", "ARKM", "NMR", "CTXC", "PHB", "AI", "NFP", "IO", "AKT",
      "VIRTUAL", "AIXBT", "AI16Z", "GRASS"]
BROAD = ["BTC", "ETH", "BNB", "SOL", "XRP", "ADA", "DOGE", "AVAX", "DOT", "LINK", "LTC", "BCH", "TRX", "MATIC", "ATOM",
         "ETC", "XLM", "UNI", "FIL", "NEAR"]
PCT_EV, PCT_CALM, WIN, MINW = 0.80, 0.50, 252, 120


def yahoo(tk):
    p = os.path.join(CDIR, tk + ".json")
    if not os.path.exists(p):
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{tk}?period1=1577836800&period2=1798761600&interval=1d"
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
            open(p, "wb").write(r.read())
    j = json.load(open(p, encoding="utf-8"))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0:
            d = datetime.fromtimestamp(t, NY).date()
            out[int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)] = c
    return out


def close_off(D):
    """ore dupa D+1 00:00 UTC: inchiderea SUA (16:00 NY) + 1h, rotunjit la ora intreaga UTC."""
    d = datetime.fromtimestamp(D / 1000, timezone.utc).date()
    c = datetime(d.year, d.month, d.day, 16, 0, tzinfo=NY).astimezone(timezone.utc)
    return c.hour + 1 - 24


def score(tk):
    px = yahoo(tk); ks = sorted(px); x = [px[ks[i]] / px[ks[i - 1]] - 1 for i in range(1, len(ks))]; sc = {}
    for i in range(1, len(x)):
        prev = sorted(abs(v) for v in x[max(0, i - WIN):i])
        if len(prev) < MINW: continue
        sc[ks[i + 1]] = (x[i], bisect.bisect_left(prev, abs(x[i])) / len(prev))
    return sc


class Basket:
    """Cos cu medie egala; .rows = indice orar (open, close), .event = media evenimentelor membrilor lichizi."""
    def __init__(self, names, minm):
        self.m = []
        for n in names:
            try:
                c = K.Coin(n + "USDT")
                if c.rows: self.m.append(c)
            except Exception as e:
                print("lipsa", n, type(e).__name__, flush=True)
        self.minm = minm; ts = sorted({r[0] for c in self.m for r in c.rows}); lvl = 1.0; self.rows = []
        for t in ts:
            rs = [c.rows[c.idx[t]][4] / c.rows[c.idx[t]][1] - 1 for c in self.m if t in c.idx and c.rows[c.idx[t]][1] > 0]
            o = lvl
            if rs: lvl *= 1 + sum(rs) / len(rs)
            self.rows.append([t, o, 0, 0, lvl, len(rs)])
        self.idx = {r[0]: i for i, r in enumerate(self.rows)}

    def open_at(self, t):
        i = self.idx.get(t); return self.rows[i][1] if i is not None else None

    def event(self, t_sig, e0, d, hz):
        es = [e for e in (c.event(t_sig, e0, d, hz) for c in self.m) if e]
        if len(es) < self.minm: return None
        out = {"symbol": "COS", "t": t_sig, "e0": e0, "dir": d, "n_mem": len(es), "cost": K.mean([e["cost"] for e in es])}
        for nm in hz:
            u, f = K.mean([e["u" + nm] for e in es]), K.mean([e["f" + nm] for e in es])
            out["u" + nm], out["f" + nm], out["r" + nm] = u, f, d * (u + f)
        return out


def run_h(tk, names, minm, start, tag):
    b = Basket(names, minm); S._C["COS_" + tag] = (b, S.ema([r[4] for r in b.rows]))
    sc = score(tk); ev = []
    for d in (1, -1):
        e, _ = S.events(sc, lambda v, d=d: v[1] >= PCT_EV and d * v[0] > 0, lambda v, d=d: v[1] < PCT_CALM and d * v[0] > 0,
                        d, close_off, f"FH-{tag}-{d}", start, cool_days=1, sym="COS_" + tag)
        for z in e: z["x"] = z["s"][0]
        ev += e
    return ev, {"days_scored": len(sc), "events": len(ev), "up": sum(1 for z in ev if z["dir"] == 1),
                "members": [c.sym for c in b.m], "mean_members": K.mean([z["n_mem"] for z in ev]) if ev else 0}


def h1(): return run_h("NVDA", AI, 3, S.ms("2023-01-01"), "H1")
def h2(): return run_h("COIN", BROAD, 10, S.ms("2021-04-14"), "H2")


_orig = S.coin
S.coin = lambda sym="BTCUSDT": S._C[sym] if sym in S._C else _orig(sym)
HYPS = {"H1": h1, "H2": h2}
RUN = ("H1", "H2")

if __name__ == "__main__":
    for h in sys.argv[2:]: HYPS.pop(h, None)
    RUN = tuple(h for h in RUN if h in HYPS)
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_FH.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(HERE, "results_lotFH.json"))
