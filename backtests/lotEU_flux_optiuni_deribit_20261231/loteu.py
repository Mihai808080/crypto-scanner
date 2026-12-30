"""Lot EU (2026-12-31): fluxul de optiuni BTC Deribit (Pan si Poteshman 2006): ponderea put-urilor in cumpararile initiate de taker.
Reguli: preinregistrare-lotEU.md. x(D) = bP / (bP + bC), cantitatea (BTC) cumparata de initiator pe put-uri / pe put-uri + call-uri,
ziua UTC D, toate tranzactiile publice (fetch_flux.py). p(D) = percentila fata de cele 60 de zile anterioare (>= 40).
H1: p >= 0,9 (cumparari informate de put-uri) -> SHORT BTC; H2: p <= 0,1 (cumparari de call-uri) -> LONG BTC.
Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv, pauza 1 zi. Null C: 0,3 <= p <= 0,7."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2024-11-21")


def score():
    x = {}
    for ln in open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotEU", "flux.jsonl"), encoding="utf-8"):
        r = json.loads(ln)
        if r["n"] >= 1000 and r["bP"] + r["bC"] > 0: x[S.ms(r["day"])] = r["bP"] / (r["bP"] + r["bC"])
    return S.pct_prior(x, 60, 40)


HYPS = {"H1": lambda: S.events(score(), lambda q: q >= 0.9, lambda q: 0.3 <= q <= 0.7, -1, 1, "EU-H1", START, sym="BTCUSDT"),
        "H2": lambda: S.events(score(), lambda q: q <= 0.1, lambda q: 0.3 <= q <= 0.7, +1, 1, "EU-H2", START, sym="BTCUSDT")}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_EU.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotEU.json"))
