"""Descarca pozitiile pe marja Bitfinex BTC (stats1 pos.size:1m, API public, fara cheie) in bucati de 5000 de minute,
cu o cerere la 5 s si 90 s pauza la 429. Pastreaza prima valoare din fiecare zi in fereastra 00:00-00:10 UTC.
Iesire: perp_univ/.cache/lotDR/bfx_<PAIR>_<side>.json = {zi_ms: valoare}; progres salvat periodic (reluabil)."""
import json, os, time, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "perp_univ", ".cache", "lotDR")
DAY = 86400000; START = 1546300800000; END = 1796083200000  # 2019-01-01 .. 2026-12-01
for pair, side in (("tBTCUSD", "long"), ("tBTCUSD", "short")):
    p = os.path.join(OUT, f"bfx_{pair}_{side}.json")
    st = json.load(open(p)) if os.path.exists(p) else {"_next": START}
    if st.get("_done"): continue
    s = st["_next"]; n = 0
    while s < END:
        url = f"https://api-pub.bitfinex.com/v2/stats1/pos.size:1m:{pair}:{side}/hist?limit=5000&sort=1&start={s}&end={END}"
        try:
            rows = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60))
        except urllib.error.HTTPError as e:
            print("http", e.code, flush=True); time.sleep(90 if e.code == 429 else 15); continue
        except Exception as e:
            print("err", e, flush=True); time.sleep(15); continue
        if not rows: break
        for t, v in rows:
            d = t - t % DAY
            if t - d <= 600000 and str(d) not in st: st[str(d)] = v
        s = rows[-1][0] + 60000; st["_next"] = s; n += 1
        if n % 20 == 0:
            json.dump(st, open(p, "w")); print(pair, side, time.strftime("%Y-%m-%d", time.gmtime(s / 1000)), flush=True)
        time.sleep(5)
    st["_done"] = True; json.dump(st, open(p, "w")); print("gata", pair, side, len(st), flush=True)
print("TOT GATA", flush=True)
