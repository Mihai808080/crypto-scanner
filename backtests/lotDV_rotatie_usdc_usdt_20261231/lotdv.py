"""Lot DV (2026-12-31): rotatia de lichiditate USDT -> USDC (cota USDC in oferta USDT+USDC) -> BTC. Reguli: preinregistrare-lotDV.md.
Date: DeFiLlama stablecoincharts (acelasi fisier ca lotul BW, .cache/lotBW/stable.json), oferta circulanta zilnica.
s(D) = USDC / (USDT + USDC); x(D) = s(D) - s(D-7); p(D) = percentila lui x(D) fata de cele 365 de zile anterioare (>= 300).
H1: p >= 0,90 -> LONG BTCUSDT; H2: p <= 0,10 -> SHORT BTCUSDT. Intrare D+1 01:00 UTC, iesire 24h (primar), 72h descriptiv; pauza 3 zile."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 320
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2020-03-01")


def score():
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotBW", "stable.json")))
    u = {int(k): v for k, v in d["usdt"].items()}; c = {int(k): v for k, v in d["usdc"].items()}
    s = {t: c[t] / (u[t] + c[t]) for t in u if t in c and u[t] + c[t] > 0}
    x = {t: s[t] - s[t - 7 * S.DAY] for t in s if t - 7 * S.DAY in s}
    return S.pct_prior(x, 365, 300)


def mk(up):
    def f():
        sc = score()
        ev, info = S.events(sc, (lambda p: p >= 0.9) if up else (lambda p: p <= 0.1), lambda p: 0.4 <= p <= 0.6,
                            1 if up else -1, 1, "DV-" + ("H1" if up else "H2"), START, cool_days=3)
        return ev, info
    return f


HYPS = {"H1": mk(True), "H2": mk(False)}
RUN = tuple(a for a in sys.argv[2:]) or ("H1", "H2")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_DV.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotDV.json"))
