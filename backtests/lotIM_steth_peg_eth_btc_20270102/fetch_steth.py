"""Descarca de la DefiLlama (coins.llama.fi/batchHistorical, gratuit) pretul stETH si ETH la 00:00 UTC, zilnic 2021-2026,
fereastra de cautare 600 s. Pastreaza doar zilele in care ambele preturi sunt la <= 600 s unul de altul. Cache lotIM/steth_eth.json."""
import json, os, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "..", "perp_univ", ".cache", "lotIM", "steth_eth.json")
ST, EN = 1609459200, 1796083200  # 2021-01-01 .. 2026-12-01
STE, ETH = "ethereum:0xae7ab96520de3a18e5e111b5eaab095312d7fe84", "coingecko:ethereum"
out = {}
for s in range(ST, EN, 150 * 86400):
    ts = [t for t in range(s, min(s + 150 * 86400, EN), 86400)]
    u = "https://coins.llama.fi/batchHistorical?coins=" + urllib.parse.quote(json.dumps({STE: ts, ETH: ts})) + "&searchWidth=600"
    j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=120).read())
    a = {round(x["timestamp"] / 86400): x for x in j["coins"].get(STE, {}).get("prices", [])}
    b = {round(x["timestamp"] / 86400): x for x in j["coins"].get(ETH, {}).get("prices", [])}
    for k in a:
        if k in b and abs(a[k]["timestamp"] - b[k]["timestamp"]) <= 600:
            out[str(k * 86400)] = [a[k]["price"] / b[k]["price"], max(a[k]["timestamp"], b[k]["timestamp"])]
    print(time.strftime("%Y-%m-%d", time.gmtime(s)), len(out), flush=True); time.sleep(1)
json.dump(out, open(P, "w"))
