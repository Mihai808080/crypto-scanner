"""Descarca funding-ul orar al perpetuelor Deribit (BTC-PERPETUAL, ETH-PERPETUAL) din API-ul public get_funding_rate_history,
pe bucati de 30 de zile, ian. 2020 - nov. 2026. Iesire: .cache/lotEO/<COIN>.json = [[timestamp_ms, interest_8h], ...]."""
import json, os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotEO")
T0, T1, STEP = 1577836800000, 1796083200000, 30 * 86400000
for cur in ("BTC", "ETH"):
    rows = {}; s = T0
    while s < T1:
        e = min(s + STEP, T1)
        u = f"https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name={cur}-PERPETUAL&start_timestamp={s}&end_timestamp={e}"
        for k in range(5):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=60))["result"]; break
            except Exception: time.sleep(5 * (k + 1)); d = []
        for r in d: rows[r["timestamp"]] = r["interest_8h"]
        s = e; time.sleep(0.5)
    json.dump(sorted(rows.items()), open(os.path.join(OUT, cur + ".json"), "w")); print(cur, len(rows), flush=True)
