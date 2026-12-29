"""MDE lot AD INAINTE de rezultate: numar de tranzactii, clustere pe zi, dispersia R FARA SEMN, motivele de iesire."""
import collections, json, os, sys
from lotad import *  # noqa

if __name__ == "__main__":
    out = {}
    for v, fn in (("DCA-1H", trades1), ("DW3", trades2)):
        ev = collect(fn, "A")
        out[v] = mde(ev, ["1"], day_key, m_lot=2, m_cum=125)
        out[v]["exit_reasons"] = dict(collections.Counter(e["exit_reason"] for e in ev))
        out[v]["median_sl_pct"] = sorted(e["sl_pct"] for e in ev)[len(ev) // 2]
        out[v]["median_cost_r"] = sorted(e["cost"] for e in ev)[len(ev) // 2]
    print(json.dumps(out, indent=1))
    json.dump(out, open("mde.json", "w"), indent=1)
