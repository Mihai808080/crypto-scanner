"""Lot FU (2026-12-31, idee proprie, sursa noua): cota DEX in volum (DefiLlama, volumul zilnic al tuturor DEX-urilor) -> BTC/ETH.
Reguli: preinregistrare-lotFU.md. R(D) = volumul DEX din ziua UTC D / volumul Binance futures BTCUSDT + ETHUSDT din ziua D (USDT).
Procentila lui R fata de cele 90 de zile anterioare (min. 60). H1: R >= p90 (speculatie on-chain in varf) -> SHORT;
H2: R <= p10 (activitate on-chain stinsa) -> LONG. Intrare D+1 01:00 UTC, BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 1 zi.
Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile cu p in [0,4; 0,6], potrivite pe randamentul zilei."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFU"); START = S.ms("2020-06-01")


def score():
    dex = {int(t) * 1000: v for t, v in json.load(open(os.path.join(CD, "dexs.json")))["totalDataChart"] if v and v > 0}
    b, e = S.coin("BTCUSDT")[0].dv, S.coin("ETHUSDT")[0].dv
    x = {}
    for D, v in dex.items():
        k = D // S.DAY
        if k in b and k in e and b[k] + e[k] > 0: x[D] = v / (b[k] + e[k])
    return S.pct_prior(x, 90, 60)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, -1 if hk == "H1" else 1, 1, f"FU-{hk}", START, cool_days=1, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_FU.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFU.json"))
