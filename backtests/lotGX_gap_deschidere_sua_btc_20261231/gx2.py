"""Lot GX2: confirmarea semnului opus din GX pe 2015-2019 (BTC/USD spot Bitstamp 5m). Reguli: preinregistrare-confirmare-GX2.md.
FADE: gap SPY > 0 -> SHORT BTC, < 0 -> LONG; intrare 9:35 NY, iesire 13:35 NY. Cost presupus 0,14%, fara funding.
Confirmare = brut > 0 cu p < 0,05 SI net > 0. Poarta: MDE deff3 (m=1) <= 0,40%."""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone, date
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotgx as G  # noqa
K = G.K; NY = G.NY; H = K.H
COST = 0.0014; GATE = 0.0040; START = date(2015, 1, 2); END = date(2019, 12, 31)
P_BS = os.path.join(G.CD, "bitstamp5m_2015_2019.json"); P_SPY = os.path.join(G.CD, "SPY_2014.json")
HZ = {"4": 4 * H, "1": 1 * H, "24": 24 * H}


def fetch():
    if not os.path.exists(P_SPY):
        b = G._get("https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1=1388534400&period2=1580515200&interval=1d&events=div")
        open(P_SPY, "wb").write(b); print("SPY", len(b), flush=True)
    if not os.path.exists(P_BS):
        rows = {}; start = int(datetime(2014, 12, 31, tzinfo=timezone.utc).timestamp()); stop = int(datetime(2020, 1, 2, tzinfo=timezone.utc).timestamp())
        while start < stop:
            u = f"https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=300&limit=1000&start={start}"
            d = json.loads(G._get(u))["data"]["ohlc"]
            if not d: start += 1000 * 300; continue
            for r in d: rows[int(r["timestamp"]) * 1000] = float(r["open"])
            start = max(int(r["timestamp"]) for r in d) + 300; time.sleep(0.4)
        json.dump(rows, open(P_BS, "w")); print("bitstamp 5m", len(rows), flush=True)


def build():
    j = json.load(open(P_SPY, encoding="utf-8"))["chart"]["result"][0]
    q = j["indicators"]["quote"][0]; adj = j["indicators"]["adjclose"][0]["adjclose"]; eq = []
    for t, o, c, a in zip(j["timestamp"], q["open"], q["close"], adj):
        if None in (o, c, a) or o <= 0 or c <= 0: continue
        eq.append((datetime.fromtimestamp(t, NY).date(), o, c, a / c))
    px = {int(k): v for k, v in json.load(open(P_BS)).items()}; ev = []
    for i in range(1, len(eq)):
        d, o, _, f = eq[i]; dp, _, cp, fp = eq[i - 1]; g = o * f / (cp * fp) - 1
        if not (START <= d <= END) or g == 0: continue
        t0 = G.ny_ms(d, 9, 30); e0 = t0 + 5 * 60000; o0 = px.get(e0)
        if o0 is None: continue
        dr = -1 if g > 0 else 1; e = {"t": t0, "d": str(d), "gap": g, "dir": dr, "cost": COST}; ok = True
        for nm, hz in HZ.items():
            x = px.get(e0 + hz)
            if x is None: ok = False; break
            e["u" + nm] = x / o0 - 1; e["f" + nm] = 0.0; e["r" + nm] = dr * e["u" + nm]
        if ok: ev.append(e)
    return ev


def main():
    ev = build(); m = K.mde(ev, ["4"], ckey=K.day_key, m_lot=1, m_cum=G.M_CUM); out = {"mde": m, "passes_gate": m["mde_4_deff3_lot"] <= GATE}
    print("GX2 zile", len(ev), "sigma 4h %.4f" % m["sigma_4"], "MDE deff3 %.4f" % m["mde_4_deff3_lot"], "TRECE" if out["passes_gate"] else "SARIT", flush=True)
    if not out["passes_gate"]:
        json.dump(out, open(os.path.join(HERE, "results_GX2.json"), "w"), indent=1); return
    for nm in HZ:
        keys = [K.day_key(e) for e in ev]; gross = K.cl([e["r" + nm] for e in ev], keys); net = K.cl([e["r" + nm] - COST for e in ev], keys)
        yrs = {}
        for e in ev: yrs.setdefault(K.year_key(e), []).append(e["r" + nm])
        out[nm] = {"gross": gross, "net": net, "years_gross": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())}}
        print(nm + "h", "brut %.4f [%.4f;%.4f] p=%.3g" % (gross["mean"], *gross["ci"], gross["p"]), "| net %.4f p=%.3g" % (net["mean"], net["p"]))
        print("    ani brut", {y: (v[0], round(v[1], 4)) for y, v in out[nm]["years_gross"].items()})
    s = sorted(ev, key=lambda e: e["gap"]); qn = len(s) // 5
    out["quintile_btc4h"] = [[s[i * qn]["gap"], s[(i + 1) * qn - 1]["gap"], K.mean([e["u4"] for e in s[i * qn:(i + 1) * qn]])] for i in range(5)]
    print("chintile (gap min, max, BTC 4h brut fara semn)", [[round(100 * a, 2), round(100 * b, 2), round(100 * c, 3)] for a, b, c in out["quintile_btc4h"]])
    g4, n4 = out["4"]["gross"], out["4"]["net"]
    out["CONFIRMAT"] = bool(g4["mean"] > 0 and g4["p"] < 0.05 and n4["mean"] > 0); print("CONFIRMAT", out["CONFIRMAT"])
    json.dump(out, open(os.path.join(HERE, "results_GX2.json"), "w"), indent=1)


if __name__ == "__main__":
    {"fetch": fetch, "run": main}[sys.argv[1]]()
