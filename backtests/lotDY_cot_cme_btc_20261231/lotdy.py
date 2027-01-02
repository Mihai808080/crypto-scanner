"""Lot DY (2026-12-31): pozitionarea din raportul CFTC COT (Traders in Financial Futures) pe CME Bitcoin -> BTC. Reguli: preinregistrare-lotDY.md.
Date: publicreporting.cftc.gov (TFF futures only, cod 133741), saptamanal, pozitii de marti, publicate vineri 15:30 New York.
Intrare: prima luni 21:00 UTC aflata la >= 6 zile dupa data raportului (dupa orice publicare intarziata de sarbatori).
Exclus: rapoartele din 30 sept. 2025 - 31 ian. 2026 (shutdown SUA, publicate cu intarziere de saptamani).
x = schimbarea saptamanala a pozitiei nete a grupului (long - short) / open interest. H1: asset managers, H2: leveraged funds;
x > 0 -> LONG BTCUSDT, x < 0 -> SHORT, iesire 72h (primar), 24h descriptiv. Null B: alte luni 21:00 din acelasi an (aceeasi parte EMA200,
acelasi sens). Null C: saptamani cu |x| in treimea de jos fata de ultimele 52 de rapoarte, acelasi sens, potrivite pe randamentul duminicii."""
import json, os, sys
from datetime import date, datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 320
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"
START = S.ms("2019-10-01"); EXCL = (date(2025, 9, 30), date(2026, 1, 31))
GRP = {"H1": "asset_mgr", "H2": "lev_money"}


def rows():
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotDY", "tff_btc.json")))
    return sorted(d, key=lambda r: r["report_date_as_yyyy_mm_dd"])


def score(grp):
    R = rows(); sh = []
    for r in R:
        oi = float(r["open_interest_all"])
        if oi > 0: sh.append((date.fromisoformat(r["report_date_as_yyyy_mm_dd"][:10]), (float(r[grp + "_positions_long"] + "") - float(r[grp + "_positions_short"])) / oi))
    x = {}
    for (d0, s0), (d1, s1) in zip(sh, sh[1:]):
        if EXCL[0] <= d1 <= EXCL[1]: continue
        e = d1 + timedelta(days=6)
        while e.weekday() != 0: e += timedelta(days=1)
        D = int(datetime(e.year, e.month, e.day, tzinfo=timezone.utc).timestamp() * 1000) - S.DAY  # duminica 00:00; intrarea D + 1 zi + 21h
        x[D] = s1 - s0
    ks = sorted(x); ax = {k: abs(x[k]) for k in ks}
    pw = S.pct_prior(ax, 52, 26, by_index=True)
    return {k: (x[k], pw.get(k)) for k in ks}


def mk(h):
    def f():
        sc = score(GRP[h]); ev = []
        for d in (1, -1):
            e, _ = S.events(sc, lambda v, d=d: d * v[0] > 0, lambda v: v[1] is not None and v[1] <= 1 / 3, d, 21, f"DY-{h}-{d}", START, cool_days=1)
            ev += e
        ev.sort(key=lambda e: e["t"])
        return ev, {"weeks": len(sc), "events": len(ev), "long": sum(1 for e in ev if e["dir"] == 1)}
    return f


HYPS = {h: mk(h) for h in GRP}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_DY.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotDY.json"))
