"""Lot IQ (2027-01-02, idee Mihai #3): bancile regionale SUA (KRE) in exces fata de SPY, zi extrema -> BTC 24h.
Reguli: preinregistrare-lotIQ.md. x(D) = ln(KRE_adj D/D-1) - ln(SPY_adj D/D-1), D = data de la New York; p(D) = percentila fata
de zilele din cele 90 de zile calendaristice anterioare (>= 50). H1 p>=0,80 LONG; H2 p>=0,80 SHORT; H3 p<=0,20 SHORT; H4 p<=0,20 LONG.
Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv. Pas 'dup': suprapunerea cu HC (HYG/LQD, p<=0,10 largire / p>=0,90 ingustare)."""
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
        k, s = ser.rets("kre", True, False), ser.rets("spy", True, False)
        _P.update(S.pct_prior({D: k[D] - s[D] for D in k if D in s}, 90, 50))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, 1, "IQ-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}


def dup():
    sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotHC_*"))[0])
    import lothc as C  # noqa
    hc = C.score(); a, res = pct(), {}
    for side, f, g in (("sus", lambda q: q >= 0.80, lambda q: q >= 0.90), ("jos", lambda q: q <= 0.20, lambda q: q <= 0.10)):
        ds = [D for D in a if START <= D <= S.LAST and f(a[D])]
        both = [D for D in ds if D in hc and g(hc[D])]
        res[side] = {"zile_kre": len(ds), "si_HC": len(both), "fractie": round(len(both) / len(ds), 3), "duplicat": len(both) / len(ds) > 0.50}
    print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, "dup_IQ.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IQ.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIQ.json"))
