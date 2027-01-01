"""Descarca inchiderile zilnice Yahoo pentru Hang Seng (^HSI) si CSI 300 (000300.SS), 2019-2026, in cache. User-Agent generic."""
import os, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
CD = os.path.join(HERE, "..", "perp_univ", ".cache", "lotID")
for tk in ("^HSI", "000300.SS"):
    p = os.path.join(CD, tk.replace("^", "") + ".json")
    if os.path.exists(p): continue
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(tk)}?period1=1546300800&period2=1798761600&interval=1d"
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
        b = r.read()
    open(p, "wb").write(b); print(tk, len(b), flush=True); time.sleep(1)
