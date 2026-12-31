"""Lot FY (2026-12-31, idee proprie, sursa noua): socurile cursului yuanului (USD/CNY, Yahoo CNY=X) -> BTC/ETH (ipoteza fugii de capital chinez).
Reguli: preinregistrare-lotFY.md. x(D) = ln(USDCNY inchidere D / D-1), bara zilei UTC; p(D) = percentila fata de cele 252 de zile de
tranzactionare anterioare (>= 200). H1: p >= 0,90 (yuanul se devalorizeaza brusc) -> LONG; H2: p <= 0,10 (yuanul se apreciaza brusc) -> SHORT.
Intrare D+1 01:00 UTC, BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 2 zile. Null B: zile aleatoare (acelasi an, > 14 zile,
aceeasi parte a EMA200). Null C: 0,3 <= p <= 0,7, potrivite pe randamentul zilei."""
import json, math, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFY"); START = S.ms("2020-06-01")


def score():
    j = json.load(open(os.path.join(CD, "CNY.json")))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0:
            d = datetime.fromtimestamp(t, timezone.utc).date(); out[S.ms(d.isoformat())] = c
    ks = sorted(out); x = {ks[i]: math.log(out[ks[i]] / out[ks[i - 1]]) for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
    return S.pct_prior(x, 252, 200, by_index=True)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
        e, _ = S.events(sc, f, lambda v: 0.3 <= v <= 0.7, 1 if hk == "H1" else -1, 1, f"FY-{hk}", START, cool_days=2, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_FY.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFY.json"))
