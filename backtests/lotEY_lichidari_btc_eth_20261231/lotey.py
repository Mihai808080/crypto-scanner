"""Lot EY (2026-12-31): lichidarile zilnice agregate pe BTC si ETH (Binance + Bybit + OKX + Hyperliquid, Coinalyze) -> revenire.
Reguli: preinregistrare-lotEY.md. x(D) = ln(1 + lichidari long(D) in USD), y(D) = ln(1 + lichidari short(D));
p = percentila fata de cele 180 de zile anterioare (>= 90). H1: BTC p_long >= 0,9 -> LONG BTC; H2: BTC p_short >= 0,9 -> SHORT BTC;
H3: ETH p_long >= 0,9 -> LONG ETH; H4: ETH p_short >= 0,9 -> SHORT ETH. Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv, pauza 1 zi.
Null C: 0,3 <= p <= 0,7 (potrivit pe randamentul zilei D: separa lichidarile de simpla miscare de pret)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2022-06-01")
_D = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotEY", "major.json")))


def sc(coin, k):
    return S.pct_prior({int(t): math.log(1 + v[k]) for t, v in _D[coin].items()}, 180, 90)


def mk(coin, k, d, tag, sym):
    return lambda: S.events(sc(coin, k), lambda q: q >= 0.9, lambda q: 0.3 <= q <= 0.7, d, 1, "EY-" + tag, START, sym=sym)


HYPS = {"H1": mk("BTC", 0, +1, "H1", "BTCUSDT"), "H2": mk("BTC", 1, -1, "H2", "BTCUSDT"),
        "H3": mk("ETH", 0, +1, "H3", "ETHUSDT"), "H4": mk("ETH", 1, -1, "H4", "ETHUSDT")}
RUN = ("H1", "H2", "H3", "H4")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_EY.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotEY.json"))
