"""Lot HO (2027-01-01): dezechilibrul taker orar extrem pe perpetuele Binance BTCUSDT si ETHUSDT. Reguli: preinregistrare-lotHO.md.
q(t) = taker_buy_quote / quote_vol al barei de 1h; p(t) = percentila lui q(t) fata de cele 720 de ore anterioare (>= 500).
Cumparare extrema: p >= 0,90; vanzare extrema: p <= 0,10. Intrare la open-ul barei urmatoare.
H1/H2/H3/H4 pe 4h (pauza 4h), H5/H6/H7/H8 pe 24h (pauza 24h):
  H1/H5 cumparare extrema -> LONG (continuare)   H2/H6 cumparare extrema -> SHORT (revenire)
  H3/H7 vanzare extrema   -> SHORT (continuare)  H4/H8 vanzare extrema   -> LONG (revenire)
BTC si ETH puse impreuna in fiecare ipoteza. Null C: 0,3 <= p <= 0,7, randamentul barei-semnal potrivit."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sigh  # noqa
S = sigh.S
M_LOT, M_CUM = 8, 500
S.HZ = {"4": 4 * S.H, "24": 24 * S.H}
S.PRIMS = {**{h: "4" for h in ("H1", "H2", "H3", "H4")}, **{h: "24" for h in ("H5", "H6", "H7", "H8")}}
START = S.ms("2020-02-01"); SYMS = ("BTCUSDT", "ETHUSDT"); _P = {}


def score(sym):
    if sym not in _P:
        c, _ = S.coin(sym); q = {r[0]: r[6] / r[5] for r in c.rows if r[5] > 0}
        _P[sym] = sigh.pct_prior_h(q, 720, 500)
    return _P[sym]


def mk(tag, is_ev, d, cool):
    return sigh.pooled(SYMS, lambda s: sigh.events_h(score(s), is_ev, lambda q: 0.3 <= q <= 0.7, lambda t: d, "HO-" + tag, START, cool, s))


BUY, SELL = (lambda q: q >= 0.90), (lambda q: q <= 0.10)
HYPS = {"H1": mk("H1", BUY, +1, 4), "H2": mk("H2", BUY, -1, 4), "H3": mk("H3", SELL, -1, 4), "H4": mk("H4", SELL, +1, 4),
        "H5": mk("H5", BUY, +1, 24), "H6": mk("H6", BUY, -1, 24), "H7": mk("H7", SELL, -1, 24), "H8": mk("H8", SELL, +1, 24)}

if __name__ == "__main__":
    if sys.argv[1] == "mde":
        S.NNULL = 0; S.NCTL = 0  # puterea nu foloseste null-urile
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HO.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHO.json"))
