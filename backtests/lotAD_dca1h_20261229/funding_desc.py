"""Lot AD, DESCRIPTIV (fara vot, fara contor; definit inainte de a fi calculat): funding-ul ca filtru pe DW3.
Cerinta lui Mihai era "doar descriptiv pe jurnal forward"; jurnalul forward e blocat (cheia lui Mihai nu se atinge),
asa ca aici se foloseste DOAR substitutul: tranzactiile DW3 din backtest (A si B). Ultima rata de funding decontata
inainte de semnal (sig_ts), inmultita cu directia: x = dir * rata. Grupe fixe:
  "contra"   x < 0             (tranzactia incaseaza funding: e impotriva partii aglomerate)
  "normal"   0 <= x <= 0,01%   (pana la rata de baza Binance pe 8h)
  "aglomerat" x > 0,01%        (tranzactia e de partea care plateste peste baza)
R net ca in lot (r1 - cost), CI grupat pe zi."""
import os, sys, json, pickle, bisect
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotad  # noqa
from lotad import cl, day_key, data  # noqa

if __name__ == "__main__":
    out = {}
    for half in "AB":
        tr = pickle.load(open(os.path.join(HERE, f"_trades_DW3_{half}.pkl"), "rb"))
        fcache = {}
        g = {"contra": [], "normal": [], "aglomerat": []}
        for x in tr:
            s = x["symbol"]
            if s not in fcache:
                f = data.funding(s); fcache[s] = ([a for a, _ in f], [b for _, b in f])
            ts, rs = fcache[s]; j = bisect.bisect_left(ts, x["sig_ts"]) - 1
            if j < 0: continue
            v = x["dir"] * rs[j]
            k = "contra" if v < 0 else ("normal" if v <= 0.0001 else "aglomerat")
            g[k].append(x)
        out[half] = {k: cl([x["r1"] - x["cost"] for x in v], [day_key(x) for x in v]) | {"share": len(v) / len(tr)} for k, v in g.items() if len(v) > 30}
        print(half, json.dumps(out[half]), flush=True)
    json.dump(out, open(os.path.join(HERE, "funding_desc_DW3.json"), "w"), indent=1)
