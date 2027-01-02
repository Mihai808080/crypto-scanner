"""Lot EQ (2026-12-31): spread-ul de volatilitate implicita DVOL ETH - DVOL BTC (Deribit) -> pereche neutra in dolari ETH/BTC.
Reguli: preinregistrare-lotEQ.md. x(D) = DVOL ETH - DVOL BTC la sfarsitul zilei D (cache lotEN); p(D) = percentila fata de
cele 180 de zile anterioare (>= 90). H1: p >= 0,9 (frica relativa pe ETH) -> LONG ETH / SHORT BTC; H2: p <= 0,1 -> SHORT ETH /
LONG BTC (contrarian: prima de asigurare platita pe ETH se incaseaza prin randament relativ). Intrare D+1 01:00 UTC,
24h primar, 72h descriptiv, pauza 1 zi. Bani: % din capitalul total, jumatate pe fiecare picior; cost = media costurilor
celor doua picioare (comision + slippage), funding real pe ambele. Null B: zile din acelasi an, aceeasi parte a EMA200 orare
a raportului ETH/BTC; null C: 0,3 <= p <= 0,7, randamentul zilei D al raportului potrivit."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa
K = S.K

M_LOT, M_CUM = 2, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2021-03-24")


class Pair:
    """Pereche sintetica: randament = (ETH - BTC) / 2 pe capitalul total, cost si funding pe ambele picioare."""
    def __init__(self):
        self.E, self.B = K.Coin("ETHUSDT"), K.Coin("BTCUSDT"); self.sym = "ETHBTC"
        bi = self.B.idx; self.rows = []
        for r in self.E.rows:
            j = bi.get(r[0])
            if j is None: continue
            b = self.B.rows[j]; self.rows.append([r[0], r[1] / b[1], 0, 0, r[4] / b[4], 0])
        self.idx = {r[0]: i for i, r in enumerate(self.rows)}

    def open_at(self, t):
        i = self.idx.get(t); return self.rows[i][1] if i is not None else None

    def event(self, t_sig, e0, d, horizons, **extra):
        out = {}
        for c in (self.E, self.B):
            o0, liq = c.open_at(e0), c.liq(e0)
            if o0 is None or liq is None or liq < K.MIN_LIQ: return None
            out[c.sym] = (o0, liq, 2 * K.FEE + 2 * K.slip_for(liq))
        ev = {"symbol": self.sym, "t": t_sig, "e0": e0, "dir": d, "liq": min(v[1] for v in out.values()),
              "cost": (out["ETHUSDT"][2] + out["BTCUSDT"][2]) / 2}
        for nm, h in horizons.items():
            uu = {}
            for c in (self.E, self.B):
                o1 = c.open_at(e0 + h)
                if o1 is None: return None
                uu[c.sym] = (o1 / out[c.sym][0] - 1, c.fund_long(e0, e0 + h))
            u = (uu["ETHUSDT"][0] - uu["BTCUSDT"][0]) / 2; f = (uu["ETHUSDT"][1] - uu["BTCUSDT"][1]) / 2
            ev["u" + nm], ev["f" + nm], ev["r" + nm] = u, f, d * (u + f)
        ev.update(extra)
        return ev


def install():
    if "ETHBTC" not in S._C:
        p = Pair(); S._C["ETHBTC"] = (p, S.ema([r[4] for r in p.rows]))


def score():
    L = lambda c: {S.ms(k): r[0] for k, r in json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotEN", c + ".json"))).items() if r and r[0]}
    e, b = L("ETH"), L("BTC")
    return S.pct_prior({D: e[D] - b[D] for D in e if D in b}, 180, 90)


def mk(is_ev, d, tag):
    def f():
        install()
        return S.events(score(), is_ev, lambda q: 0.3 <= q <= 0.7, d, 1, "EQ-" + tag, START, cool_days=1, sym="ETHBTC")
    return f


HYPS = {"H1": mk(lambda q: q >= 0.9, +1, "H1"), "H2": mk(lambda q: q <= 0.1, -1, "H2")}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_EQ.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotEQ.json"))
