"""Lot CI (2026-12-31): skew 25-delta din tranzactiile publice Deribit, 06:00-08:00 UTC. Reguli: preinregistrare-lotCI.md.
Cheia zilei in sigcore e D-1, ca intrarea (D-1 + 1 zi + 8h) sa cada la D 08:00 UTC."""
import json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sigcore as S  # noqa

M_LOT, M_CUM = 2, 220; RUN_HYPS = ("H1", "H2")
MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))


def expiry_ms(code):
    d, m, y = int(code[:-5]), MON[code[-5:-2]], 2000 + int(code[-2:])
    return int(datetime(y, m, d, 8, tzinfo=timezone.utc).timestamp() * 1000)


def skew_series():
    out = {}
    for ln in open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCI", "trades.jsonl"), encoding="utf-8"):
        r = json.loads(ln); P = [0.0, 0.0]; C = [0.0, 0.0]; nP = nC = 0
        for ts, ins, iv, idx, amt in r["t"]:
            try:
                _, ex, k, cp = ins.split("-"); k = float(k); T = (expiry_ms(ex) - ts) / (365.25 * S.DAY)
            except Exception:
                continue
            if not iv or iv <= 0 or not (5 / 365.25 <= T <= 45 / 365.25): continue
            sg = iv / 100; d1 = (math.log(idx / k) + 0.5 * sg * sg * T) / (sg * math.sqrt(T))
            if cp == "P" and -0.35 <= N(d1) - 1 <= -0.15: P[0] += iv * amt; P[1] += amt; nP += 1
            elif cp == "C" and 0.15 <= N(d1) <= 0.35: C[0] += iv * amt; C[1] += amt; nC += 1
        if nP >= 5 and nC >= 5: out[S.ms(r["day"])] = P[0] / P[1] - C[0] / C[1]
    return out


def score():
    return {D - S.DAY: p for D, p in S.pct_prior(skew_series(), 60, 40, by_index=True).items()}


START = S.ms("2024-11-01")
HYPS = {"H1": lambda: S.events(score(), lambda p: p >= 0.9, lambda p: 0.25 <= p <= 0.75, 1, 8, "CI-H1", START),
        "H2": lambda: S.events(score(), lambda p: p <= 0.1, lambda p: 0.25 <= p <= 0.75, -1, 8, "CI-H2", START)}

if __name__ == "__main__":
    if sys.argv[1] == "mde":
        sk = skew_series(); ks = sorted(sk)
        print("zile cu skew", len(sk), "de la", datetime.fromtimestamp(ks[0] / 1000, timezone.utc).date(),
              "mediana %.2f p10 %.2f p90 %.2f" % tuple(sorted(sk.values())[int(len(sk) * q)] for q in (0.5, 0.1, 0.9)))
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_CI.json"))
    else: S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCI.json"))
