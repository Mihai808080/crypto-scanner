"""Lot EL (2026-12-31): rata de imprumut pe marja Bitfinex (cererea de levier) -> BTC. Reguli: preinregistrare-lotEL.md.
Date: API public Bitfinex, candles trade:1D:f<X>:a30:p2:p30 (rata zilnica agregata pe perioade 2-30 de zile), inchiderea zilei D (UTC).
r(D) = inchiderea; q(D) = percentila fata de cele 365 de zile anterioare (>= 300).
H1: fUSD q >= 0,9 (USD imprumutat scump = longuri pe levier aglomerate) -> SHORT BTCUSDT.
H2: fBTC q >= 0,9 (BTC imprumutat scump = shorturi aglomerate) -> LONG BTCUSDT.
Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv; pauza 3 zile. Null B: sig2; null C: zile cu 0,4 <= q <= 0,6."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 320
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2019-12-01")


def score(x):
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotEL", x + ".json")))
    a = {r[0] // S.DAY * S.DAY: r[2] for r in d if r[2] is not None and r[2] > 0}
    return S.pct_prior(a, 365, 300)


def mk(x, d, tag):
    def f():
        return S.events(score(x), lambda q: q >= 0.9, lambda q: 0.4 <= q <= 0.6, d, 1, "EL-" + tag, START, cool_days=3, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("usd", -1, "H1"), "H2": mk("btc", 1, "H2")}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_EL.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotEL.json"))
