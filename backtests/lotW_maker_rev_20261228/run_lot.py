"""Lot W: rulare. Reguli: preinregistrare-lotW.md (publicata inainte de rulare). Argumente: B (primar) sau A, contor.
Null: 200 de rulari in care fiecare semnal primeste o directie aleatorie, iar ordinul limita e simulat pe partea aleasa
(rezultatul pentru directia opusa e precalculat in campul 'opp'); media pe tranzactiile umplute."""
import json, random, sys
from lotw import *  # noqa

if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "B"; m_cum = int(sys.argv[2]) if len(sys.argv) > 2 else 114
    ev = collect(events, half)
    tr = [dict(e["real"], t=e["t"], dir=e["dir"], symbol=e["symbol"], liq=e["liq"]) for e in ev if e["real"]]
    net = [e["r"] - e["cost"] for e in tr]; keys = [day_key(e) for e in tr]
    prim = cl(net, keys); gross = cl([e["r"] for e in tr], keys)
    rng = random.Random(f"lotW-null-{half}"); nulls = []
    for _ in range(200):
        xs = []
        for e in ev:
            x = e["real"] if rng.random() < 0.5 else e["opp"]
            if x: xs.append(x["r"] - x["cost"])
        nulls.append(mean(xs))
    yrs = {}
    for e, x in zip(tr, net): yrs.setdefault(year_key(e), []).append(x)
    yrs = {y: [len(v), mean(v)] for y, v in sorted(yrs.items())}; yok = [v for v in yrs.values() if v[0] >= 30]
    srt = sorted(net); side = {}
    for e, x, k in zip(tr, net, keys): side.setdefault("long" if e["dir"] == 1 else "short", []).append((x, k))
    hc = stats2.holm({"W": prim["p"]}, 0.05, m_cum)["W"]
    out = {"half": half, "signals": len(ev), "filled": len(tr), "fill_rate": len(tr) / len(ev), "primary": prim, "gross": gross,
           "mean_cost": mean([e["cost"] for e in tr]), "funding": mean([e["dir"] * e["f"] for e in tr]),
           "null": {"mean": mean(nulls), "p95": sorted(nulls)[190], "real_percentile": sum(x < prim["mean"] for x in nulls) / 200},
           "years": yrs, "years_pos_share_n30": sum(v[1] > 0 for v in yok) / len(yok), "mean_without_top5pct": mean(srt[:int(len(srt) * 0.95)]),
           "sides": {k: cl([a for a, _ in v], [b for _, b in v]) for k, v in side.items()},
           "stress_2x_costs": mean([x - e["cost"] for e, x in zip(tr, net)]), "holm_cum": bool(hc)}
    c = {"holm_lot": prim["p"] < 0.05 and prim["mean"] > 0, "beats_null_95": out["null"]["real_percentile"] >= 0.95,
         "years_2of3": out["years_pos_share_n30"] >= 2 / 3, "no_top5_pos": out["mean_without_top5pct"] > 0}
    c["CASTIGATOR"] = all(c.values()); c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and prim["mean"] > 0 and prim["p"] >= 0.05
    out["verdict"] = c
    json.dump(out, open(f"results_lotW_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
