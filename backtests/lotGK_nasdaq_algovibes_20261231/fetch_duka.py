"""Descarca lumanari de 1 minut (BID) pentru indicele Nasdaq 100 (CFD Dukascopy USATECHIDXUSD), datafeed public, fara cont.
Pastreaza doar 13:00-21:30 UTC (acopera sesiunea US 09:30-16:00 ET cu si fara DST). Ritm: ~1 cerere pe secunda; reluabil."""
import os, sys, time, lzma, struct, json, gzip, urllib.request
from datetime import date, timedelta
OUT = sys.argv[1]; d = date(2012, 1, 1); END = date(2026, 12, 1)
while d < END:
    if d.weekday() < 5:
        p = os.path.join(OUT, d.isoformat() + ".json.gz")
        if not os.path.exists(p):
            u = f"https://datafeed.dukascopy.com/datafeed/USATECHIDXUSD/{d.year}/{d.month-1:02d}/{d.day:02d}/BID_candles_min_1.bi5"
            rows = None
            for k in range(4):
                try:
                    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=30).read()
                    rows = []
                    if b:
                        r = lzma.decompress(b)
                        for i in range(len(r) // 24):
                            t, o, c, l, h, v = struct.unpack(">5if", r[i * 24:i * 24 + 24])
                            if 46800 <= t < 77400: rows.append([t, o / 1000, h / 1000, l / 1000, c / 1000, round(v, 5)])
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 404: rows = []; break
                    time.sleep(5 * (k + 1))
                except Exception:
                    time.sleep(5 * (k + 1))
            if rows is not None:
                with gzip.open(p, "wt") as f: json.dump(rows, f)
            time.sleep(0.9)
    d += timedelta(days=1)
print("gata")
