"""Lot HR (2027-01-01): cascada de lichidare / capitulare orara pe perpetuele Binance BTCUSDT si ETHUSDT. Reguli: preinregistrare-lotHR.md.
Bara orara t: range = h - l; umbra de jos = min(o,c) - l; umbra de sus = h - max(o,c).
pV = percentila quote_vol(t) fata de cele 720 de ore anterioare (>= 500).
OI in monede = sum_open_interest_value (ultima valoare din ora, cache lotCQ) / close(t); dOI(t) = OI(t)/OI(t-1h) - 1; pO = percentila (720h, >= 500).
Eveniment 'cascada': pV >= 0,90 si pO <= 0,10 si dOI < 0.
  JOS (lichidari long, umbra de jos >= 50% din range): H1/H5 -> LONG (revenire), H2/H6 -> SHORT (continuare)
  SUS (lichidari short, umbra de sus >= 50% din range): H3/H7 -> SHORT (revenire), H4/H8 -> LONG (continuare)
H1-H4 pe 4h (pauza 4h), H5-H8 pe 24h (pauza 24h). Intrare la open-ul barei urmatoare. BTC si ETH impreuna.
Null C: ore cu 0,3 <= pV <= 0,7 si 0,3 <= pO <= 0,7, randamentul barei-semnal potrivit."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotHO_*"))[0])
import sigh  # noqa
S = sigh.S; H = S.H
M_LOT, M_CUM = 8, 500
S.HZ = {"4": 4 * H, "24": 24 * H}
S.PRIMS = {**{h: "4" for h in ("H1", "H2", "H3", "H4")}, **{h: "24" for h in ("H5", "H6", "H7", "H8")}}
START = S.ms("2022-01-01"); SYMS = ("BTCUSDT", "ETHUSDT"); _P = {}
OI = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCQ", "oi")


def prep(sym):
    if sym not in _P:
        c, _ = S.coin(sym); R, idx = c.rows, c.idx
        oi = {int(k): v for k, v in json.load(open(os.path.join(OI, sym + ".json")))["oi"].items() if v}
        coins = {t: oi[t] / R[idx[t]][4] for t in oi if t in idx and R[idx[t]][4] > 0}
        dO = {t: coins[t] / coins[t - H] - 1 for t in coins if t - H in coins}
        vol = {r[0]: r[5] for r in R if r[5] > 0}
        pV, pO = sigh.pct_prior_h(vol, 720, 500), sigh.pct_prior_h(dO, 720, 500)
        sc = {}
        for t in pO:
            if t not in pV: continue
            o, h, l, cl = R[idx[t]][1:5]; rg = h - l
            lo = (min(o, cl) - l) / rg if rg > 0 else 0.0; up = (h - max(o, cl)) / rg if rg > 0 else 0.0
            sc[t] = (pV[t], pO[t], dO[t], lo, up)
        _P[sym] = sc
    return _P[sym]


CASC = lambda v: v[0] >= 0.90 and v[1] <= 0.10 and v[2] < 0
JOS = lambda v: CASC(v) and v[3] >= 0.5
SUS = lambda v: CASC(v) and v[4] >= 0.5
NORM = lambda v: 0.3 <= v[0] <= 0.7 and 0.3 <= v[1] <= 0.7


def mk(tag, is_ev, d, cool):
    return sigh.pooled(SYMS, lambda s: sigh.events_h(prep(s), is_ev, NORM, lambda t: d, "HR-" + tag, START, cool, s))


HYPS = {"H1": mk("H1", JOS, +1, 4), "H2": mk("H2", JOS, -1, 4), "H3": mk("H3", SUS, -1, 4), "H4": mk("H4", SUS, +1, 4),
        "H5": mk("H5", JOS, +1, 24), "H6": mk("H6", JOS, -1, 24), "H7": mk("H7", SUS, -1, 24), "H8": mk("H8", SUS, +1, 24)}

if __name__ == "__main__":
    if sys.argv[1] == "mde":
        S.NNULL = 0; S.NCTL = 0  # puterea nu foloseste null-urile
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HR.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHR.json"))
