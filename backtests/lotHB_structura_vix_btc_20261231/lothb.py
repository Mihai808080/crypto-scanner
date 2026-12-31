"""Lot HB (2026-12-31): structura la termen a VIX (VIX/VIX3M) -> BTC 24h/72h. Reguli: preinregistrare-lotHB.md.
H1 R>=1 -> LONG 24h (pauza 1z); H2 R>=1 -> LONG 72h (pauza 3z); H3 p<=0,10 si R<1 -> SHORT 24h; H4 idem 72h.
Intrare D+1 01:00 UTC. Null C: 0,3<=p<=0,7 si R<1. Motor: sig2 din lotul ET (importat, nemodificat)."""
import glob, json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "72", "H3": "24", "H4": "72"}
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHB")


def closes(name, adj=False):
    j = json.load(open(os.path.join(CD, name + ".json")))["chart"]["result"][0]
    px = j["indicators"]["adjclose"][0]["adjclose"] if adj else j["indicators"]["quote"][0]["close"]
    out = {}
    for t, c in zip(j["timestamp"], px):
        if c is not None and c > 0: out[S.ms(datetime.fromtimestamp(t, timezone.utc).date().isoformat())] = c
    return out


def score():
    v, v3 = closes("vix"), closes("vix3m")
    R = {D: v[D] / v3[D] for D in sorted(set(v) & set(v3))}
    p = S.pct_prior(R, 252, 200, by_index=True)
    return {D: (R[D], p[D]) for D in p}


def mk(tag, is_ev, d, cool):
    def f():
        return S.events(score(), is_ev, lambda s: 0.3 <= s[1] <= 0.7 and s[0] < 1, d, 1, "HB-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", lambda s: s[0] >= 1.0, +1, 1), "H2": mk("H2", lambda s: s[0] >= 1.0, +1, 3),
        "H3": mk("H3", lambda s: s[1] <= 0.10 and s[0] < 1, -1, 1), "H4": mk("H4", lambda s: s[1] <= 0.10 and s[0] < 1, -1, 3)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HB.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHB.json"))
