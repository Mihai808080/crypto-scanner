"""Descarca inchiderile zilnice Yahoo (ajustate la split) pentru MARA, RIOT, CLSK, 2020-2026, in cache. User-Agent generic."""
import os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
CD = os.path.join(HERE, "..", "perp_univ", ".cache", "lotIB")
for tk in ("MARA", "RIOT", "CLSK"):
    p = os.path.join(CD, tk + ".json")
    if os.path.exists(p): continue
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{tk}?period1=1577836800&period2=1798761600&interval=1d"
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
        b = r.read()
    open(p, "wb").write(b); print(tk, len(b), flush=True); time.sleep(1)
