"""Descarca preturile de decontare ale futures VIX (CBOE, gratuit): arhiva 2004-2013 (CFE_<cod luna><aa>_VX.csv) si
fisierele noi (VX_<data expirarii>.csv). Data expirarii: miercurea cu 30 de zile inainte de a treia vineri a lunii urmatoare
(daca e sarbatoare, se incearca ziua anterioara). ~1 cerere pe secunda."""
import os, sys, time, urllib.request
from datetime import date, timedelta
OUT = sys.argv[1]; CODES = "FGHJKMNQUVXZ"
H = {"User-Agent": "research-client/1.0"}


def get(u):
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30).read()
        return b if b and b[:10].startswith(b"Trade Date") else None
    except Exception:
        return None


def third_friday(y, m):
    d = date(y, m, 1); d += timedelta(days=(4 - d.weekday()) % 7); return d + timedelta(weeks=2)


for y in range(2004, 2028):
    for m in range(1, 13):
        if (y, m) > (2027, 3): break
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        exp = third_friday(ny, nm) - timedelta(days=30)
        p = os.path.join(OUT, f"{y}-{m:02d}.csv")
        if os.path.exists(p): continue
        b = None
        if y <= 2013:
            b = get(f"https://cdn.cboe.com/resources/futures/archive/volume-and-price/CFE_{CODES[m-1]}{y % 100:02d}_VX.csv"); time.sleep(1)
        if b is None:
            for k in (0, 1, 2):
                b = get(f"https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{(exp - timedelta(days=k)).isoformat()}.csv"); time.sleep(1)
                if b: break
        if b:
            open(p, "wb").write(b)
        else:
            print("lipsa", y, m, exp, flush=True)
print("gata")
