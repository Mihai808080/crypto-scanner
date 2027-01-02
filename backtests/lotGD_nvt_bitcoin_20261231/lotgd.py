"""Lot GD (2026-12-31): NVT Signal pentru bitcoin (Kalichkin 2018: capitalizare / media pe 90 de zile a volumului on-chain) -> BTC/ETH.
In ER, NVT a fost sarit pentru ca CoinMetrics TxTfrValAdjUSD da 403; acum datele vin gratuit de la blockchain.com (estimated-transaction-volume-usd,
market-cap). Reguli: preinregistrare-lotGD.md. NVTS(D) = capitalizarea la sfarsitul zilei UTC D / media volumului on-chain estimat (USD) pe D-89..D.
p(D) = procentila NVTS fata de cele 365 de zile anterioare (min. 250). H1: p >= 0,9 (retea supraevaluata) -> SHORT; H2: p <= 0,1 -> LONG.
Intrare D+1 01:00 UTC, BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 3 zile. Null B: zile aleatoare (acelasi an, > 14 zile,
aceeasi parte a EMA200). Null C: p in [0,4; 0,6], potrivite pe randamentul zilei."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotGD"); START = S.ms("2020-06-01")


def score():
    tv = {}
    for a in json.load(open(os.path.join(CD, "estimated-transaction-volume-usd.json")))["values"]:
        if a["y"] > 0: tv[(int(a["x"]) * 1000) // S.DAY * S.DAY] = float(a["y"])
    mc = {}
    for a in json.load(open(os.path.join(CD, "market-cap.json")))["values"]:
        mc[(int(a["x"]) * 1000) // S.DAY * S.DAY] = float(a["y"])  # ultima valoare din ziua UTC
    nv = {}
    for D in tv:
        w = [tv[d] for d in range(D - 89 * S.DAY, D + S.DAY, S.DAY) if d in tv]
        if len(w) >= 80 and D in mc: nv[D] = mc[D] / (sum(w) / len(w))
    return S.pct_prior(nv, 365, 250)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, -1 if hk == "H1" else 1, 1, f"GD-{hk}", START, cool_days=3, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_GD.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotGD.json"))
