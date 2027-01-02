"""Lot DZ (2026-12-31): prima / discountul GBTC fata de valoarea BTC din spate -> BTC. Reguli: preinregistrare-lotDZ.md.
Date: Yahoo GBTC (inchiderea de la 16:00 New York), sept. 2019 - 10 ian. 2024 (ziua dinaintea conversiei in ETF).
BTC pe actiune: b(t) = 0,000920 * 0,98^((t - 2023-01-01) / 365,25) (comision 2%/an; doar diferentele conteaza, nivelul se anuleaza).
prima(D) = GBTC(D) / (P_BTC(16:00 New York, D) * b(D)) - 1; x(D) = prima(D) - prima(cu 5 zile de tranzactionare inainte).
p(D) = percentila lui x fata de cele 252 de zile de tranzactionare anterioare (>= 120). H1: p >= 0,9 -> LONG BTCUSDT; H2: p <= 0,1 -> SHORT.
Intrare D+1 01:00 UTC (dupa inchiderea SUA), iesire 24h (primar), 72h descriptiv; pauza 3 zile."""
import json, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 320
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
NY = ZoneInfo("America/New_York"); START = S.ms("2020-01-01"); B0 = S.ms("2023-01-01")


def score():
    j = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotDZ", "gbtc.json")))["chart"]["result"][0]
    c, _ = S.coin("BTCUSDT"); pr = []
    for t, px in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if px is None or px <= 0: continue
        d = datetime.fromtimestamp(t, NY).date(); close_ms = int(datetime(d.year, d.month, d.day, 16, tzinfo=NY).timestamp() * 1000)
        b = c.open_at(close_ms)
        if b is None: continue
        D = int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)
        pr.append((D, px / (b * 0.000920 * 0.98 ** ((D - B0) / (365.25 * S.DAY))) - 1))
    x = {pr[i][0]: pr[i][1] - pr[i - 5][1] for i in range(5, len(pr))}
    return S.pct_prior(x, 252, 120, by_index=True)


def mk(up):
    def f():
        return S.events(score(), (lambda p: p >= 0.9) if up else (lambda p: p <= 0.1), lambda p: 0.4 <= p <= 0.6,
                        1 if up else -1, 1, "DZ-" + ("H1" if up else "H2"), START, cool_days=3)
    return f


HYPS = {"H1": mk(True), "H2": mk(False)}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_DZ.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotDZ.json"))
