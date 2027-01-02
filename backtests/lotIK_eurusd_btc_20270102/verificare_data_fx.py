"""Verificare bug (2 ian. 2027), nu ipoteze noi: la Yahoo FX bara zilnica incepe la 00:00 Londra (23:00 UTC vara), iar ET-H1, IE-H1
si FY au datat-o cu data UTC -> vara data D-1, intrare la D 01:00 UTC, in interiorul zilei-semnal (privire in viitor ~2/3 din zile).
Aici se reruleaza exact aceleasi ipoteze (praguri, orizonturi, Holm, M_CUM de atunci), doar cu data corecta = data de la Londra."""
import glob, json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache")


def pct(path):
    j = json.load(open(path))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0: out[S.ms(datetime.fromtimestamp(t + 3600, timezone.utc).date().isoformat())] = c
    ks = sorted(out); x = {ks[i]: math.log(out[ks[i]] / out[ks[i - 1]]) for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
    return S.pct_prior(x, 252, 200, by_index=True)


S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
which = sys.argv[1]
if which == "ET":
    S.PRIM = "24"; p = pct(os.path.join(C, "lotET", "jpy.json"))
    H = {"H1": lambda: S.events(p, lambda q: q <= 0.10, lambda q: 0.3 <= q <= 0.7, -1, 1, "ETfx-H1", S.ms("2019-01-01"), cool_days=1, sym="BTCUSDT")}
    S.stage_run(H, ("H1",), 2, 400, os.path.join(HERE, "verificare_ET_H1.json"))
elif which == "IE":
    S.PRIM = "24"; S.PRIMS = {"H1": "24"}; p = pct(os.path.join(C, "lotET", "jpy.json"))
    H = {"H1": lambda: S.events(p, lambda q: q >= 0.80, lambda q: 0.3 <= q <= 0.7, 1, 1, "IEfx-H1", S.ms("2019-01-01"), cool_days=1, sym="BTCUSDT")}
    S.stage_run(H, ("H1",), 1, 500, os.path.join(HERE, "verificare_IE_H1.json"))
else:
    S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}; p = pct(os.path.join(C, "lotFY", "CNY.json"))
    def build(hk):
        ev = []
        for sym in ("BTCUSDT", "ETHUSDT"):
            f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
            e, _ = S.events(p, f, lambda v: 0.3 <= v <= 0.7, 1 if hk == "H1" else -1, 1, f"FYfx-{hk}", S.ms("2020-06-01"), cool_days=2, sym=sym)
            for z in e: z["sym"] = sym
            ev += e
        return ev, {"events": len(ev)}
    S.stage_run({"H1": lambda: build("H1"), "H2": lambda: build("H2")}, ("H1", "H2"), 2, 400, os.path.join(HERE, "verificare_FY.json"))
