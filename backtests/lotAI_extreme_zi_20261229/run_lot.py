"""Lot AI: rulare. Reguli: preinregistrare-lotAI.md. Argumente: A/B, contor cumulat."""
import json, sys
from lotai import *  # noqa
M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0
VARS = (("AI1_fade_pompa", "AI1"), ("AI2_revenire_prabusire", "AI2"))
if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    ev = collect(events, half); out = {"half": half, "thr": THR}
    for v, k in VARS:
        evs = [e for e in ev if e["kind"] == k]
        out[v] = analyze(evs, ["1"], day_key, f"lotAI-null-{v}-{half}", M_CUM)["1"]; out[v]["n_events"] = len(evs)
        sub = lambda xs: cl([e["r1"] - e["cost"] for e in xs], [day_key(e) for e in xs]) if len(xs) > 30 else None
        xb = [e for e in evs if e["u_btc"] is not None]
        out[v]["descriptiv"] = {
            "fata_de_BTC_brut": cl([e["dir"] * (e["u1"] - e["u_btc"]) for e in xb], [day_key(e) for e in xb]),
            "zi_extrema_20pct": sub([e for e in evs if abs(e["day_ret"]) >= 0.20]),
            "liquid_50M": sub([e for e in evs if e["liq"] >= 50e6])}
    ps = {v: out[v]["primary"]["p"] for v, _ in VARS}
    hl = stats2.holm(ps, 0.05, 2); hc = stats2.holm(ps, 0.05, M_CUM)
    for v in ps:
        x = out[v]; x["holm_lot"] = bool(hl[v]); x["holm_cum"] = bool(hc[v]); c = x["verdict"]
        c["holm_lot"] = bool(hl[v]) and x["primary"]["mean"] > 0
        c["CASTIGATOR"] = all(c[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos"))
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and x["primary"]["mean"] > 0 and x["primary"]["p"] >= 0.05
    json.dump(out, open(f"results_lotAI_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
