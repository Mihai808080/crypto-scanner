"""Lot DR (2026-12-31): pozitiile pe marja Bitfinex BTC (stats1 pos.size, long / short) -> BTC. Reguli: preinregistrare-lotDR.md.
L(d), S(d) = prima valoare 1m din 00:00-00:10 UTC a zilei d (fetch_bfx.py). dL7 = ln(L(d)/L(d-7)); p = percentila fata de cele 365 de zile
anterioare (>= 300). H1: p(dL7) >= 0,9 -> LONG BTCUSDT; H2: p(dS7) >= 0,9 -> SHORT BTCUSDT. Intrare d 01:00 UTC, iesire 72h (primar), 24h descriptiv,
pauza 3 zile. Null B: motorul comun; null C: zile cu p intre 0,4 si 0,6 ale aceleiasi serii, potrivite pe randamentul zilei d-1."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 320
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"
START = S.ms("2020-01-01")
C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotDR")


def score(side):
    d = json.load(open(os.path.join(C, f"bfx_tBTCUSD_{side}.json")))
    v = {int(k): x for k, x in d.items() if not k.startswith("_") and x and x > 0}
    dl = {D: math.log(v[D] / v[D - 7 * S.DAY]) for D in v if D - 7 * S.DAY in v}
    p = S.pct_prior(dl, 365, 300)
    return {D - S.DAY: q for D, q in p.items()}  # cheia = ziua d-1, intrarea = d-1 + 1 zi + 1h = d 01:00


def mk(side, d):
    def f():
        return S.events(score(side), lambda q: q >= 0.9, lambda q: 0.4 <= q <= 0.6, d, 1, f"DR-{side}", START, cool_days=3)
    return f


HYPS = {"H1": mk("long", 1), "H2": mk("short", -1)}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_DR.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotDR.json"))
