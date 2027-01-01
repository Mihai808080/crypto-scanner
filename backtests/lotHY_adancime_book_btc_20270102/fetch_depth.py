"""Lot HY: descarca bookDepth Binance USDT-M BTCUSDT (data.binance.vision, public), 2023-01-01..2026-11-30, si pastreaza
doar agregatul zilnic: media pe zi a notionalului bid+ask la +-1% si +-5%, plus numarul de instantanee. Arhivele nu se
scriu pe disc. Reluabil."""
import csv, io, json, os, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
OUT = sys.argv[1]; SYM = "BTCUSDT"
URL = "https://data.binance.vision/data/futures/um/daily/bookDepth/{s}/{s}-bookDepth-{d}.zip"


def one(d):
    for k in range(4):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(URL.format(s=SYM, d=d), headers={"User-Agent": "research-client/1.0"}), timeout=60).read(); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return d, None
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    else: return d, "err"
    z = zipfile.ZipFile(io.BytesIO(raw)); f = z.open(z.namelist()[0]); snaps = {}
    for r in csv.reader(io.TextIOWrapper(f, "utf-8")):
        if not r or r[0] == "timestamp": continue
        pc = float(r[1])
        if pc == int(pc): snaps.setdefault(r[0], {})[int(pc)] = float(r[3])
    t1, t5 = [], []
    for s in snaps.values():
        if all(k in s for k in (-1, 1, -5, 5)): t1.append(s[-1] + s[1]); t5.append(s[-5] + s[5])
    if not t1: return d, None
    return d, [sum(t1) / len(t1), sum(t5) / len(t5), len(t1)]


have = json.load(open(OUT)) if os.path.exists(OUT) else {}
days = [str(date(2023, 1, 1) + timedelta(i)) for i in range((date(2026, 11, 30) - date(2023, 1, 1)).days + 1)]
todo = [d for d in days if d not in have]; done = 0
with ThreadPoolExecutor(6) as ex:
    for d, v in ex.map(one, todo):
        done += 1
        if isinstance(v, list): have[d] = v
        if done % 100 == 0: json.dump(have, open(OUT, "w")); print(done, "/", len(todo), "ok", len(have), flush=True)
json.dump(have, open(OUT, "w")); print("GATA", len(have), flush=True)
