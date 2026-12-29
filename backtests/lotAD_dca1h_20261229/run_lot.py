"""Lot AD: rulare. Reguli: preinregistrare-lotAD.md (publicata inainte de rulare). Argument: A sau B (seiful), contor cumulat."""
import json, sys
from lotad import *  # noqa

M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0

if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    out = {"half": half}
    for v, fn in (("AD1_DCA-1H", trades1), ("AD2_DW3", trades2)):
        ev = collect(fn, half)
        out[v] = analyze(ev, ["1"], day_key, f"lotAD-null-{v}-{half}", M_CUM)["1"]
        out[v]["n_events"] = len(ev)
        out[v]["exit_reasons"] = {r: [sum(1 for e in ev if e["exit_reason"] == r), mean([e["r1"] - e["cost"] for e in ev if e["exit_reason"] == r])]
                                  for r in sorted({e["exit_reason"] for e in ev})}
    # Holm pe cele doua variante: m=2 in lot, m=M_CUM cumulat; verdictul se recalculeaza cu Holm-ul corect
    ps = {v: out[v]["primary"]["p"] for v in ("AD1_DCA-1H", "AD2_DW3")}
    hl = stats2.holm(ps, 0.05, 2); hc = stats2.holm(ps, 0.05, M_CUM)
    for v in ps:
        x = out[v]; x["holm_lot"] = bool(hl[v]); x["holm_cum"] = bool(hc[v])
        c = x["verdict"]; c["holm_lot"] = bool(hl[v]) and x["primary"]["mean"] > 0
        c["CASTIGATOR"] = all(c[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos"))
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and x["primary"]["mean"] > 0 and x["primary"]["p"] >= 0.05
    out["sens"] = SENS
    json.dump(out, open(f"results_lotAD_{half}" + (f"_sens_{SENS}" if SENS else "") + ".json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
