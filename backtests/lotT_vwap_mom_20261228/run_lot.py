"""Lot T: rulare. Reguli: preinregistrare-lotT.md (publicata inainte de rulare). Argumente: A sau B (seiful), contor."""
import json, sys
from lott import *  # noqa

if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"; m_cum = int(sys.argv[2]) if len(sys.argv) > 2 else 111
    ev = collect(events, half)
    out = analyze(ev, ["v"], day_key, f"lotT-null-{half}", m_cum)
    out["half"] = half
    out["exits"] = {w: [sum(e["why"] == w for e in ev), mean([e["rv"] - e["cost"] for e in ev if e["why"] == w])] for w in ("vwap", "zi")}
    json.dump(out, open(f"results_lotT_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
