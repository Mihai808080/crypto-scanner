"""MDE lot AF INAINTE de rezultate: numarare + dispersie fara semn."""
import json
from lotaf import *  # noqa
if __name__ == "__main__":
    ev = collect(events, "A")
    e1 = [e for e in ev if e["kind"] == "AF1"]; e2 = [e for e in ev if e["kind"] == "AF2"]; e3 = [e for e in ev if e["kind"] == "AF3"]
    out = {"AF1": mde(e1, ["1"], day_key, 3, 130), "AF2": mde(e2, ["2"], day_key, 3, 130), "AF3": mde(e3, ["3"], day_key, 3, 130)}
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
