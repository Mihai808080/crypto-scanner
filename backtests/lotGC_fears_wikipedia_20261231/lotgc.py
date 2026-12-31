"""Lot GC (2026-12-31, idee proprie, sursa noua): indice FEARS din vizualizari Wikipedia (Da, Engelberg & Gao 2015: cautarile gospodariilor
pentru termeni de frica economica -> randamente mici azi si revenire in zilele urmatoare) -> BTC/ETH.
Reguli: preinregistrare-lotGC.md. 12 articole en.wikipedia fixate inainte de date: Recession, Great Recession, Unemployment, Bankruptcy, Inflation,
Stock market crash, Financial crisis, Economic bubble, Stagflation, Bank run, Layoff, Depression (economics). Vizualizari zilnice (utilizatori).
Pentru fiecare termen: d7(D) = ln(v(D)) - ln(v(D-7)) (aceeasi zi a saptamanii), z fata de cele 252 de zile anterioare (min. 200), taiat la +/-3.
FEARS(D) = media z pe termenii disponibili (min. 10). p(D) = procentila FEARS fata de 252 de zile anterioare (min. 200).
H1: p >= 0,9 (frica economica in varf) -> LONG (revenire); H2: p <= 0,1 -> SHORT. Intrare D+2 00:00 UTC, BTCUSDT + ETHUSDT, primar 72h,
24h descriptiv, racire 2 zile. Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: p in [0,4; 0,6]."""
import glob, json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotGC"); START = S.ms("2020-06-01")


def score():
    zs = []
    for f in sorted(glob.glob(os.path.join(CD, "*.json"))):
        v = {}
        for it in json.load(open(f))["items"]:
            if it["views"] > 0: t = it["timestamp"]; v[S.ms(f"{t[:4]}-{t[4:6]}-{t[6:8]}")] = math.log(it["views"])
        d7 = {D: v[D] - v[D - 7 * S.DAY] for D in v if D - 7 * S.DAY in v}
        z = {D: max(-3.0, min(3.0, q)) for D, q in S.z_prior(d7, 252, 200).items()}
        zs.append(z)
    days = sorted(set().union(*zs)); fe = {}
    for D in days:
        a = [z[D] for z in zs if D in z]
        if len(a) >= 10: fe[D] = sum(a) / len(a)
    return S.pct_prior(fe, 252, 200)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, 1 if hk == "H1" else -1, 24, f"GC-{hk}", START, cool_days=2, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_GC.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotGC.json"))
