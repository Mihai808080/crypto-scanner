"""Lot CJ (2026-12-31): confirmarea CH-H3. H1: semnal fara Binance -> short BTC; H2: semnal CH-H3 -> short ETH. Reguli: preinregistrare-lotCJ.md."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sigcore as S  # noqa

M_LOT, M_CUM = 2, 220; RUN_HYPS = ("H1", "H2"); START = S.ms("2023-02-01")
C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache")


def cex_p(exclude=()):
    B = {}
    for f in glob.glob(os.path.join(C, "lotCH", "stab_*.json")):
        nm = os.path.basename(f)[5:-5]
        if nm in exclude: continue
        for t, v in json.load(open(f)):
            if t % 86400 == 0 and v > 0: B.setdefault(nm, {})[t * 1000] = v
    days = sorted({t for e in B.values() for t in e}); y = {}
    for D in days:
        num = den = 0.0
        for e in B.values():
            if D in e and D + S.DAY in e: num += e[D + S.DAY] - e[D]; den += e[D]
        if den > 0: y[D] = num / den
    return S.pct_prior(y, 90, 60)


def eth():
    import evkit as K
    c = K.Coin("ETHUSDT"); S._C["c"] = c; S._C["em"] = S.ema([r[4] for r in c.rows])


def h1():
    S._C.clear(); return S.events(cex_p(("binance-cex",)), lambda p: p <= 0.1, lambda p: 0.25 <= p <= 0.75, -1, 6, "CJ-H1", START)


def h2():
    S._C.clear(); eth(); return S.events(cex_p(), lambda p: p <= 0.1, lambda p: 0.25 <= p <= 0.75, -1, 6, "CJ-H2", START)


HYPS = {"H1": h1, "H2": h2}

if __name__ == "__main__":
    if sys.argv[1] == "mde":
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_CJ.json"))
        a = {D for D, p in cex_p(("binance-cex",)).items() if p <= 0.1 and D >= START}
        b = {D for D, p in cex_p().items() if p <= 0.1 and D >= START}
        print("suprapunere zile: fara Binance", len(a), "toate", len(b), "comune", len(a & b))
    else: S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCJ.json"))
