"""Lot II (2027-01-02, idee Mihai #1): miscarea zilnica extrema a TLT -> BTC 24h. Reguli: preinregistrare-lotII.md.
p(D) = percentila lui ln(TLT D/D-1) fata de zilele din cele 90 de zile calendaristice anterioare (>= 50).
H1 p >= 0,80 LONG; H2 p >= 0,80 SHORT; H3 p <= 0,20 SHORT; H4 p <= 0,20 LONG. Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ser  # noqa
S = ser.S

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {h: "24" for h in ("H1", "H2", "H3", "H4")}
START = S.ms("2019-01-01")
_P = {}
def pct():
    if not _P: _P.update(S.pct_prior(ser.rets("tlt", True, False), 90, 50))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, 1, "II-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_II.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotII.json"))
