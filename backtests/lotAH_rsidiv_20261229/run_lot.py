"""Lot AH: rulare. Reguli: preinregistrare-lotAH.md. Argumente: A/B, contor cumulat."""
import json, sys
from lotah import *  # noqa
M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0
if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    ev = collect(events, half)
    sets = {"AH1_divergenta": (ev, "1"), "AH2_divergenta_respingere": ([dict(e, u2=e["u1"], f2=e["f1"], r2=e["r1"]) for e in ev if e["rej"]], "2")}
    out = {"half": half}
    for v, (evs, nm) in sets.items():
        out[v] = analyze(evs, [nm], day_key, f"lotAH-null-{v}-{half}", M_CUM)[nm]; out[v]["n_events"] = len(evs)
        sub = lambda xs: cl([e["r" + nm] - e["cost"] for e in xs], [day_key(e) for e in xs]) if len(xs) > 30 else None
        out[v]["descriptiv"] = {"liquid_50M": sub([e for e in evs if e["liq"] >= 50e6]),
                                "rsi_extrem": sub([e for e in evs if (e["dir"] == 1 and e["rsi"] < 35) or (e["dir"] == -1 and e["rsi"] > 65)])}
    ps = {v: out[v]["primary"]["p"] for v in sets}
    hl = stats2.holm(ps, 0.05, 2); hc = stats2.holm(ps, 0.05, M_CUM)
    for v in ps:
        x = out[v]; x["holm_lot"] = bool(hl[v]); x["holm_cum"] = bool(hc[v]); c = x["verdict"]
        c["holm_lot"] = bool(hl[v]) and x["primary"]["mean"] > 0
        c["CASTIGATOR"] = all(c[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos"))
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and x["primary"]["mean"] > 0 and x["primary"]["p"] >= 0.05
    json.dump(out, open(f"results_lotAH_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
