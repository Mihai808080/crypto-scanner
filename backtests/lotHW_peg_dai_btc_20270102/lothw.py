"""Lot HW (2027-01-02, idee Mihai): abaterea DAI de la 1 $ pe Coinbase -> BTC. Reguli: preinregistrare-lotHW.md.
p(D) = media inchiderilor orare DAI-USD din ziua D (>= 20 ore) - 1; z(D) fata de cele 90 de zile anterioare (>= 60).
|z| >= 2. H1 peste peg short 24h, H2 peste peg long 24h, H3 sub peg short 24h, H4 sub peg long 24h, H5-H8 la fel 72h.
Intrare D+1 01:00 UTC, pauza = orizontul. Poarta: MDE deff3 lot <= 2,00%."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sig2 as S  # noqa

M_LOT, M_CUM = 8, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
S.PRIMS = {f"H{i}": "24" for i in range(1, 5)} | {f"H{i}": "72" for i in range(5, 9)}
START = S.ms("2020-05-01"); GATE = 0.02
_Z = None


def score():
    global _Z
    if _Z is None:
        d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHW", "dai_usd_1h.json")))
        by = {}
        for r in d: by.setdefault(r[0] * 1000 // S.DAY * S.DAY, []).append(r[4])
        p = {D: sum(v) / len(v) - 1 for D, v in by.items() if len(v) >= 20}
        _Z = S.z_prior(p, 90, 60)
    return _Z


def mk(name, tail, d, cool):
    ev = (lambda z: z >= 2) if tail > 0 else (lambda z: z <= -2)
    return lambda: S.events(score(), ev, lambda z: abs(z) < 1, d, 1, "HW-" + name, START, cool_days=cool)


SPEC = {"H1": (1, -1), "H2": (1, 1), "H3": (-1, -1), "H4": (-1, 1)}
HYPS = {}
for k, (tail, d) in SPEC.items():
    HYPS[k] = mk(k, tail, d, 1)
    j = "H" + str(int(k[1]) + 4); HYPS[j] = mk(j, tail, d, 3)

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HW.json"))
    else:
        m = json.load(open(os.path.join(HERE, "mde_HW.json")))
        run = tuple(h for h in HYPS if m[h]["mde_" + S.PRIMS[h] + "_deff3_lot"] <= GATE)
        print("ruleaza", run); S.stage_run(HYPS, run, M_LOT, M_CUM, os.path.join(HERE, "results_lotHW.json"))
