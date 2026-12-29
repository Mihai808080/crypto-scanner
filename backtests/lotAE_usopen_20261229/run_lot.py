"""Lot AE: rulare. Reguli: preinregistrare-lotAE.md (publicata inainte de rulare). Argumente: A sau B (seiful), contor cumulat."""
import json, sys
from lotae import *  # noqa

M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0


def desc(ev, nm):
    """descriptiv fara vot: placebo de ora, vara/iarna, monede lichide."""
    net = lambda e: e["r" + nm] - e["cost"]
    pl = [e for e in ev if e["u_pl"] is not None]
    diff = [e["dir"] * (e["u" + nm] + e["f" + nm]) - e["dir"] * e["u_pl"] for e in pl]
    summer = []
    for e in ev:
        a, b = edt(datetime.fromtimestamp(e["t"] / 1000, timezone.utc).year)
        summer.append(a.timestamp() * 1000 <= e["t"] < b.timestamp() * 1000)
    sub = lambda xs: cl([net(e) for e in xs], [day_key(e) for e in xs]) if len(xs) > 30 else None
    return {"window_minus_placebo_gross": cl(diff, [day_key(e) for e in pl]),
            "placebo_net_same_dir": cl([e["dir"] * e["u_pl"] - e["cost"] for e in pl], [day_key(e) for e in pl]),
            "summer_EDT": sub([e for e, s in zip(ev, summer) if s]), "winter_EST": sub([e for e, s in zip(ev, summer) if not s]),
            "liquid_50M": sub([e for e in ev if e["liq"] >= 50e6]),
            "share_long": mean([1.0 if e["dir"] == 1 else 0.0 for e in ev])}


if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    ev = collect(events, half)
    ev2 = adaptive(ev)
    out = {"half": half}
    for v, evs, nm in (("AE1_short", ev, "1"), ("AE2_adaptiv", ev2, "2")):
        out[v] = analyze(evs, [nm], day_key, f"lotAE-null-{v}-{half}", M_CUM)[nm]
        out[v]["n_events"] = len(evs)
        out[v]["descriptiv"] = desc(evs, nm)
    ps = {v: out[v]["primary"]["p"] for v in ("AE1_short", "AE2_adaptiv")}
    hl = stats2.holm(ps, 0.05, 2); hc = stats2.holm(ps, 0.05, M_CUM)
    for v in ps:
        x = out[v]; x["holm_lot"] = bool(hl[v]); x["holm_cum"] = bool(hc[v])
        c = x["verdict"]; c["holm_lot"] = bool(hl[v]) and x["primary"]["mean"] > 0
        c["CASTIGATOR"] = all(c[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos"))
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and x["primary"]["mean"] > 0 and x["primary"]["p"] >= 0.05
    json.dump(out, open(f"results_lotAE_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
