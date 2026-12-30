"""Lot CO: descarca bookDepth Binance USDT-M (data.binance.vision, public) pentru BTCUSDT/ETHUSDT, 2023-01-01..2026-11-30,
si pastreaza doar agregatul zilnic: media pe zi a dezechilibrului (bid - ask) / (bid + ask) pe notional la +-1% si +-5%,
plus numarul de instantanee. Arhivele se sterg dupa procesare. Reluabil (sare peste zilele deja in JSON)."""
import csv, io, json, os, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
URL = "https://data.binance.vision/data/futures/um/daily/bookDepth/{s}/{s}-bookDepth-{d}.zip"


def one(sym, d):
    for k in range(4):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(URL.format(s=sym, d=d), headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404: return d, None
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    else:
        return d, "err"
    z = zipfile.ZipFile(io.BytesIO(raw)); f = z.open(z.namelist()[0])
    snaps = {}
    for r in csv.reader(io.TextIOWrapper(f, "utf-8")):
        if not r or r[0] == "timestamp": continue
        pc = float(r[1])
        if pc == int(pc): snaps.setdefault(r[0], {})[int(pc)] = float(r[3])  # doar nivelurile intregi (+-1..5%)
    i1, i5 = [], []
    for s in snaps.values():
        if all(k in s for k in (-1, 1, -5, 5)):
            b1, a1, b5, a5 = s[-1], s[1], s[-5], s[5]
            if b1 + a1 > 0: i1.append((b1 - a1) / (b1 + a1))
            if b5 + a5 > 0: i5.append((b5 - a5) / (b5 + a5))
    if not i1: return d, None
    return d, [sum(i1) / len(i1), sum(i5) / len(i5), len(i1)]


for sym in ("BTCUSDT", "ETHUSDT"):
    p = os.path.join(OUT, f"{sym}.json")
    have = json.load(open(p)) if os.path.exists(p) else {}
    days = [str(date(2023, 1, 1) + timedelta(i)) for i in range((date(2026, 11, 30) - date(2023, 1, 1)).days + 1)]
    todo = [d for d in days if d not in have]
    done = 0
    with ThreadPoolExecutor(8) as ex:
        for d, v in ex.map(lambda d: one(sym, d), todo):
            done += 1
            if isinstance(v, list): have[d] = v
            if done % 50 == 0:
                json.dump(have, open(p, "w")); print(sym, done, "/", len(todo), "ok", len(have), flush=True)
    json.dump(have, open(p, "w")); print(sym, "GATA", len(have), flush=True)
