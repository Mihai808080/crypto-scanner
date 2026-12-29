"""MDE lot AH INAINTE de rezultate: numarare + dispersie fara semn."""
import json
from lotah import *  # noqa
if __name__ == "__main__":
    ev = collect(events, "A"); ev2 = [dict(e, u2=e["u1"], f2=e["f1"]) for e in ev if e["rej"]]
    out = {"AH1": mde(ev, ["1"], day_key, 2, 134), "AH2": mde(ev2, ["2"], day_key, 2, 134)}
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
