"""Descarca fisierele zilnice FINRA Reg SHO (CNMS) si pastreaza doar actiunile legate de crypto. Incet: ~1 cerere/secunda."""
import os, sys, time, urllib.request, urllib.error
from datetime import date, timedelta
OUT = sys.argv[1]; SYMS = {"COIN", "MSTR", "MARA", "RIOT", "IBIT", "HUT", "CLSK", "BITF", "HIVE", "CIFR", "WULF", "GBTC"}
done = set()
if os.path.exists(OUT):
    for ln in open(OUT): done.add(ln.split("|")[0])
d = date(2019, 12, 2); end = date(2026, 11, 30); n = 0
with open(OUT, "a") as f:
    while d <= end:
        s = d.strftime("%Y%m%d")
        if d.weekday() < 5 and s not in done:
            u = f"https://cdn.finra.org/equity/regsho/daily/CNMSshvol{s}.txt"
            for k in range(3):
                try:
                    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
                        for ln in r.read().decode("utf-8", "replace").splitlines():
                            p = ln.split("|")
                            if len(p) >= 5 and p[1] in SYMS: f.write(ln + "\n")
                    f.flush(); n += 1; break
                except urllib.error.HTTPError as e:
                    if e.code in (403, 404): break
                    time.sleep(10)
                except Exception:
                    time.sleep(10)
            time.sleep(0.8)
        d += timedelta(days=1)
print("GATA", n)
