"""Lot IJ (2027-01-02, idee Mihai #2): miscarea zilnica extrema a argintului (SLV) -> BTC 24h. Reguli: preinregistrare-lotIJ.md.
Pas 'dup': suprapunerea zilelor-eveniment cu IF (GLD, percentila pe 252 de zile de tranzactionare, aceeasi parte); >= 50% pe ambele
parti -> duplicat, sarit. p(D) = percentila lui ln(SLV D/D-1) fata de zilele din cele 90 de zile calendaristice anterioare (>= 50)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotII_*"))[0])
import ser  # noqa
S = ser.S

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {h: "24" for h in ("H1", "H2", "H3", "H4")}
START = S.ms("2019-01-01")
_P = {}
def pct():
    if not _P: _P.update(S.pct_prior(ser.rets("slv", True, False), 90, 50))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, 1, "IJ-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}


def dup():
    sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotIF_*"))[0])
    import lotif as F  # noqa
    g, s = F.pct(), pct()
    res = {}
    for side, f in (("sus", lambda q: q >= 0.80), ("jos", lambda q: q <= 0.20)):
        ds = [D for D in s if START <= D <= S.LAST and f(s[D])]
        both = [D for D in ds if D in g and f(g[D])]
        res[side] = {"zile_argint": len(ds), "si_aur": len(both), "fractie": round(len(both) / len(ds), 3)}
    res["duplicat"] = all(res[k]["fractie"] >= 0.50 for k in ("sus", "jos"))
    print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, "dup_IJ.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IJ.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIJ.json"))
