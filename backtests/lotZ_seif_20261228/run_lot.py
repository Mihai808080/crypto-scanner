"""Lot Z: Z1 confirmare M1 pe seif (+ null 200), Z2 executie pesimista pe seif. Reguli: preinregistrare-lotZ.md."""
import json, math, random
from multiprocessing import Pool
from lotz import *  # noqa
import importlib.util as _iu
_sp = _iu.spec_from_file_location("lotA_run", os.path.join(HERE, "..", "lotA_m1_20261228", "run_lot.py"))
_la = _iu.module_from_spec(_sp); _sp.loader.exec_module(_la)
cl_mean, mean, yr, NNULL = _la.cl_mean, _la.mean, _la.yr, _la.NNULL  # acelasi calcul statistic ca in lotul A
from backtests.search import stats2
KEEP = ("symbol", "dir", "known_ts", "exit_ts", "exit_reason", "gross", "fee", "slip", "fund", "net", "liq")

def task(sym):
    D = load(sym)
    real = [{k: t[k] for k in KEEP} for t in run(sym, D)]
    pess = [{k: t[k] for k in KEEP} for t in run_pess(sym, D)]
    nul = []
    for s in range(NNULL):
        tr = run(sym, D, random.Random(f"seif-null-{s}-{sym}"))
        nul.append((sum(t["net"] for t in tr), len(tr)))
    return sym, real, pess, nul

def block(tr):
    p = cl_mean(tr); years = {y: [sum(1 for t in tr if yr(t) == y), mean([t["net"] for t in tr if yr(t) == y])] for y in sorted({yr(t) for t in tr})}
    yok = [v for v in years.values() if v[0] >= 30]; srt = sorted(t["net"] for t in tr)
    return {"primary": p, "years": years, "years_pos_share_n30": sum(1 for v in yok if v[1] > 0) / len(yok),
            "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]),
            "components": {k: mean([t[k] for t in tr]) for k in ("gross", "fee", "slip", "fund", "net")},
            "long": cl_mean([t for t in tr if t["dir"] == 1]), "short": cl_mean([t for t in tr if t["dir"] == -1]),
            "win": mean([1.0 if t["net"] > 0 else 0.0 for t in tr])}

if __name__ == "__main__":
    syms = universe_B()
    with Pool(4) as p: res = p.map(task, syms)
    z1 = [t for r in res for t in r[1]]; z2 = [t for r in res for t in r[2]]
    nm = [sum(r[3][s][0] for r in res) / max(1, sum(r[3][s][1] for r in res)) for s in range(NNULL)]
    out = {"n_symbols": len(syms), "Z1": block(z1), "Z2": block(z2)}
    out["Z1"]["null"] = {"mean": mean(nm), "p95": sorted(nm)[int(0.95 * NNULL)], "real_percentile": sum(1 for x in nm if x < out["Z1"]["primary"]["mean"]) / NNULL}
    out["Z2"]["holm_m1"] = stats2.holm({"Z2": out["Z2"]["primary"]["p"]}, 0.05, 1)
    out["Z2"]["holm_m93"] = stats2.holm({"Z2": out["Z2"]["primary"]["p"]}, 0.05, 93)
    z1p = out["Z1"]["primary"]
    out["Z1"]["verdict"] = {"mean_pos_p05": z1p["mean"] > 0 and z1p["p"] < 0.05, "beats_null_95": out["Z1"]["null"]["real_percentile"] >= 0.95,
                            "years_2of3": out["Z1"]["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": out["Z1"]["mean_without_top5pct"] > 0}
    out["Z1"]["verdict"]["CONFIRMAT"] = all(out["Z1"]["verdict"].values())
    out["Z2"]["verdict"] = {"holm_lot": out["Z2"]["holm_m1"]["Z2"] and out["Z2"]["primary"]["mean"] > 0,
                            "years_2of3": out["Z2"]["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": out["Z2"]["mean_without_top5pct"] > 0}
    out["Z2"]["verdict"]["CASTIGATOR"] = all(out["Z2"]["verdict"].values())
    out["portfolio_descriptiv"] = {"Z1_cap20_1pct": capped_portfolio(z1, 20, 0.01), "Z1_cap10_1pct": capped_portfolio(z1, 10, 0.01),
                                   "Z2_cap20_1pct": capped_portfolio(z2, 20, 0.01)}
    json.dump(out, open("results_lotZ.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
