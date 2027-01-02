"""Lot FT (2026-12-31, idee proprie, sursa noua): furtunile geomagnetice (indicele Kp, GFZ Potsdam) -> BTC/ETH.
Literatura: Krivelyova & Robotti (2003) - dupa furtuni geomagnetice randamentele bursiere sunt mai mici (canal: dispozitie/aversiune la risc).
Reguli: preinregistrare-lotFT.md. K(D) = maximul celor 8 valori Kp trihorare din ziua UTC D (fisierul Kp_ap_Ap_SN_F107_since_1932.txt).
H1: K >= 5 (furtuna G1+) -> SHORT; H2: K >= 6 (furtuna G2+) -> SHORT. Intrare D+1 01:00 UTC (Kp e publicat aproape in timp real),
BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 3 zile. Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200).
Null C: zile linistite (K <= 3), potrivite pe randamentul zilei."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFT"); START = S.ms("2020-06-01")


def score():
    x = {}
    for ln in open(os.path.join(CD, "kp.txt")):
        if ln.startswith("#") or not ln.strip(): continue
        p = ln.split()
        x[S.ms(f"{p[0]}-{p[1]}-{p[2]}")] = max(float(v) for v in p[7:15])
    return x


def build(hk):
    sc = score(); ev = []; thr = 5.0 if hk == "H1" else 6.0
    for sym in ("BTCUSDT", "ETHUSDT"):
        e, _ = S.events(sc, lambda v: v >= thr - 1e-9, lambda v: v <= 3.0 + 1e-9, -1, 1, f"FT-{hk}", START, cool_days=3, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_FT.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFT.json"))
