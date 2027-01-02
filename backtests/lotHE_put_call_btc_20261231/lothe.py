"""Lot HE (2026-12-31): raportul put/call pe actiuni CBOE la extreme -> LONG BTC (contrarian). Reguli: preinregistrare-lotHE.md.
p = percentila PC fata de 252 zile anterioare (>=200). H1 p>=0,90 -> LONG 24h (pauza 1z); H2 idem 72h (3z).
Null C 0,3<=p<=0,7. Intrare D+1 01:00 UTC. Motor sig2 din lotul ET."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "72"}
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHE")


def score():
    pc = {S.ms(k): v for k, v in json.load(open(os.path.join(CD, "pc.json"))).items() if v}
    return S.pct_prior(pc, 252, 200, by_index=True)


def mk(tag, cool):
    def f():
        return S.events(score(), lambda q: q >= 0.90, lambda q: 0.3 <= q <= 0.7, +1, 1, "HE-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", 1), "H2": mk("H2", 3)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HE.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHE.json"))
