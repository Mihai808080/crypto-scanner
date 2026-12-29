"""Lot AG: rulare. Reguli: preinregistrare-lotAG.md. Argumente: A/B, contor cumulat."""
import json, sys
from lotag import *  # noqa
M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0
VARS = (("AG1_tinta_POC", "1"), ("AG2_tinta_POC_stop", "2"))
if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    ev = collect(events, half); out = {"half": half, "share_hit_poc_24h": mean([1.0 if e["hit_poc"] else 0.0 for e in ev])}
    for v, nm in VARS:
        out[v] = analyze(ev, [nm], day_key, f"lotAG-null-{v}-{half}", M_CUM)[nm]; out[v]["n_events"] = len(ev)
        sub = lambda xs: cl([e["r" + nm] - e["cost"] for e in xs], [day_key(e) for e in xs]) if len(xs) > 30 else None
        out[v]["descriptiv"] = {"liquid_50M": sub([e for e in ev if e["liq"] >= 50e6])}
    ps = {v: out[v]["primary"]["p"] for v, _ in VARS}
    hl = stats2.holm(ps, 0.05, 2); hc = stats2.holm(ps, 0.05, M_CUM)
    for v in ps:
        x = out[v]; x["holm_lot"] = bool(hl[v]); x["holm_cum"] = bool(hc[v]); c = x["verdict"]
        c["holm_lot"] = bool(hl[v]) and x["primary"]["mean"] > 0
        c["CASTIGATOR"] = all(c[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos"))
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and x["primary"]["mean"] > 0 and x["primary"]["p"] >= 0.05
    json.dump(out, open(f"results_lotAG_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
