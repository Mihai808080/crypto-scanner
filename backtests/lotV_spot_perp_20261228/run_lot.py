"""Lot V: rulare. Reguli: preinregistrare-lotV.md (publicata inainte de rulare). Argumente: A sau B (seiful), contor."""
import json, sys
from lotv import *  # noqa

if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"; m_cum = int(sys.argv[2]) if len(sys.argv) > 2 else 113
    ev = collect(events, half)
    out = {"half": half}
    for v in ("V1", "V2"):
        out[v] = analyze([e for e in ev if e["variant"] == v], ["24"], day_key, f"lotV-null-{v}-{half}", m_cum)
    ps = {v: out[v]["24"]["primary"]["p"] for v in ("V1", "V2")}
    hl = stats2.holm(ps, 0.05, 2)
    for v in ("V1", "V2"):
        x = out[v]["24"]; x["holm_lot"] = bool(hl[v])
        x["verdict"]["holm_lot"] = bool(hl[v]) and x["primary"]["mean"] > 0
        c = x["verdict"]; c["CASTIGATOR"] = all(c[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos"))
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and x["primary"]["mean"] > 0 and x["primary"]["p"] >= 0.05
    json.dump(out, open(f"results_lotV_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
