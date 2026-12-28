"""DESCRIPTIV (fara vot, nu e varianta, contorul nu creste): M1 de baza pe cele 32 de monede nevazute,
media R cu CI cluster pe luna, pe monede, pe ani. Rulat DUPA testul N1; nu schimba verdictul N1."""
import json, math
from datetime import datetime, timezone
from n1 import *  # noqa
from backtests.search import stats2
ex, missing, cover = m1_trades_extra()
mean = lambda xs: sum(xs) / len(xs)
def cl(ts, kf):
    g = {}
    for t in ts: g.setdefault(kf(t), []).append(t["R"])
    m = mean([t["R"] for t in ts]); n = len(ts); G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n; tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}
mon = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m")
yr = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).year
out = {"all": cl(ex, mon),
       "pf": sum(t["R"] for t in ex if t["R"] > 0) / -sum(t["R"] for t in ex if t["R"] < 0),
       "win": sum(1 for t in ex if t["R"] > 0) / len(ex),
       "long": mean([t["R"] for t in ex if t["dir"] == 1]), "short": mean([t["R"] for t in ex if t["dir"] == -1]),
       "by_year": {y: [sum(1 for t in ex if yr(t) == y), mean([t["R"] for t in ex if yr(t) == y])] for y in sorted({yr(t) for t in ex})},
       "by_symbol": {s: [sum(1 for t in ex if t["symbol"] == s), mean([t["R"] for t in ex if t["symbol"] == s])] for s in sorted({t["symbol"] for t in ex})},
       "old_coins_listed_by_2021": cl([t for t in ex if cover[t["symbol"]] < 1640995200000], mon),
       "without_top5pct": mean(sorted([t["R"] for t in ex])[: int(len(ex) * 0.95)])}
out["symbols_positive"] = sum(1 for v in out["by_symbol"].values() if v[1] > 0)
print(json.dumps(out, indent=1, default=str))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "descriptiv_baza_m1.json"), "w"), indent=1)
