"""Lot EC (2026-12-31): prima USDT fata de dolar pe Coinbase (USDT-USD) -> BTC. Reguli: preinregistrare-lotEC.md.
Date: Coinbase Exchange API public, lumanari 1h USDT-USD, mai 2021 - nov. 2026. p(D) = media inchiderilor orare din ziua D (UTC) - 1.
q(D) = percentila lui p(D) fata de cele 180 de zile anterioare (>= 120). H1: q >= 0,9 (USDT cumparat peste 1 $: dolari care intra) -> LONG
BTCUSDT; H2: q <= 0,1 (USDT vandut sub 1 $: iesiri, frica) -> SHORT. Intrare D+1 01:00 UTC, iesire 24h (primar), 72h descriptiv; pauza 3 zile."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 320
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2021-05-01")


def score():
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotEC", "usdt_usd_1h.json")))
    by = {}
    for r in d: by.setdefault(r[0] * 1000 // S.DAY * S.DAY, []).append(r[4])
    p = {D: sum(v) / len(v) - 1 for D, v in by.items() if len(v) >= 20}
    return S.pct_prior(p, 180, 120)


def mk(up):
    def f():
        return S.events(score(), (lambda q: q >= 0.9) if up else (lambda q: q <= 0.1), lambda q: 0.4 <= q <= 0.6,
                        1 if up else -1, 1, "EC-" + ("H1" if up else "H2"), START, cool_days=3)
    return f


HYPS = {"H1": mk(True), "H2": mk(False)}
RUN = ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_EC.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotEC.json"))
