"""Lot HM (2027-01-01): raportul ETH/BTC la extrem (nivel, percentila pe 365 de zile) -> pereche neutra ETH/BTC, contrarian.
Reguli: preinregistrare-lotHM.md. r(D) = ETHUSDT/BTCUSDT la inchiderea barei 23:00 UTC (perpetue Binance);
p(D) = percentila lui r(D) fata de cele 365 de zile anterioare (>= 250). H1 p<=0,05 -> LONG ETH / SHORT BTC 72h;
H2 p>=0,95 -> SHORT ETH / LONG BTC 72h (pauza 3 zile); H3/H4 aceleasi pe 24h (pauza 1 zi). Perechea si costurile = lotul EQ."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotEQ_*"))[0])
import loteq  # noqa  (clasa Pair; foloseste acelasi modul sig2)

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "72", "H2": "72", "H3": "24", "H4": "24"}
START = S.ms("2020-12-01")


def score():
    loteq.install(); p = S._C["ETHBTC"][0]
    r = {row[0] - 23 * S.H: row[4] for row in p.rows if (row[0] // S.H) % 24 == 23}
    return S.pct_prior(r, 365, 250)


def mk(tag, is_ev, sgn, cool):
    def f():
        sc = score()
        return S.events(sc, is_ev, lambda q: 0.3 <= q <= 0.7, sgn, 1, "HM-" + tag, START, cool_days=cool, sym="ETHBTC")
    return f


HYPS = {"H1": mk("H1", lambda q: q <= 0.05, +1, 3), "H2": mk("H2", lambda q: q >= 0.95, -1, 3),
        "H3": mk("H3", lambda q: q <= 0.05, +1, 1), "H4": mk("H4", lambda q: q >= 0.95, -1, 1)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HM.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHM.json"))
