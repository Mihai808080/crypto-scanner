"""F3 pe SEIFUL B: F2 doar cand |funding anterior| >= 0,3%. Reguli: preinregistrare-F3.md (publicata inainte)."""
import json
from multiprocessing import Pool
from lotf import *  # noqa
from run_lot import variant
from backtests.search import stats2

F3_THR = 0.003


def task(s):
    return [e for e in events(s) if abs(e["fr_prev"]) >= F3_THR]


if __name__ == "__main__":
    with Pool(4) as p: res = p.map(task, universe("B"))
    ev = [e for r in res for e in r]
    v = variant(ev, "r2", -1)
    v["holm_m96"] = stats2.holm({"F3": v["primary"]["p"]}, 0.05, 96)["F3"]
    c = {"mean_pos_p05": v["primary"]["mean"] > 0 and v["primary"]["p"] < 0.05, "beats_null_95": v["null"]["real_percentile"] >= 0.95,
         "years_2of3": v["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": v["mean_without_top5pct"] > 0}
    c["CASTIGATOR"] = all(c.values())
    c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and v["primary"]["mean"] > 0 and v["primary"]["p"] >= 0.05
    v["verdict"] = c
    out = {"universe": "B_seif", "n_events": len(ev), "F3": v}
    json.dump(out, open("results_F3_seif.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
