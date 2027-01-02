"""Lot FR (2026-12-31, idee proprie, sursa noua): tonul stirilor despre bitcoin (GDELT DOC 2.0, timelinetone, zilnic) -> BTC/ETH.
Reguli: preinregistrare-lotFR.md. Ton(D) = tonul mediu al articolelor cu "bitcoin" din ziua UTC D. Procentila fata de cele 90 de zile
anterioare (min. 60). H1: ton <= p10 (stiri foarte negative) -> LONG (contrarian); H2: ton >= p90 (foarte pozitive) -> SHORT.
Intrare D+1 01:00 UTC, BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 1 zi. Volumul de stiri nu se testeaza (= BY, atentia).
Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile cu p in [0,4; 0,6], potrivite pe randamentul zilei."""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFR"); START = S.ms("2020-06-01")


def score():
    x = {}
    for f in sorted(glob.glob(os.path.join(CD, "timelinetone_*.json"))):
        for p in json.load(open(f))["timeline"][0]["data"]:
            x[S.ms(p["date"][:4] + "-" + p["date"][4:6] + "-" + p["date"][6:8])] = p["value"]
    return S.pct_prior(x, 90, 60)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v <= 0.1) if hk == "H1" else (lambda v: v >= 0.9)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, 1 if hk == "H1" else -1, 1, f"FR-{hk}", START, cool_days=1, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_FR.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFR.json"))
