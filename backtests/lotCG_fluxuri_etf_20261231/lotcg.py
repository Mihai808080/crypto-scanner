"""Lot CG (2026-12-31): fluxurile nete zilnice ale ETF-urilor spot BTC (TFTC), cu o zi intarziere. Reguli: preinregistrare-lotCG.md."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sigcore as S  # noqa

M_LOT, M_CUM = 2, 220; START = S.ms("2024-03-11"); RUN_HYPS = ("H1", "H2")


def score():
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCG", "tftc_btc_etf.json"), encoding="utf-8"))
    F = {S.ms(r["date"]): r["netFlowUsd"] for r in d["days"] if r.get("netFlowUsd") is not None}
    return S.pct_prior(F, 60, 40, by_index=True)


HYPS = {"H1": lambda: S.events(score(), lambda p: p >= 0.9, lambda p: 0.25 <= p <= 0.75, 1, 14, "CG-H1", START),
        "H2": lambda: S.events(score(), lambda p: p <= 0.1, lambda p: 0.25 <= p <= 0.75, -1, 14, "CG-H2", START)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_CG.json"))
    else: S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCG.json"))
