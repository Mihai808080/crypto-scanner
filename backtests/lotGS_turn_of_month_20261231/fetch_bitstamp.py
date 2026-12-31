"""Descarca lumanari zilnice BTC/USD de la Bitstamp (API public, fara cheie), aug. 2011 - azi, 1000 de zile pe cerere."""
import json, sys, time, urllib.request
OUT = sys.argv[1]; PAIR = sys.argv[2]; H = {"User-Agent": "research-client/1.0"}; rows = {}; start = int(sys.argv[3])
while True:
    u = f"https://www.bitstamp.net/api/v2/ohlc/{PAIR}/?step=86400&limit=1000&start={start}"
    d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30).read())["data"]["ohlc"]
    new = [r for r in d if int(r["timestamp"]) not in rows]
    for r in d: rows[int(r["timestamp"])] = [float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]), float(r["volume"])]
    if not new: break
    start = max(int(r["timestamp"]) for r in d) + 86400; time.sleep(1.5)
json.dump(sorted([[t] + v for t, v in rows.items()]), open(OUT, "w")); print(len(rows))
