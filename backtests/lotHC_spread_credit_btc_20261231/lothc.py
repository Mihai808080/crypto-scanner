"""Lot HC (2026-12-31): spread-ul de credit HYG/LQD -> BTC 24h/72h. Reguli: preinregistrare-lotHC.md.
x(D) = d ln(HYG_adj/LQD_adj); p = percentila fata de 252 zile anterioare (>=200).
H1 p<=0,10 -> SHORT 24h (pauza 1z); H2 idem 72h (3z); H3 p>=0,90 -> LONG 24h; H4 idem 72h. Null C 0,3<=p<=0,7.
Regula de duplicat: Jaccard(zile H1, zile ET-H2) >= 0,50 -> H1/H2 sarite (familia ET). Motor sig2 din lotul ET."""
import glob, json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
ETD = glob.glob(os.path.join(HERE, "..", "lotET_*"))[0]
sys.path.insert(0, ETD)
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "72", "H3": "24", "H4": "72"}
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHC")


def closes(name):
    j = json.load(open(os.path.join(CD, name + ".json")))["chart"]["result"][0]
    out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["adjclose"][0]["adjclose"]):
        if c is not None and c > 0: out[S.ms(datetime.fromtimestamp(t, timezone.utc).date().isoformat())] = c
    return out


def score():
    h, l = closes("hyg"), closes("lqd")
    ks = sorted(set(h) & set(l)); r = {k: math.log(h[k] / l[k]) for k in ks}
    x = {ks[i]: r[ks[i]] - r[ks[i - 1]] for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
    return S.pct_prior(x, 252, 200, by_index=True)


def mk(tag, is_ev, d, cool):
    def f():
        return S.events(score(), is_ev, lambda q: 0.3 <= q <= 0.7, d, 1, "HC-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", lambda q: q <= 0.10, -1, 1), "H2": mk("H2", lambda q: q <= 0.10, -1, 3),
        "H3": mk("H3", lambda q: q >= 0.90, +1, 1), "H4": mk("H4", lambda q: q >= 0.90, +1, 3)}


def dup_check():
    sys.path.insert(0, ETD); import lotet as E  # noqa
    a = {D for D, q in score().items() if q <= 0.10 and D >= START}
    b = {D for D, q in E.series("hyg", True).items() if q <= 0.10 and D >= START}
    j = len(a & b) / len(a | b); print("Jaccard zile H1 vs ET-H2: %.3f (|A| %d, |B| %d, comune %d)" % (j, len(a), len(b), len(a & b)))
    json.dump({"jaccard": j, "A": len(a), "B": len(b), "comune": len(a & b), "duplicat": j >= 0.5}, open(os.path.join(HERE, "dup_HC.json"), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup_check()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HC.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHC.json"))
