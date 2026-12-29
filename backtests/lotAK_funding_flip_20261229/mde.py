"""MDE lot AK INAINTE de rezultate: numarare + dispersie fara semn (doar pret)."""
import json
from lotak import *  # noqa
if __name__ == "__main__":
    ev = collect(events, "A"); out = {}
    for k in ("AK1", "AK2"):
        out[k] = mde([e for e in ev if e["kind"] == k], ["1"], day_key, 2, 138)
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
