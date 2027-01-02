"""Lot DU (2026-12-31): aurul in zilele de soc macro -> BTC/ETH. Reguli: preinregistrare-lotDU.md.
Zi de soc D (zi de tranzactionare la New York): |r S&P 500 (^GSPC, inchidere la inchidere)| >= 2%. Directia = semnul
randamentului aurului (GC=F) in aceeasi zi D. H1: pozitie BTCUSDT + ETHUSDT in directia aurului, intrare D+1 01:00 UTC
(dupa inchiderea SUA), iesire 24h (primar). Null B: zile aleatoare (acelasi an, aceeasi parte a EMA200, acelasi sens).
Null C: zile fara soc (|S&P| < 1%) cu aurul in acelasi sens, potrivite pe randamentul monedei in ziua D."""
import json, math, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 1, 320
CDIR = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotDU")
NY = ZoneInfo("America/New_York")
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2020-01-01"); SHOCK, CALM = 0.02, 0.01
key = lambda d: int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)


def yahoo(name):
    j = json.load(open(os.path.join(CDIR, name + ".json"), encoding="utf-8"))["chart"]["result"][0]
    out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0: out[key(datetime.fromtimestamp(t, NY).date())] = c
    return out


def score():
    g, x = yahoo("gold"), yahoo("spx"); ks = sorted(set(g) & set(x))
    return {ks[i]: (x[ks[i]] / x[ks[i - 1]] - 1, g[ks[i]] / g[ks[i - 1]] - 1) for i in range(1, len(ks))}


def h1():
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        for d in (1, -1):
            e, _ = S.events(sc, lambda v, d=d: abs(v[0]) >= SHOCK and d * v[1] > 0, lambda v, d=d: abs(v[0]) < CALM and d * v[1] > 0,
                            d, 1, f"DU-H1-{d}", START, cool_days=1, sym=sym)
            for x in e: x["sym"] = sym; x["spx"] = x["s"][0]; x["gold"] = x["s"][1]
            ev += e
    info = {"shock_days_total": sum(1 for D, v in sc.items() if abs(v[0]) >= SHOCK and D >= START), "events": len(ev),
            "BTC": sum(1 for x in ev if x["sym"] == "BTCUSDT"), "ETH": sum(1 for x in ev if x["sym"] == "ETHUSDT"),
            "gold_up": sum(1 for x in ev if x["dir"] == 1)}
    return ev, info


HYPS = {"H1": h1}
RUN = ("H1",)

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mde_DU.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_lotDU.json"))
