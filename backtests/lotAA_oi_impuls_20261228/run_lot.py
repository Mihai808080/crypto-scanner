"""Lot AA: rulare. Reguli: preinregistrare-lotAA.md (publicata inainte de rulare). Argument: A sau B (seiful)."""
import json, sys
from lotaa import *  # noqa

M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0

if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    ev = collect(events, half)
    out = analyze(ev, "1,4".split(","), day_key, f"lotAA-null-{half}", M_CUM)
    out["half"] = half
    json.dump(out, open(f"results_lotAA_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
