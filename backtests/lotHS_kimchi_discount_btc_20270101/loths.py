"""Lot HS (2027-01-01): discountul coreean extrem (kimchi negativ) -> LONG BTC (revenire). Reguli: preinregistrare-lotHS.md.
Aceeasi serie ca CF: K(D) = media ln(Upbit KRW-X / (Binance X la D+1 00:00 * USD/KRW BCE)), X = BTC, ETH; p = percentila pe 90 de zile
(>= 60), din lotcf.kimchi(), neschimbat. H1 p <= 0,10 -> LONG BTC 24h (pauza 1 zi); H2 p <= 0,10 -> LONG BTC 72h (pauza 3 zile).
Intrare D+1 01:00 (ca CF). Null C: 0,25 <= p <= 0,75. Motor sig2 din lotul ET. Partea de sus (prima) = CF, deja vazuta la 24h si 72h."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotCF_*"))[0])
import sig2 as S  # noqa
import lotcf  # noqa

M_LOT, M_CUM = 2, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "72"}
START = S.ms("2020-03-01"); _P = {}


def score():
    if not _P: _P.update(lotcf.kimchi()[1])
    return _P


def mk(tag, cool):
    return lambda: S.events(score(), lambda q: q <= 0.10, lambda q: 0.25 <= q <= 0.75, +1, 1, "HS-" + tag, START, cool_days=cool, sym="BTCUSDT")


HYPS = {"H1": mk("H1", 1), "H2": mk("H2", 3)}

if __name__ == "__main__":
    if sys.argv[1] == "mde":
        S.NNULL = 0; S.NCTL = 0
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HS.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHS.json"))
