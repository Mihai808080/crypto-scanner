"""Lot R: rulare. Reguli: preinregistrare-lotR.md (publicata inainte de rulare). Argument: contorul cumulat."""
import json, sys
from lotr import *  # noqa

M_CUM = int(sys.argv[1]) if len(sys.argv) > 1 else 0
SEIF = len(sys.argv) > 2 and sys.argv[2] == "B"

if __name__ == "__main__":
    syms = seif_top10() if SEIF else SYMS
    ev = collect_r(syms)
    out = analyze(ev, ["v"], day_key, "lotR-null-B" if SEIF else "lotR-null", M_CUM)
    out["exits"] = {w: [sum(e["why"] == w for e in ev), mean([e["rv"] - e["cost"] for e in ev if e["why"] == w])] for w in ("vwap", "zi")}
    out["by_sym"] = {s: cl([e["rv"] - e["cost"] for e in ev if e["symbol"] == s], [day_key(e) for e in ev if e["symbol"] == s]) for s in syms}
    json.dump(out, open("results_lotR_B.json" if SEIF else "results_lotR.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
