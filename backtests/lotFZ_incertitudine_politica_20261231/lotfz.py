"""Lot FZ (2026-12-31, idee proprie, sursa noua): incertitudinea politicii economice (EPU zilnic SUA, Baker-Bloom-Davis) -> BTC/ETH.
Literatura: Demir, Gozgor, Lau & Vigne (2018): EPU are putere predictiva asupra randamentelor bitcoin, asociere medie negativa cu cresterea EPU.
Reguli: preinregistrare-lotFZ.md. E7(D) = media EPU zilnic pe zilele D-6..D; p(D) = procentila lui E7 fata de cele 90 de zile anterioare (min. 60).
H1: p >= 0,9 (varf de incertitudine) -> SHORT; H2: p <= 0,1 (incertitudine minima) -> LONG. Intrare D+2 00:00 UTC (indicele zilei D apare
a doua zi), BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 3 zile. Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a
EMA200). Null C: zile cu p in [0,4; 0,6], potrivite pe randamentul zilei."""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFZ"); START = S.ms("2020-06-01")


def score():
    e = {}
    for r in csv.DictReader(open(os.path.join(CD, "epu_daily.csv"), encoding="utf-8")):
        e[S.ms(f"{int(r['year']):04d}-{int(r['month']):02d}-{int(r['day']):02d}")] = float(r["daily_policy_index"])
    e7 = {}
    for D in e:
        w = [e[d] for d in range(D - 6 * S.DAY, D + S.DAY, S.DAY) if d in e]
        if len(w) == 7: e7[D] = sum(w) / 7
    return S.pct_prior(e7, 90, 60)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, -1 if hk == "H1" else 1, 24, f"FZ-{hk}", START, cool_days=3, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_FZ.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFZ.json"))
