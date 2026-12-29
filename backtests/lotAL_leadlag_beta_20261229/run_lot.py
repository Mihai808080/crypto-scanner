"""Lot AL: rulare. Reguli: preinregistrare-lotAL.md. Argumente: A/B, contor cumulat."""
import json, sys
from lotal import *  # noqa
M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0
VARS = (("AL1_ramase_1h", "1"), ("AL2_ramase_4h", "4"))
if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    ev = collect(events, half); lag = [e for e in ev if e["grp"] == "LAG"]; ctl = [e for e in ev if e["grp"] == "CTRL"]
    out = {"half": half, "n_lag": len(lag), "n_ctrl": len(ctl)}
    for v, h in VARS:
        out[v] = analyze(lag, [h], day_key, f"lotAL-null-{v}-{half}", M_CUM)[h]; out[v]["n_events"] = len(lag)
        # descriptiv (fara vot): control, diferenta bruta, fractia recuperata, lichide
        dkey = {}
        for e in lag: dkey.setdefault(day_key(e), [[], []])[0].append(e["u" + h] * e["dir"])
        for e in ctl: dkey.setdefault(day_key(e), [[], []])[1].append(e["u" + h] * e["dir"])
        diffs = [sum(a) / len(a) - sum(b) / len(b) for a, b in dkey.values() if a and b]
        out[v]["descriptiv"] = {
            "control_net": cl([e["r" + h] - e["cost"] for e in ctl], [day_key(e) for e in ctl]),
            "control_brut": cl([e["u" + h] * e["dir"] for e in ctl], [day_key(e) for e in ctl]),
            "ramase_brut": cl([e["u" + h] * e["dir"] for e in lag], [day_key(e) for e in lag]),
            "diferenta_brut_pe_zi(ramase-control)": cl(diffs, list(range(len(diffs)))),
            "fractie_recuperata_medie": (sum(e["u" + h] * e["dir"] for e in lag) / sum(e["gap"] for e in lag)) if lag else None,
            "ramase_liquid_50M_net": cl([e["r" + h] - e["cost"] for e in lag if e["liq"] >= 50e6], [day_key(e) for e in lag if e["liq"] >= 50e6]),
            "ramase_BTC_sus_net": cl([e["r" + h] - e["cost"] for e in lag if e["dir"] == 1], [day_key(e) for e in lag if e["dir"] == 1]),
            "ramase_BTC_jos_net": cl([e["r" + h] - e["cost"] for e in lag if e["dir"] == -1], [day_key(e) for e in lag if e["dir"] == -1])}
    ps = {v: out[v]["primary"]["p"] for v, _ in VARS}
    hl = stats2.holm(ps, 0.05, 2); hc = stats2.holm(ps, 0.05, M_CUM)
    for v in ps:
        x = out[v]; x["holm_lot"] = bool(hl[v]); x["holm_cum"] = bool(hc[v]); c = x["verdict"]
        c["holm_lot"] = bool(hl[v]) and x["primary"]["mean"] > 0
        c["CASTIGATOR"] = all(c[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos"))
        c["NECONCLUDENT"] = (not c["CASTIGATOR"]) and x["primary"]["mean"] > 0 and x["primary"]["p"] >= 0.05
    json.dump(out, open(f"results_lotAL_{half}.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
