"""Lot GB (2026-12-31, idee proprie, sursa noua): vanzarile in lipsa pe actiunile legate de crypto (FINRA Reg SHO, volum zilnic short / volum total)
-> BTC/ETH. Literatura: Diether, Lee & Werner (2009): volumul short zilnic ridicat anticipeaza randamente mai mici (vanzatorii in lipsa sunt informati).
Reguli: preinregistrare-lotGB.md. Cos fix: COIN (din apr. 2021), MSTR, MARA, RIOT. Pentru fiecare actiune: SR(D) = ShortVolume / TotalVolume,
procentila fata de propriile 252 de zile de tranzactionare anterioare (min. 120). I(D) = media procentilelor (min. 3 actiuni).
p(D) = procentila lui I fata de cele 252 de zile anterioare (min. 200). H1: p >= 0,9 (presiune short mare) -> SHORT BTC/ETH;
H2: p <= 0,1 -> LONG. Ziua D = ziua de bursa SUA (fisierul apare seara, ~18:00 ET). Intrare D+1 01:00 UTC, BTCUSDT + ETHUSDT, primar 72h,
24h descriptiv, racire 2 zile. Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: p in [0,4; 0,6]."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotGB"); START = S.ms("2020-06-01")
BASKET = ("COIN", "MSTR", "MARA", "RIOT")


def score():
    sr = {s: {} for s in BASKET}
    for ln in open(os.path.join(CD, "shvol.txt")):
        p = ln.strip().split("|")
        if len(p) < 5 or p[1] not in sr or not p[0].isdigit(): continue
        tot = float(p[4])
        if tot > 0: sr[p[1]][S.ms(f"{p[0][:4]}-{p[0][4:6]}-{p[0][6:8]}")] = float(p[2]) / tot
    ps = [S.pct_prior(sr[s], 252, 120, by_index=True) for s in BASKET]
    days = sorted(set().union(*ps)); idx = {}
    for D in days:
        a = [q[D] for q in ps if D in q]
        if len(a) >= 3: idx[D] = sum(a) / len(a)
    return S.pct_prior(idx, 252, 200, by_index=True)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, -1 if hk == "H1" else 1, 1, f"GB-{hk}", START, cool_days=2, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_GB.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotGB.json"))
