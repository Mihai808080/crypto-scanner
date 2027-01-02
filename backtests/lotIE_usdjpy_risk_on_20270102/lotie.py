"""Lot IE (2027-01-02, idee Mihai #1): USD/JPY urca brusc (yenul slabeste, risk-on / carry) -> LONG BTC 24h. Reguli: preinregistrare-lotIE.md.
Directia opusa (yenul se apreciaza brusc -> SHORT) = duplicat ET-H1 (p <= 0,10, respins); pragul p20 ar fi doar o varianta -> nerulata.
x(D) = ln(USDJPY inchidere D / D-1), Yahoo JPY=X (cache lotET), bara zilei UTC; p(D) = percentila fata de cele 252 de zile
de tranzactionare anterioare (>= 200). H1: p >= 0,80 -> LONG BTC. Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv, pauza 1 zi.
Null C: 0,3 <= p <= 0,7. Aceeasi serie si acelasi motor ca ET (sig2)."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
import lotet as E  # noqa

M_LOT, M_CUM = 1, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {"H1": "24"}


def h1():
    return S.events(E.series("jpy", False), lambda q: q >= 0.80, lambda q: 0.3 <= q <= 0.7, 1, 1, "IE-H1", E.START,
                    cool_days=1, sym="BTCUSDT")


HYPS = {"H1": h1}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IE.json"))
    else: S.stage_run(HYPS, ("H1",), M_LOT, M_CUM, os.path.join(HERE, "results_lotIE.json"))
