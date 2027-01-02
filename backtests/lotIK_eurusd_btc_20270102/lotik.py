"""Lot IK (2027-01-02, idee Mihai #3): EUR/USD miscare zilnica extrema -> BTC 24h. Reguli: preinregistrare-lotIK.md.
x(D) = ln(EURUSD D/D-1), D = data de la Londra (vezi ser.py); z(D) fata de cele 90 de zile calendaristice anterioare (>= 50).
H1 z >= 2 LONG; H2 z >= 2 SHORT; H3 z <= -2 SHORT; H4 z <= -2 LONG. Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv. Null C |z| <= 0,5."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotII_*"))[0])
import ser  # noqa
S = ser.S

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {h: "24" for h in ("H1", "H2", "H3", "H4")}
START = S.ms("2019-01-01")
_Z = {}
def zs():
    if not _Z: _Z.update(S.z_prior(ser.rets("eurusd", False, True), 90, 50))
    return _Z


def mk(tag, up, d):
    ev = (lambda z: z >= 2) if up else (lambda z: z <= -2)
    return lambda: S.events(zs(), ev, lambda z: abs(z) <= 0.5, d, 1, "IK-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IK.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIK.json"))
