"""MDE lot R INAINTE de rezultate: numar de evenimente, clustere pe zi si dispersia randamentului FARA SEMN."""
import json, os
from lotr import *  # noqa

if __name__ == "__main__":
    ev = collect_r()
    out = {"all": mde(ev, ["v"], day_key, m_lot=1), "by_sym": {s: sum(e["symbol"] == s for e in ev) for s in SYMS},
           "exit_vwap_share": mean([e["why"] == "vwap" for e in ev]), "hours_mean": mean([(e["ex"] - e["e0"]) / H for e in ev]),
           "params": {"K": K}}
    print(json.dumps(out, indent=1))
    json.dump(out, open(os.environ.get("MDE_OUT", "mde.json"), "w"), indent=1)
