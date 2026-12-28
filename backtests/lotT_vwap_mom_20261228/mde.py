"""MDE lot T INAINTE de rezultate: numar de evenimente, clustere pe zi si dispersia randamentului FARA SEMN."""
import json, os
from lott import *  # noqa

if __name__ == "__main__":
    ev = collect(events, "A")
    out = {"all": mde(ev, ["v"], day_key, m_lot=1, m_cum=111), "exit_vwap_share": mean([e["why"] == "vwap" for e in ev]),
           "hours_mean": mean([(e["ex"] - e["e0"]) / H for e in ev]), "n_symbols": len({e["symbol"] for e in ev})}
    print(json.dumps(out, indent=1))
    json.dump(out, open("mde.json", "w"), indent=1)
