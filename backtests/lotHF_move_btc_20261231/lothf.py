"""Lot HF (2026-12-31): indicele MOVE -> SHORT BTC 24h/72h. Reguli: preinregistrare-lotHF.md.
H1 salt ps>=0,90 -> SHORT 24h (pauza 1z); H2 idem 72h (3z); H3 nivel pl>=0,90 -> SHORT 24h; H4 idem 72h.
Null C: percentila variabilei intre 0,3 si 0,7. Intrare D+1 01:00 UTC. Motor sig2 din lotul ET."""
import glob, json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "72", "H3": "24", "H4": "72"}
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHF")


def closes():
    j = json.load(open(os.path.join(CD, "move.json")))["chart"]["result"][0]
    out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0: out[S.ms(datetime.fromtimestamp(t, timezone.utc).date().isoformat())] = c
    return out


def jump():
    px = closes(); ks = sorted(px)
    x = {ks[i]: math.log(px[ks[i]] / px[ks[i - 1]]) for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
    return S.pct_prior(x, 252, 200, by_index=True)


def level(): return S.pct_prior(closes(), 252, 200, by_index=True)


def mk(tag, sc, cool):
    def f():
        return S.events(sc(), lambda q: q >= 0.90, lambda q: 0.3 <= q <= 0.7, -1, 1, "HF-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", jump, 1), "H2": mk("H2", jump, 3), "H3": mk("H3", level, 1), "H4": mk("H4", level, 3)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HF.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHF.json"))
