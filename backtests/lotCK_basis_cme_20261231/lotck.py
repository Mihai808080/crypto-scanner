"""Lot CK (2026-12-31): basis-ul anualizat CME BTC (front-month vs spot) -> randamentul BTC pe 24h/72h.
Reguli: preinregistrare-lotCK.md. Date: Yahoo BTC=F (bara zilnica = pretul de decontare CME de la 15:00 Chicago, verificat empiric);
spot = open-ul orei Binance BTCUSDT de la 15:00 Chicago a aceleiasi zile. Intrare D+1 01:00 UTC (>= 4h dupa decontare)."""
import json, os, sys, calendar
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigcore as S  # noqa

M_LOT, M_CUM = 2, 230
RUN_HYPS = ("H1", "H2")
CACHE = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCK", "yahoo_btcf.json")
NY, CHI = ZoneInfo("America/New_York"), ZoneInfo("America/Chicago")


def last_friday(y, m):
    d = date(y, m, calendar.monthrange(y, m)[1])
    while d.weekday() != 4: d -= timedelta(days=1)
    return d


def front_expiry(D):
    e = last_friday(D.year, D.month)
    if D >= e:  # in ziua expirarii contractul lunii expira la 16:00 Londra; inchiderea Yahoo e deja pe luna urmatoare
        y, m = (D.year + (D.month == 12), D.month % 12 + 1); e = last_friday(y, m)
    return e


def basis_series():
    j = json.load(open(CACHE, encoding="utf-8"))["chart"]["result"][0]
    ts, cl = j["timestamp"], j["indicators"]["quote"][0]["close"]
    c, _ = S.btc(); out = {}
    for t, F in zip(ts, cl):
        if F is None: continue
        D = datetime.fromtimestamp(t, NY).date()
        tc = datetime(D.year, D.month, D.day, 15, tzinfo=CHI).astimezone(timezone.utc)
        sp = c.open_at(int(tc.timestamp() * 1000))
        dte = (front_expiry(D) - D).days
        if sp is None or dte < 7: continue
        key = int(datetime(D.year, D.month, D.day, tzinfo=timezone.utc).timestamp() * 1000)
        if key >= int(tc.timestamp() * 1000): continue
        out[key] = (F / sp - 1) * 365 / dte
    return out


def score():
    b = basis_series(); ks = sorted(b); dev = {}
    for i, k in enumerate(ks):
        prev = sorted(b[x] for x in ks[max(0, i - 30):i])
        if len(prev) >= 20: dev[k] = b[k] - prev[len(prev) // 2]
    return S.pct_prior(dev, 120, 60, by_index=True)


_SC = {}
def sc():
    if "s" not in _SC: _SC["s"] = score()
    return _SC["s"]


START = S.ms("2020-01-01"); NORM = lambda p: 0.25 <= p <= 0.75
HYPS = {"H1": lambda: S.events(sc(), lambda p: p >= 0.9, NORM, -1, 1, "CK-H1", START),
        "H2": lambda: S.events(sc(), lambda p: p <= 0.1, NORM, +1, 1, "CK-H2", START)}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1:] == ["mde"]:
        b = basis_series(); yrs = {}
        for k, v in b.items(): yrs.setdefault(S.YEAR(k), []).append(v)
        print("basis zile", len(b), {y: (len(v), round(sorted(v)[len(v) // 2], 3)) for y, v in sorted(yrs.items())})
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_CK.json"))
    elif sys.argv[1:] == ["run"]:
        S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(here, "results_lotCK.json"))
