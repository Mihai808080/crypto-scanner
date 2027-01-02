"""Lot ED (2026-12-31): dobanda de depunere USDC/USDT pe Aave v3 Ethereum (cererea de imprumut in stablecoin = levier DeFi) -> ETH.
Reguli: preinregistrare-lotED.md. Date: DeFiLlama yields /chart/<pool> (public), apyBase zilnic, Aave v3 Ethereum USDC + USDT, din feb. 2023.
a(D) = media apyBase USDC si USDT in ziua D; q(D) = percentila fata de cele 180 de zile anterioare (>= 120).
H1: q >= 0,9 (levier aglomerat) -> SHORT ETHUSDT; H2: q <= 0,1 (levier scos) -> LONG ETHUSDT. Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv; pauza 3 zile."""
import json, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 320
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2023-02-01")


def score():
    C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotED"); ser = []
    for n in ("usdc", "usdt"):
        d = {}
        for x in json.load(open(os.path.join(C, n + ".json")))["data"]:
            if x.get("apyBase") is not None: d[S.ms(x["timestamp"][:10])] = x["apyBase"]
        ser.append(d)
    a = {D: (ser[0][D] + ser[1][D]) / 2 for D in ser[0] if D in ser[1]}
    return S.pct_prior(a, 180, 120)


def mk(up):
    def f():
        return S.events(score(), (lambda q: q >= 0.9) if up else (lambda q: q <= 0.1), lambda q: 0.4 <= q <= 0.6,
                        -1 if up else 1, 1, "ED-" + ("H1" if up else "H2"), START, cool_days=3, sym="ETHUSDT")
    return f


HYPS = {"H1": mk(True), "H2": mk(False)}
RUN = ("H1",)  # H2 sarit la etapa MDE (2,29% > 2%); Holm in lot ramane pe m = 2

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_ED.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotED.json"))
