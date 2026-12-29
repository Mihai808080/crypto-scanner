"""MDE lot AG INAINTE de rezultate: numarare + dispersie fara semn (sqrt(mean((u+f)^2)))."""
import json
from lotag import *  # noqa
if __name__ == "__main__":
    ev = collect(events, "A", procs=2)
    out = {"AG": mde(ev, ["1", "2"], day_key, 2, 132)}
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
