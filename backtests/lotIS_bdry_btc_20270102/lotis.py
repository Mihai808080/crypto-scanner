"""Lot IS (2027-01-02, idee Mihai #2): transportul maritim de marfuri vrac (BDRY, ETF pe futures Baltic Dry), miscare zilnica
extrema -> BTC 24h. Reguli: preinregistrare-lotIS.md. x(D) = ln(BDRY_adj D/D-1), D = data de la New York (din 2018-03);
p(D) = percentila fata de zilele din cele 90 de zile calendaristice anterioare (>= 50). H1 p>=0,80 LONG; H2 p>=0,80 SHORT;
H3 p<=0,20 SHORT; H4 p<=0,20 LONG. Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv.
Pas 'dup': suprapunerea cu FP (petrol, acelasi semn, de la 2020-06) si IP (gaz UNG, aceeasi parte)."""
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
    if not _P: _P.update(S.pct_prior(ser.rets("bdry", True, False), 90, 50))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, 1, "IS-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}


def dup():
    sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotFP_*"))[0])
    sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotIP_*"))[0])
    import lotfp as F, lotip as G  # noqa
    oil, gas = F.score("CL=F", F.NY), G.pct(); a, res = pct(), {}
    for side, f, sg in (("sus", lambda q: q >= 0.80, 1), ("jos", lambda q: q <= 0.20, -1)):
        ds = [D for D in a if START <= D <= S.LAST and f(a[D])]
        d2 = [D for D in ds if D >= F.START]
        fo = len([D for D in d2 if D in oil and oil[D][1] >= 0.8 and sg * oil[D][0] > 0]) / len(d2)
        fg = len([D for D in ds if D in gas and f(gas[D])]) / len(ds)
        res[side] = {"zile_bdry": len(ds), "fractie_FP_petrol": round(fo, 3), "fractie_IP_gaz": round(fg, 3), "duplicat": max(fo, fg) > 0.50}
    print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, "dup_IS.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IS.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIS.json"))
