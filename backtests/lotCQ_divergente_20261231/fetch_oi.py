"""Lot CQ: open interest Binance USDT-M din arhiva publica metrics (5 min, data.binance.vision), 2021-12-01..2026-11-30,
pentru 12 monede mari fixate dinainte. Pastreaza ultima valoare din fiecare ora: {ts_ora_inceput: sum_open_interest_value}.
Reluabil (zilele deja descarcate sunt sarite)."""
import csv, io, json, os, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
SYMS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT", "ADAUSDT", "AVAXUSDT", "LINKUSDT", "LTCUSDT", "DOTUSDT", "BCHUSDT"]
URL = "https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip"
H = 3600000


def one(sym, d):
    for k in range(4):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(URL.format(s=sym, d=d), headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read(); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return d, {}
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    else:
        return d, None
    z = zipfile.ZipFile(io.BytesIO(raw)); out = {}
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
        try:
            t = int(datetime.strptime(r["create_time"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp() * 1000)
            v = float(r["sum_open_interest_value"])
        except Exception:
            continue
        out[str(t // H * H)] = v  # ultima valoare din ora (fisierul e ordonat)
    return d, out


days = [str(date(2021, 12, 1) + timedelta(i)) for i in range((date(2026, 11, 30) - date(2021, 12, 1)).days + 1)]
for sym in SYMS:
    p = os.path.join(OUT, sym + ".json")
    have = json.load(open(p)) if os.path.exists(p) else {"days": [], "oi": {}}
    todo = [d for d in days if d not in set(have["days"])]
    with ThreadPoolExecutor(12) as ex:
        for d, v in ex.map(lambda d: one(sym, d), todo):
            if v is None: continue
            have["days"].append(d); have["oi"].update(v)
    json.dump(have, open(p, "w")); print(sym, "GATA", len(have["days"]), len(have["oi"]), flush=True)
