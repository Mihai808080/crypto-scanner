"""MDE lot AL INAINTE de rezultate: numarare + dispersie fara semn; plus marimea intarzierii (gap), fara randamente."""
import json, statistics as st
from lotal import *  # noqa
if __name__ == "__main__":
    ev = collect(events, "A"); out = {}
    for g in ("LAG", "CTRL"):
        evs = [e for e in ev if e["grp"] == g]
        m = mde(evs, ["1", "4"], day_key, 2, 140)
        m["gap_median"] = st.median(e["gap"] for e in evs) if evs else None
        m["gap_mean"] = st.mean(e["gap"] for e in evs) if evs else None
        out[g] = m
    print(json.dumps(out, indent=1, default=str)); json.dump(out, open("mde.json", "w"), indent=1, default=str)
