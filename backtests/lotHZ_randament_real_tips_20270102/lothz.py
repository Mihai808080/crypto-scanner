"""Lot HZ (2027-01-02, idee Mihai #1): randamentul real SUA 10 ani (curba real yield a Trezoreriei = seria FRED DFII10)
-> BTC 24h / 72h. Reguli: preinregistrare-lotHZ.md.
x(D) = y10(D) - y10(cu 5 zile de tranzactionare inainte), in puncte procentuale; z(D) = z fata de x din cele 90 de zile
calendaristice anterioare (minimum 40 de observatii). Intrare D+1 01:00 UTC (dupa publicarea curbei de la ~15:30 New York).
H1 z >= +2 (randament real sare) -> SHORT BTC 24h; H2 z <= -2 (cade) -> LONG BTC 24h; H3 / H4 = aceleasi la 72h.
Pauza 1 zi (24h) / 3 zile (72h). Null B (sig2): zile aleatoare din acelasi an, > 14 zile, aceeasi parte a EMA200.
Null C: zile cu |z| < 1, potrivite pe randamentul BTC din ziua D. Motor sig2 din lotul ET."""
import csv, glob, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "24", "H3": "72", "H4": "72"}
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHZ")


def yields():
    out = {}
    for p in sorted(glob.glob(os.path.join(CD, "real_*.csv"))):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            v = (r.get("10 YR") or "").strip()
            if not v: continue
            d = datetime.strptime(r["Date"], "%m/%d/%Y").replace(tzinfo=timezone.utc)
            out[int(d.timestamp() * 1000)] = float(v)
    return out


_Z = {}
def zscore():
    if not _Z:
        y = yields(); ks = sorted(y)
        x = {ks[i]: y[ks[i]] - y[ks[i - 5]] for i in range(5, len(ks))}
        _Z.update(S.z_prior(x, 90, 40))
    return _Z


def mk(tag, up, cool):
    ev = (lambda z: z >= 2) if up else (lambda z: z <= -2)
    d = -1 if up else 1
    def f():
        return S.events(zscore(), ev, lambda z: abs(z) < 1, d, 1, "HZ-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", False, 1), "H3": mk("H3", True, 3), "H4": mk("H4", False, 3)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HZ.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHZ.json"))
