"""Randamentul real 10 ani (aceeasi serie ca FRED DFII10: curba real yield a Trezoreriei SUA), CSV anual
de pe home.treasury.gov, 2017-2026. FRED nu a raspuns (timeout). User-Agent generic, fara cheie."""
import os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
CD = os.path.join(HERE, "..", "perp_univ", ".cache", "lotHZ")
for y in range(2017, 2027):
    p = os.path.join(CD, f"real_{y}.csv")
    if os.path.exists(p): continue
    u = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
         f"{y}/all?type=daily_treasury_real_yield_curve&field_tdr_date_value={y}&page&_format=csv")
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
        b = r.read()
    open(p, "wb").write(b); print(y, len(b), flush=True); time.sleep(1)
