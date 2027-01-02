"""Lot IG (2027-01-02, idee Mihai #2): DXY intins extrem fata de media de 200 de zile -> BTC 72h. Reguli: preinregistrare-lotIG.md.
dist(D) = DXY/MA200 - 1 (Yahoo DX-Y.NYB, cache lotHD, aceeasi serie ca HD); z(D) = z fata de dist din cele 90 de zile calendaristice
anterioare (minimum 50). H1 z >= +2 -> SHORT BTC 72h; H2 z <= -2 -> LONG BTC 72h. Pauza 3 zile, intrare D+1 01:00 UTC.
Null C: |z| < 1. HD a testat doar incrucisarea mediei (H1/H2, sarite) si regimul permanent (H3, respins)."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotHD_*"))[0])
import lothd as HD  # noqa

M_LOT, M_CUM = 2, 500
S.HZ = {"72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}

_Z = {}
def zs():
    if not _Z: _Z.update(S.z_prior({k: v[0] for k, v in HD.score().items()}, 90, 50))
    return _Z


def mk(tag, up):
    ev = (lambda z: z >= 2) if up else (lambda z: z <= -2)
    return lambda: S.events(zs(), ev, lambda z: abs(z) < 1, -1 if up else 1, 1, "IG-" + tag, HD.START, cool_days=3, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True), "H2": mk("H2", False)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IG.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIG.json"))
