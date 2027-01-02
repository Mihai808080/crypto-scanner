"""Serii zilnice Yahoo din cache lotII (TLT, SLV, EURUSD) -> {D ms: ln(P_D / P_D-1)}.
ETF: D = data de la New York (bara incepe 13:30/14:30 UTC). FX: bara incepe 00:00 Londra (23:00 UTC vara, 00:00 UTC iarna),
deci D = data UTC a (marca de timp + 1 ora) = data de la Londra."""
import json, math, os, sys, glob
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotII")


def rets(name, adj, fx):
    j = json.load(open(os.path.join(CD, name + ".json")))["chart"]["result"][0]
    px = j["indicators"]["adjclose"][0]["adjclose"] if adj else j["indicators"]["quote"][0]["close"]
    out = {}
    for t, c in zip(j["timestamp"], px):
        if c is not None and c > 0:
            out[S.ms(datetime.fromtimestamp(t + (3600 if fx else 0), timezone.utc).date().isoformat())] = c
    ks = sorted(out)
    return {ks[i]: math.log(out[ks[i]] / out[ks[i - 1]]) for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 5 * S.DAY}
