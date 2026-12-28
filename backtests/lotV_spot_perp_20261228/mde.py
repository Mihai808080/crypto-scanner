"""MDE lot N INAINTE de rezultate: numar de evenimente, clustere pe zi si dispersia randamentului FARA SEMN."""
import json, os, sys
from lotv import *  # noqa

if __name__ == "__main__":
    ev = collect(events, "A")
    groups = {"all": ev}
    if any("variant" in e for e in ev): groups = {v: [e for e in ev if e.get("variant") == v] for v in sorted({e["variant"] for e in ev})}
    out = {g: mde(x, "24".split(","), day_key, m_lot=2, m_cum=113) for g, x in groups.items() if x}
    out["params"] = {k: v for k, v in os.environ.items() if k.startswith("V_")}
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.environ.get("MDE_OUT", "mde.json"), "w"), indent=1)
