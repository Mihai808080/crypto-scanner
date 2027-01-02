"""Lot HG (2026-12-31): raportul cupru/aur (CPER/GLD ajustate) -> BTC 24h/72h. Reguli: preinregistrare-lotHG.md.
x(D) = d ln(CPER/GLD); p = percentila fata de 252 zile anterioare (>=200).
H1 p>=0,90 -> LONG 24h (1z); H2 idem 72h (3z); H3 p<=0,10 -> SHORT 24h; H4 idem 72h. Null C 0,3<=p<=0,7. Motor sig2 din lotul ET."""
import glob, json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "72", "H3": "24", "H4": "72"}
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHG")


def closes(name):
    j = json.load(open(os.path.join(CD, name + ".json")))["chart"]["result"][0]
    out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["adjclose"][0]["adjclose"]):
        if c is not None and c > 0: out[S.ms(datetime.fromtimestamp(t, timezone.utc).date().isoformat())] = c
    return out


def score():
    a, b = closes("cper"), closes("gld")
    ks = sorted(set(a) & set(b)); r = {k: math.log(a[k] / b[k]) for k in ks}
    x = {ks[i]: r[ks[i]] - r[ks[i - 1]] for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
    return S.pct_prior(x, 252, 200, by_index=True)


def mk(tag, is_ev, d, cool):
    def f():
        return S.events(score(), is_ev, lambda q: 0.3 <= q <= 0.7, d, 1, "HG-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", lambda q: q >= 0.90, +1, 1), "H2": mk("H2", lambda q: q >= 0.90, +1, 3),
        "H3": mk("H3", lambda q: q <= 0.10, -1, 1), "H4": mk("H4", lambda q: q <= 0.10, -1, 3)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HG.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHG.json"))
