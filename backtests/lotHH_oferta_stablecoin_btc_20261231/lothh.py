"""Lot HH (2026-12-31): cresterea pe 7 zile a ofertei USDT+USDC (DeFiLlama, cache lotBW) -> BTC. Reguli: preinregistrare-lotHH.md.
x(D) = S(D)/S(D-7) - 1; p = percentila fata de 365 de zile anterioare (>= 250).
H1 p>=0,90 -> LONG 72h (pauza 3z); H2 p<=0,10 -> SHORT 72h (3z); H3 p>=0,90 -> LONG 24h (1z); H4 p<=0,10 -> SHORT 24h (1z).
Null C 0,3<=p<=0,7. Motor sig2 din lotul ET. 'dup' = Jaccard fata de zilele BW-H1 (z>=2 pe emisiunea zilnica)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "72", "H2": "72", "H3": "24", "H4": "24"}
START = S.ms("2019-10-01")
_S = {}


def supply():
    if not _S:
        d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotBW", "stable.json")))
        u = {int(k): v for k, v in d["usdt"].items()}; c = {int(k): v for k, v in d["usdc"].items()}
        _S.update({t: u[t] + c[t] for t in u if t in c})
    return _S


def score():
    s = supply(); x = {t: s[t] / s[t - 7 * S.DAY] - 1 for t in s if t - 7 * S.DAY in s and s[t - 7 * S.DAY] > 0}
    return S.pct_prior(x, 365, 250)


def mk(tag, is_ev, d, cool):
    def f():
        return S.events(score(), is_ev, lambda q: 0.3 <= q <= 0.7, d, 1, "HH-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", lambda q: q >= 0.90, +1, 3), "H2": mk("H2", lambda q: q <= 0.10, -1, 3),
        "H3": mk("H3", lambda q: q >= 0.90, +1, 1), "H4": mk("H4", lambda q: q <= 0.10, -1, 1)}


def dup():
    s = supply(); x = {t: s[t] / s[t - S.DAY] - 1 for t in s if t - S.DAY in s and s[t - S.DAY] > 0}
    z = S.z_prior(x, 90, 60); bw = {t for t, v in z.items() if v >= 2 and S.ms("2020-03-01") <= t <= S.LAST}
    p = score(); out = {}
    for h, f in (("H1/H3", lambda q: q >= 0.9), ("H2/H4", lambda q: q <= 0.1)):
        a = {t for t, v in p.items() if f(v) and START <= t <= S.LAST}
        out[h] = {"zile": len(a), "BW": len(bw), "comune": len(a & bw), "jaccard": len(a & bw) / len(a | bw), "din_BW_in_H": len(a & bw) / len(bw)}
    json.dump(out, open(os.path.join(HERE, "dup_HH.json"), "w"), indent=1); print(out)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HH.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHH.json"))
