"""Lot CP: lumanari spot Binance 4h (data.binance.vision, public), lunare, 2020-01..2026-11, pentru perechile spot cu acelasi
nume ca perpetuele din cache (fara prefixe 1000/1M). Pastreaza [ts, o, h, l, c, quote_vol, taker_buy_quote]. Reluabil."""
import csv, gzip, io, json, os, re, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor

CACHE, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/spot/monthly/klines/{s}/4h/"
DL = "https://data.binance.vision/"


def get(url, tries=5):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    return None


def one(sym):
    p = os.path.join(OUT, sym + ".json.gz")
    if os.path.exists(p): return sym, "have"
    x = get(S3.format(s=sym))
    if x is None: return sym, "nolist"
    keys = [k for k in re.findall(r"<Key>([^<]+\.zip)</Key>", x.decode()) if "2020-01" <= k[-11:-4] <= "2026-11"]
    rows = []
    for k in keys:
        b = get(DL + k)
        if b is None: continue
        z = zipfile.ZipFile(io.BytesIO(b))
        for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
            if not r or not r[0].isdigit(): continue
            t = int(r[0]); t = t // 1000 if t > 10 ** 14 else t  # din 2025 spot-ul are microsecunde
            rows.append([t, float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]), float(r[10])])
    rows.sort()
    with gzip.open(p, "wt") as f: json.dump(rows, f)
    return sym, len(rows)


syms = sorted({f[2:-8] for f in os.listdir(CACHE) if f.startswith("k_") and f.endswith(".json.gz")})
syms = [s for s in syms if s.endswith("USDT") and not re.match(r"^(1000000|10000|1000|1M)", s)]
print("simboluri", len(syms), flush=True)
n = 0
with ThreadPoolExecutor(24) as ex:
    for s, v in ex.map(one, syms):
        n += 1
        if n % 25 == 0: print(n, s, v, flush=True)
print("GATA", n, flush=True)
