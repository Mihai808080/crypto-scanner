"""Lot IR (2027-01-02, idee Mihai #1): spread-ul Brent - WTI, miscare zilnica extrema -> BTC 24h. Reguli: preinregistrare-lotIR.md.
s(D) = BZ=F - CL=F (dolari, contractul din fata, Yahoo, data de la New York); x(D) = s(D) - s(D-1) (in dolari: WTI a fost negativ
pe 20.04.2020, logaritmul nu exista). p(D) = percentila fata de zilele din cele 90 de zile calendaristice anterioare (>= 50).
H1 p>=0,80 LONG; H2 p>=0,80 SHORT; H3 p<=0,20 SHORT; H4 p<=0,20 LONG. Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv.
Pas 'dup': suprapunerea cu socurile petrolului din FP (CL=F |r| >= p80 pe 252 de zile, oricare semn), de la 2020-06-01."""
import glob, json, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotII_*"))[0])
import ser  # noqa
S = ser.S

M_LOT, M_CUM = 4, 600
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {h: "24" for h in ("H1", "H2", "H3", "H4")}
START = S.ms("2019-01-01")


def px(name):
    j = json.load(open(os.path.join(ser.CD, name + ".json")))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None: out[S.ms(datetime.fromtimestamp(t, timezone.utc).date().isoformat())] = c
    return out


_P = {}
def pct():
    if not _P:
        b, w = px("brent"), px("wti"); ks = sorted(set(b) & set(w)); s = {k: b[k] - w[k] for k in ks}
        x = {ks[i]: s[ks[i]] - s[ks[i - 1]] for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
        _P.update(S.pct_prior(x, 90, 50))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, 1, "IR-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}


def dup():
    sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotFP_*"))[0])
    import lotfp as F  # noqa
    oil = F.score("CL=F", F.NY); a, res = pct(), {}
    for side, f in (("sus", lambda q: q >= 0.80), ("jos", lambda q: q <= 0.20)):
        ds = [D for D in a if max(START, F.START) <= D <= S.LAST and f(a[D])]
        both = [D for D in ds if D in oil and oil[D][1] >= 0.8]
        res[side] = {"zile_spread_de_la_2020-06": len(ds), "si_soc_petrol_oricare_semn": len(both),
                     "fractie": round(len(both) / len(ds), 3), "duplicat": len(both) / len(ds) > 0.50}
    print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, "dup_IR.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IR.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIR.json"))
