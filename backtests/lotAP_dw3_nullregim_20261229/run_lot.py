"""Lot AP — rulare (DUPA pre-inregistrare). Uz: python run_lot.py  (A, apoi seiful B, apoi A+B)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotap import *  # noqa
import lotap
from multiprocessing import Pool

AD_N = {("A", "DCA-1H"): 14526, ("A", "DW3"): 14524, ("B", "DCA-1H"): 12605, ("B", "DW3"): 12605}


def pct(v, arr): return sum(1 for x in arr if x < v) / len(arr)


def summarize(res, nm):
    tr = [t for r in res if r for t in r[nm]["trades"]]
    agg = {}
    for r in res:
        if not r: continue
        for k, (S, C) in r[nm]["agg"].items():
            a = agg.setdefault(k, [[0.0] * lotap.NNULL, [0] * lotap.NNULL])
            for i in range(lotap.NNULL): a[0][i] += S[i]; a[1][i] += C[i]
    nets = [t["net"] for t in tr]
    out = {"n": len(tr), "real": cl(nets, [day_key(t) for t in tr])}
    for sd, cond in (("all", lambda t: True), ("long", lambda t: t["dir"] == 1), ("short", lambda t: t["dir"] == -1)):
        sub = [t["net"] for t in tr if cond(t)]
        if not sub: continue
        rm = mean(sub)
        for tag in ("B", "B0"):
            S, C = agg[f"{tag}_{sd}"]; nb = sorted(S[i] / C[i] for i in range(lotap.NNULL) if C[i])
            out[f"null{tag}_{sd}"] = {"real_mean": rm, "n": len(sub), "null_mean": mean(nb), "null_p95": nb[int(0.95 * len(nb))],
                                      "real_percentile": pct(rm, nb), "mean_count": mean(C)}
    for tag in ("B", "B0"):
        pr = [t for t in tr if t["null" + tag] is not None]
        out[f"paired_{tag}"] = cl([t["net"] - t["null" + tag] for t in pr], [day_key(t) for t in pr])
    return out, tr


if __name__ == "__main__":
    out = {}; alltr = {"DCA-1H": [], "DW3": []}
    for half in ("A", "B"):
        with Pool(4) as p: res = p.map(lotap.coin, universe(half), chunksize=2)
        for nm in ("DCA-1H", "DW3"):
            o, tr = summarize(res, nm); out[f"{half}_{nm}"] = o; alltr[nm] += tr
            o["n_matches_lotAD"] = (o["n"] == AD_N[(half, nm)])
            b = o["nullB_all"]; pb = o["paired_B"]; b0 = o["nullB0_all"]
            print(f"{half} {nm}: n={o['n']} (AD {AD_N[(half, nm)]}) real={o['real']['mean']:+.3f}R | null B {b['null_mean']:+.3f}R "
                  f"p95 {b['null_p95']:+.3f} -> bate {b['real_percentile']*100:.0f}% | pereche {pb['mean']:+.3f}R "
                  f"CI[{pb['ci'][0]:+.3f};{pb['ci'][1]:+.3f}] p={pb['p']:.2g} | B0 {b0['null_mean']:+.3f}R ({b0['real_percentile']*100:.0f}%) | "
                  f"long {o['nullB_long']['real_mean']:+.3f} vs {o['nullB_long']['null_mean']:+.3f} | short {o['nullB_short']['real_mean']:+.3f} vs {o['nullB_short']['null_mean']:+.3f}",
                  flush=True)
    for nm in ("DCA-1H", "DW3"):
        pr = [t for t in alltr[nm] if t["nullB"] is not None]
        out[f"AB_{nm}_paired_B"] = cl([t["net"] - t["nullB"] for t in pr], [day_key(t) for t in pr])
        x = out[f"AB_{nm}_paired_B"]
        print(f"A+B {nm} pereche real-nullB: {x['mean']:+.3f}R CI[{x['ci'][0]:+.3f};{x['ci'][1]:+.3f}] p={x['p']:.2g}")
        out[f"verdict_{nm}"] = {"A_beats_nullB_95": out[f"A_{nm}"]["nullB_all"]["real_percentile"] >= 0.95,
                                "B_beats_nullB_95": out[f"B_{nm}"]["nullB_all"]["real_percentile"] >= 0.95}
        out[f"verdict_{nm}"]["TRECE_NULL_REGIM"] = all(out[f"verdict_{nm}"].values())
        print(nm, out[f"verdict_{nm}"])
    json.dump(out, open("results_lotAP.json", "w"), indent=1, default=float)
