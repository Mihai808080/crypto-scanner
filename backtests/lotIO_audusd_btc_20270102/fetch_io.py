"""Descarca inchiderile zilnice Yahoo 2017-2026 pentru AUDUSD=X (lot IO), UNG (lot IP), KRE si SPY (lot IQ),
in cache-ul Yahoo comun al loturilor II-IK (perp_univ/.cache/lotII, neversionat). User-Agent generic."""
import os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
CD = os.path.join(HERE, "..", "perp_univ", ".cache", "lotII")
for tk, fn in (("AUDUSD=X", "audusd"), ("UNG", "ung"), ("KRE", "kre"), ("SPY", "spy")):
    p = os.path.join(CD, fn + ".json")
    if os.path.exists(p): continue
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{tk}?period1=1483228800&period2=1798761600&interval=1d"
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
        b = r.read()
    open(p, "wb").write(b); print(tk, len(b), flush=True); time.sleep(1)
