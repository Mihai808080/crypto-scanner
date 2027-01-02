"""Lot FM (2026-12-31, idee proprie, sursa noua): vremea (efectul de dispozitie, Hirshleifer-Shumway 2003) -> BTC/ETH.
Reguli: preinregistrare-lotFM.md. Date: Open-Meteo archive (gratuit, fara cheie), nebulozitate medie zilnica (cloud_cover_mean)
in ora locala, Seul (37.57N, 126.98E) si New York (40.71N, 74.01W). Desezonalizare: procentila zilei D fata de cele 30 de zile
anterioare (min. 25). H1 Seul innorat (p >= 0,8) -> SHORT; H2 Seul senin (p <= 0,2) -> LONG; H3/H4 la fel pentru New York.
Intrare dupa ziua locala: Seul D+1 00:00 KST = D 15:00 UTC; New York D+1 05:00 UTC. BTCUSDT + ETHUSDT, primar 24h, 72h descriptiv.
Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile cu p in [0,4; 0,6], potrivite pe randamentul zilei."""
import json, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
CDIR = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFM")
START = S.ms("2020-06-01")
OFF = {"seoul": -9, "newyork": 5}


def cloud(city):
    d = json.load(open(os.path.join(CDIR, city + ".json")))["daily"]
    x = {S.ms(t): v for t, v in zip(d["time"], d["cloud_cover_mean"]) if v is not None}
    return S.pct_prior(x, 30, 25)


def build(city, hi):
    sc = cloud(city); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        e, _ = S.events(sc, (lambda v: v >= 0.8) if hi else (lambda v: v <= 0.2), lambda v: 0.4 <= v <= 0.6,
                        -1 if hi else 1, OFF[city], f"FM-{city}-{hi}", START, cool_days=1, sym=sym)
        for x in e: x["sym"] = sym
        ev += e
    return ev, {"city": city, "cloudy": hi, "events": len(ev), "zile_semnal": sum(1 for D, v in sc.items() if D >= START and ((v >= 0.8) if hi else (v <= 0.2)))}


HYPS = {"H1": lambda: build("seoul", True), "H2": lambda: build("seoul", False),
        "H3": lambda: build("newyork", True), "H4": lambda: build("newyork", False)}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, M_LOT, M_CUM, os.path.join(here, "mde_FM.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFM.json"))
