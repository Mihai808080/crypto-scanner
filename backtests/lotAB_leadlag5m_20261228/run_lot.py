"""Lot AB: rulare. Reguli: preinregistrare-lotAB.md (publicata inainte de rulare). Argument: A sau B (seiful)."""
import json, os, sys
from lotab import *  # noqa

M_CUM = int(sys.argv[2]) if len(sys.argv) > 2 else 0

if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    ev = collect(events, half)
    out = analyze(ev, "15,60".split(","), day_key, f"lotAB-null-{half}", M_CUM)
    out["half"] = half
    # fara vot: altcoin-uri ramase in urma in bara BTC (miscare proprie in directia BTC < miscarea BTC) vs restul
    lag = lambda e: e["alt_same"] is not None and e["dir"] * e["alt_same"] < abs(e["btc"])
    out["descriptiv_ramase_in_urma"] = {g: {nm: {"n": len(x), "net": mean([e["r" + nm] - e["cost"] for e in x]) if x else None,
                                              "brut": mean([e["r" + nm] for e in x]) if x else None} for nm in ("15", "60")}
                                        for g, x in (("ramase", [e for e in ev if lag(e)]), ("restul", [e for e in ev if not lag(e)]))}
    json.dump(out, open(f"results_lotAB_{half}" + ("_delay" + os.environ["AB_DELAY"] if os.environ.get("AB_DELAY", "0") != "0" else "") + ".json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
