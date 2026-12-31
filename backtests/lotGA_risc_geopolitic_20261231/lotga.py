"""Lot GA (2026-12-31, idee proprie, sursa noua): riscul geopolitic (indicele zilnic GPR, Caldara & Iacoviello) -> BTC/ETH.
Literatura: Aysan, Demir, Gozgor & Lau (2019): GPR are putere predictiva asupra randamentelor bitcoin (efect negativ asupra randamentelor).
Reguli: preinregistrare-lotGA.md. G7(D) = GPRD_MA7 (media pe 7 zile a indicelui zilnic, din fisier); p(D) = procentila fata de cele 90 de zile
anterioare (min. 60). H1: p >= 0,9 (varf de risc geopolitic) -> SHORT; H2: p <= 0,1 (calm geopolitic) -> LONG. Intrare D+2 00:00 UTC,
BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 3 zile. Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200).
Null C: zile cu p in [0,4; 0,6], potrivite pe randamentul zilei."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotGA"); START = S.ms("2020-06-01")


def score():
    import pandas as pd
    d = pd.read_excel(os.path.join(CD, "gpr_daily.xls"))
    g = {}
    for day, v in zip(d["DAY"], d["GPRD_MA7"]):
        if v == v: s = str(int(day)); g[S.ms(f"{s[:4]}-{s[4:6]}-{s[6:8]}")] = float(v)
    return S.pct_prior(g, 90, 60)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, -1 if hk == "H1" else 1, 24, f"GA-{hk}", START, cool_days=3, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_GA.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotGA.json"))
