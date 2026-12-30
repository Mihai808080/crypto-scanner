"""Descarca indicele DVOL Deribit (BTC, ETH), lumanari zilnice, din API-ul public get_volatility_index_data (resolution 1D).
Lumanarea are eticheta D 00:00 UTC; inchiderea = valoarea la D+1 00:00. Iesire: .cache/lotEN/<COIN>.json = {"YYYY-MM-DD": [inchidere]}."""
import json, os, time, urllib.request
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotEN")
T0, T1 = 1614556800000, 1796083200000  # 1 mar 2021 .. 1 dec 2026
for cur in ("BTC", "ETH"):
    rows = {}; s = T0
    while s < T1:
        e = min(s + 900 * 86400000, T1)
        u = f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={cur}&start_timestamp={s}&end_timestamp={e}&resolution=1D"
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=60))["result"]["data"]
        for t, o, h, l, c in d: rows[datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y-%m-%d")] = [c]
        s = e; time.sleep(1)
    json.dump(dict(sorted(rows.items())), open(os.path.join(OUT, cur + ".json"), "w"))
    print(cur, len(rows), min(rows), max(rows), flush=True)
