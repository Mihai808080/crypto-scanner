"""Lot IF (2027-01-02, idee Mihai #1): miscarea zilnica extrema a aurului (GLD ajustat) -> BTC 24h. Reguli: preinregistrare-lotIF.md.
x(D) = ln(GLD adjclose D / D-1) (Yahoo, cache lotHG), bara zilei UTC; p(D) = percentila fata de cele 252 de zile de tranzactionare
anterioare (>= 200). H1 p >= 0,80 -> LONG BTC (continuare); H2 p >= 0,80 -> SHORT (contrarian); H3 p <= 0,20 -> SHORT (continuare);
H4 p <= 0,20 -> LONG (contrarian). Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv, pauza 1 zi. Null C: 0,3 <= p <= 0,7."""
import glob, json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {h: "24" for h in ("H1", "H2", "H3", "H4")}
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHG")


_P = {}
def pct():
    if not _P:
        j = json.load(open(os.path.join(CD, "gld.json")))["chart"]["result"][0]
        px = {}
        for t, c in zip(j["timestamp"], j["indicators"]["adjclose"][0]["adjclose"]):
            if c is not None and c > 0: px[S.ms(datetime.fromtimestamp(t, timezone.utc).date().isoformat())] = c
        ks = sorted(px); x = {ks[i]: math.log(px[ks[i]] / px[ks[i - 1]]) for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
        _P.update(S.pct_prior(x, 252, 200, by_index=True))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, 1, "IF-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IF.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIF.json"))
