"""Lot CH (2026-12-31): arderi de stablecoin (H1) si soldurile USDT+USDC de pe burse (H2/H3), DeFiLlama. Reguli: preinregistrare-lotCH.md."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sigcore as S  # noqa

M_LOT, M_CUM = 3, 220; RUN_HYPS = ("H2", "H3")  # H1 sarita la MDE (2,07% > 2%); Holm in lot ramane pe m = 3
C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache")


def burn_z():
    d = json.load(open(os.path.join(C, "lotBW", "stable.json")))
    u = {int(k): v for k, v in d["usdt"].items()}; c = {int(k): v for k, v in d["usdc"].items()}
    T = {t: u[t] + c[t] for t in u if t in c}
    x = {t: T[t] / T[t - S.DAY] - 1 for t in T if t - S.DAY in T and T[t - S.DAY] > 0}
    return S.z_prior(x, 90, 60)


def cex_p():
    B = {}
    for f in glob.glob(os.path.join(C, "lotCH", "stab_*.json")):
        for t, v in json.load(open(f)):
            if t % 86400 == 0 and v > 0: B.setdefault(os.path.basename(f), {})[t * 1000] = v
    days = sorted({t for e in B.values() for t in e}); y = {}
    for D in days:
        num = den = 0.0
        for e in B.values():
            if D in e and D + S.DAY in e: num += e[D + S.DAY] - e[D]; den += e[D]
        if den > 0: y[D] = num / den
    return S.pct_prior(y, 90, 60)


HYPS = {"H1": lambda: S.events(burn_z(), lambda z: z <= -2, lambda z: abs(z) < 1, -1, 1, "CH-H1", S.ms("2020-03-01")),
        "H2": lambda: S.events(cex_p(), lambda p: p >= 0.9, lambda p: 0.25 <= p <= 0.75, 1, 6, "CH-H2", S.ms("2023-02-01")),
        "H3": lambda: S.events(cex_p(), lambda p: p <= 0.1, lambda p: 0.25 <= p <= 0.75, -1, 6, "CH-H3", S.ms("2023-02-01"))}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_CH.json"))
    else: S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCH.json"))
