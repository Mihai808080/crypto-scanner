"""Lot AF: rulare. Reguli: preinregistrare-lotAF.md. Argumente: A/B, contor cumulat."""
import json, sys
from lotaf import *  # noqa
M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0
VARS = (("AF1_reactie_daily", "AF1", "1"), ("AF2_magnet_daily", "AF2", "2"), ("AF3_reactie_weekly", "AF3", "3"))
if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    ev = collect(events, half); out = {"half": half}
    for v, k, nm in VARS:
        evs = [e for e in ev if e["kind"] == k]
        out[v] = analyze(evs, [nm], day_key, f"lotAF-null-{v}-{half}", M_CUM)[nm]; out[v]["n_events"] = len(evs)
        # descriptiv: varsta POC-ului si doar monede lichide
        age = lambda e: (e["t"] // DAY) - e["poc_day"]
        sub = lambda xs: cl([e["r" + nm] - e["cost"] for e in xs], [day_key(e) for e in xs]) if len(xs) > 30 else None
        lim = 1 if k != "AF3" else 7
        out[v]["descriptiv"] = {"poc_recent": sub([e for e in evs if age(e) <= lim]), "poc_mai_vechi": sub([e for e in evs if age(e) > lim]),
                                "liquid_50M": sub([e for e in evs if e["liq"] >= 50e6])}
    ps = {v: out[v]["primary"]["p"] for v, _, _ in VARS}
    hl = stats2.holm(ps, 0.05, 3); hc = stats2.holm(ps, 0.05, M_CUM)
    for v in ps:
        x = out[v]; x["holm_lot"] = bool(hl[v]); x["holm_cum"] = bool(hc[v]); c = x["verdict"]
        c["holm_lot"] = bool(hl[v]) and x["primary"]["mean"] > 0
        c["CASTIGATOR"] = all(c[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos"))
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and x["primary"]["mean"] > 0 and x["primary"]["p"] >= 0.05
    json.dump(out, open(f"results_lotAF_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
