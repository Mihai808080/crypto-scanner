"""Lot EP (2026-12-31): confirmarea lotului CB (salt zilnic de volatilitate implicita -> LONG 24h) pe date nevazute: DVOL Deribit,
mar. 2021 - 19 iun. 2023 (inainte de arhiva BVOL Binance folosita in CB). Reguli: preinregistrare-lotEP.md; regula CB neschimbata:
x(D) = ln(DVOL sfarsit D / DVOL sfarsit D-1); p(D) = proportia din cele 90 de zile anterioare (>= 60) cu x < x(D).
H1: BTC p >= 0,9 -> LONG BTCUSDT; H2: ETH p >= 0,9 -> LONG ETHUSDT. Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv, pauza 1 zi.
Null C: 0,25 <= p <= 0,75 (CB); null B: sig2."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2021-03-24"); END = S.ms("2023-06-19")


def score(cur):
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotEN", cur + ".json")))
    v = {S.ms(k): r[0] for k, r in d.items() if r and r[0] and r[0] > 0}
    x = {D: math.log(v[D] / v[D - S.DAY]) for D in v if D - S.DAY in v}
    p = S.pct_prior(x, 90, 60)
    return {D: q for D, q in p.items() if D <= END}


def mk(cur, sym, tag):
    def f():
        return S.events(score(cur), lambda q: q >= 0.9, lambda q: 0.25 <= q <= 0.75, +1, 1, "EP-" + tag, START, cool_days=1, sym=sym)
    return f


HYPS = {"H1": mk("BTC", "BTCUSDT", "H1"), "H2": mk("ETH", "ETHUSDT", "H2")}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_EP.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotEP.json"))
