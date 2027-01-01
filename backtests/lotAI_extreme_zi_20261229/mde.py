"""MDE lot AI INAINTE de rezultate: numarare + dispersie fara semn (sqrt(mean((u+f)^2)))."""
import json
from lotai import *  # noqa
if __name__ == "__main__":
    ev = collect(events, "A")
    out = {}
    for k, nm in (("AI1", "1"), ("AI2", "1")):
        evs = [e for e in ev if e["kind"] == k]
        out[k] = mde(evs, [nm], day_key, 2, 136)
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
