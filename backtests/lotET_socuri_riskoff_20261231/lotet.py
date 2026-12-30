"""Lot ET (2026-12-31): socuri risk-off din alte piete -> SHORT BTC 24h (contagiune prin reducerea levierului). Reguli: preinregistrare-lotET.md.
H1: aprecierea brusca a yenului (lichidarea carry-trade-ului): x(D) = ln(USDJPY inchidere D / D-1), Yahoo JPY=X, bara zilei UTC;
    p(D) = percentila fata de cele 252 de zile de tranzactionare anterioare (>= 200); p <= 0,10 -> SHORT BTC.
H2: stres pe credit: x(D) = ln(HYG adjclose D / D-1) (ETF de obligatiuni high-yield, ajustat pentru dividende), aceeasi percentila;
    p <= 0,10 -> SHORT BTC.
Intrare D+1 01:00 UTC (dupa inchiderea zilei FX si a sedintei SUA), 24h primar, 72h descriptiv, pauza 1 zi. Null C: 0,3 <= p <= 0,7."""
import json, math, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotET")


def series(name, adj):
    j = json.load(open(os.path.join(CD, name + ".json")))["chart"]["result"][0]
    px = j["indicators"]["adjclose"][0]["adjclose"] if adj else j["indicators"]["quote"][0]["close"]
    out = {}
    for t, c in zip(j["timestamp"], px):
        if c is not None and c > 0:
            d = datetime.fromtimestamp(t, timezone.utc).date(); out[S.ms(d.isoformat())] = c
    ks = sorted(out); x = {ks[i]: math.log(out[ks[i]] / out[ks[i - 1]]) for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
    return S.pct_prior(x, 252, 200, by_index=True)


def mk(name, adj, tag):
    def f():
        return S.events(series(name, adj), lambda q: q <= 0.10, lambda q: 0.3 <= q <= 0.7, -1, 1, "ET-" + tag, START, cool_days=1, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("jpy", False, "H1"), "H2": mk("hyg", True, "H2")}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_ET.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotET.json"))
