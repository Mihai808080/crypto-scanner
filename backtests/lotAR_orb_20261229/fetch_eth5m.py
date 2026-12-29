"""Klines 5m ETHUSDT perpetual (date publice data.binance.vision), 2021-12 -> 2026-11, toate zilele, in acelasi
format ca fetch5m (k5_<SYM>.json.gz = [ts,o,h,l,c,quote_vol,taker_buy_quote]). Fara OI."""
import csv, io, os, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "perp_univ"))
import data, metrics, fetch5m

sym = "ETHUSDT"; p = os.path.join(data.CACHE, f"k5_{sym}.json.gz")
_, kk = data._list(f"data/futures/um/monthly/klines/{sym}/5m/", delimiter=False)
kk = [k for k in kk if k.endswith(".zip") and "2021-12" <= k[-11:-4] <= "2026-11"]
with ThreadPoolExecutor(16) as ex: kb = list(ex.map(lambda k: metrics._get(data.DL + data.Q(k)), kk))
rows = []
for b in kb:
    if b is None: continue
    for r in csv.reader(io.StringIO(data._read_zip(b))):
        if r and r[0].isdigit(): rows.append([int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]), float(r[10])])
print(len(kk), "luni", len(fetch5m._save(p, rows)), "bare")
