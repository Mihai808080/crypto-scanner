"""Lot EO (2026-12-31): funding-ul Deribit mult peste Binance -> LONG (directia observata in BL pe Bybit, testata in BJ H3 pe Hyperliquid),
pe BTC si ETH. Reguli: preinregistrare-lotEO.md.
s(D) = media zilei D a funding-ului orar Deribit exprimat pe 8h (interest_8h) - media ratelor Binance pe 8h decontate in ziua D.
z(D) = (s(D) - media celor 30 de zile anterioare) / abaterea lor standard (>= 20 de zile). H1: BTC z >= 2,5 -> LONG BTCUSDT;
H2: ETH z >= 2,5 -> LONG ETHUSDT. Intrare D+1 01:00 UTC, 72h primar (ca BJ H3), 24h descriptiv, pauza 3 zile. Null C: |z| <= 1."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"
START = S.ms("2020-03-01")


def spread(cur, sym):
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotEO", cur + ".json")))
    der = {}
    for t, v in d:
        if v is not None: der.setdefault(t // S.DAY * S.DAY, []).append(v)
    bn = {}
    for t, r in S.K.data.funding(sym): bn.setdefault(t // S.DAY * S.DAY, []).append(r)
    return {D: sum(v) / len(v) - sum(bn[D]) / len(bn[D]) for D, v in der.items() if len(v) >= 20 and D in bn}


def mk(cur, sym, tag):
    def f():
        return S.events(S.z_prior(spread(cur, sym), 30, 20), lambda z: z >= 2.5, lambda z: abs(z) <= 1, +1, 1, "EO-" + tag, START, cool_days=3, sym=sym)
    return f


HYPS = {"H1": mk("BTC", "BTCUSDT", "H1"), "H2": mk("ETH", "ETHUSDT", "H2")}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_EO.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotEO.json"))
