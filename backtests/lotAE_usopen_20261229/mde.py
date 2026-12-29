"""MDE lot AE INAINTE de rezultate: numara evenimentele si foloseste doar dispersia FARA SEMN (sqrt(mean(u+f)^2)).
Nu se calculeaza nicio medie cu semn, nici semnul adaptiv al lui AE2 (pentru AE2 se numara doar evenimentele de dupa
primele 250 de zile lucratoare)."""
import json, math, statistics as st
from lotae import *  # noqa

if __name__ == "__main__":
    ev = collect(events, "A", procs=3)
    days = sorted({e["t"] for e in ev}); cut = days[WARM] if len(days) > WARM else None
    ev2 = [dict(e, u2=e["u1"], f2=e["f1"]) for e in ev if cut and e["t"] >= cut]
    out = {"AE1": mde(ev, ["1"], day_key, 2, 127), "AE2": mde(ev2, ["2"], day_key, 2, 127),
           "weekdays": len(days), "years": sorted({year_key(e) for e in ev}),
           "events_per_day_median": sorted([sum(1 for _ in g) for g in [[e for e in ev if e["t"] == d] for d in days[::50]]])}
    print(json.dumps(out, indent=1)); json.dump(out, open("mde.json", "w"), indent=1)
