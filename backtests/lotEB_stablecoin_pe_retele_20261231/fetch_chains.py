"""Stablecoin pe retea (DeFiLlama stablecoincharts/<retea>, peggedUSD circulant, zilnic), pentru retelele al caror token
(v2/chains tokenSymbol) e perpetua in cache-ul CS. Iesire: .cache/lotEB/map.json si sc_<retea>.json = [[ms, usd], ...]."""
import json, os, time, urllib.parse, urllib.request
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ", ".cache"); O = os.path.join(C, "lotEB")
st = json.load(open(os.path.join(O, "chains.json"))); v2 = {c["name"]: c for c in json.load(open(os.path.join(O, "v2chains.json")))}
cs = set(json.load(open(os.path.join(C, "lotCS", "jobs.json")))); mp = {}
for c in st:
    t = ((v2.get(c["name"]) or {}).get("tokenSymbol") or "").upper()
    for sym in (t + "USDT", "1000" + t + "USDT"):
        if t and sym in cs: mp[c["name"]] = sym
json.dump(mp, open(os.path.join(O, "map.json"), "w"), indent=0)
for name in mp:
    f = os.path.join(O, "sc_" + name.replace(" ", "_") + ".json")
    if os.path.exists(f): continue
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request("https://stablecoins.llama.fi/stablecoincharts/" + urllib.parse.quote(name), headers={"User-Agent": "research-client"}), timeout=90))
        json.dump([[int(x["date"]) * 1000, (x.get("totalCirculatingUSD") or {}).get("peggedUSD")] for x in d], open(f, "w"))
    except Exception as e:
        print("eroare", name, type(e).__name__)
    time.sleep(1)
print("gata", len(mp))
