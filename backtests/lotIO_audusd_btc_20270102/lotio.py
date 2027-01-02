"""Lot IO (2027-01-02, idee Mihai #1): AUD/USD miscare zilnica extrema -> BTC 24h. Reguli: preinregistrare-lotIO.md.
x(D) = ln(AUDUSD D/D-1), D = data de la Londra (ser.py, bara Yahoo FX incepe 00:00 Londra); p(D) = percentila fata de zilele
din cele 90 de zile calendaristice anterioare (>= 50). H1 p>=0,80 LONG; H2 p>=0,80 SHORT; H3 p<=0,20 SHORT; H4 p<=0,20 LONG.
Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv. Pas 'dup': suprapunerea cu familia FX ET-H1 / IE / FY / IK (data corecta)."""
import glob, json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotII_*"))[0])
import ser  # noqa
S = ser.S

M_LOT, M_CUM = 4, 600
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {h: "24" for h in ("H1", "H2", "H3", "H4")}
START = S.ms("2019-01-01")
_P = {}
def pct():
    if not _P: _P.update(S.pct_prior(ser.rets("audusd", False, True), 90, 50))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, 1, "IO-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}


def fxlog(path):
    j = json.load(open(path))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0: out[S.ms(datetime.fromtimestamp(t + 3600, timezone.utc).date().isoformat())] = c
    ks = sorted(out)
    return {ks[i]: math.log(out[ks[i]] / out[ks[i - 1]]) for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}


def dup():
    C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache")
    jp = S.pct_prior(fxlog(os.path.join(C, "lotET", "jpy.json")), 252, 200, by_index=True)
    cn = S.pct_prior(fxlog(os.path.join(C, "lotFY", "CNY.json")), 252, 200, by_index=True)
    ez = S.z_prior(ser.rets("eurusd", False, True), 90, 50)
    prior = {"sus": {"IE-H1 (USD/JPY >= p80)": {D for D, q in jp.items() if q >= 0.80},
                     "FY-H2 (USD/CNY <= p10)": {D for D, q in cn.items() if q <= 0.10},
                     "IK-H1/H2 (EUR/USD z >= 2)": {D for D, z in ez.items() if z >= 2}},
             "jos": {"ET-H1 (USD/JPY <= p10)": {D for D, q in jp.items() if q <= 0.10},
                     "FY-H1 (USD/CNY >= p90)": {D for D, q in cn.items() if q >= 0.90},
                     "IK-H3/H4 (EUR/USD z <= -2)": {D for D, z in ez.items() if z <= -2}}}
    a, res = pct(), {}
    for side, f in (("sus", lambda q: q >= 0.80), ("jos", lambda q: q <= 0.20)):
        ds = [D for D in a if START <= D <= S.LAST and f(a[D])]
        fr = {k: round(len([D for D in ds if D in v]) / len(ds), 3) for k, v in prior[side].items()}
        res[side] = {"zile_aud": len(ds), "fractii": fr, "duplicat": max(fr.values()) > 0.50}
    print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, "dup_IO.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IO.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIO.json"))
