"""Lot IT (2027-01-02, idee Mihai #3): semiconductoarele (SOXX) in exces fata de SPY, zi extrema -> BTC 24h.
Reguli: preinregistrare-lotIT.md. x(D) = ln(SOXX_adj D/D-1) - ln(SPY_adj D/D-1), D = data de la New York; p(D) = percentila fata
de zilele din cele 90 de zile calendaristice anterioare (>= 50). H1 p>=0,80 LONG; H2 p>=0,80 SHORT; H3 p<=0,20 SHORT; H4 p<=0,20 LONG.
Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv. Pas 'dup': suprapunerea cu IQ (KRE - SPY, aceeasi parte) si DU (|SPY| >= 2%)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotII_*"))[0])
import ser  # noqa
S = ser.S

M_LOT, M_CUM = 4, 600
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {h: "24" for h in ("H1", "H2", "H3", "H4")}
START = S.ms("2019-01-01")
_P = {}
def pct():
    if not _P:
        k, s = ser.rets("soxx", True, False), ser.rets("spy", True, False)
        _P.update(S.pct_prior({D: k[D] - s[D] for D in k if D in s}, 90, 50))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, 1, "IT-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}


def dup():
    import math
    sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotIQ_*"))[0])
    import lotiq as Q  # noqa
    kre, spy = Q.pct(), ser.rets("spy", True, False); a, res = pct(), {}
    for side, f in (("sus", lambda q: q >= 0.80), ("jos", lambda q: q <= 0.20)):
        ds = [D for D in a if START <= D <= S.LAST and f(a[D])]
        fq = len([D for D in ds if D in kre and f(kre[D])]) / len(ds)
        fd = len([D for D in ds if D in spy and abs(math.expm1(spy[D])) >= 0.02]) / len(ds)
        res[side] = {"zile_soxx": len(ds), "fractie_IQ_kre": round(fq, 3), "fractie_DU_spy2": round(fd, 3), "duplicat": max(fq, fd) > 0.50}
    print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, "dup_IT.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IT.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIT.json"))
