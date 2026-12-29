"""Date publice Binance USDT-M (data.binance.vision): klines 1h lunare + funding lunar, inclusiv monede delistate
(fara survivorship). Cache local in .cache/ (gitignored). Nimic secret, doar date publice."""
import csv, gzip, hashlib, io, json, os, re, time, zipfile
import urllib.request, urllib.parse
Q = lambda x: urllib.parse.quote(x, safe='/')
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache")
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
DL = "https://data.binance.vision/"


def _get(url, tries=6):
    for a in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 * (a + 1))
        except Exception:
            time.sleep(2 * (a + 1))
    raise RuntimeError("download esuat: " + url)


def _list(prefix, delimiter=True):
    """Listare S3 paginata: (subfoldere, chei)."""
    pre, keys, marker = [], [], ""
    while True:
        url = f"{S3}?prefix={Q(prefix)}" + ("&delimiter=/" if delimiter else "") + (f"&marker={Q(marker)}" if marker else "")
        x = _get(url).decode()
        pre += re.findall(r"<Prefix>([^<]+/)</Prefix>", x)[1:] if delimiter else []
        keys += re.findall(r"<Key>([^<]+)</Key>", x)
        if "<IsTruncated>true</IsTruncated>" not in x: break
        m = re.search(r"<NextMarker>([^<]+)</NextMarker>", x)
        marker = m.group(1) if m else (keys[-1] if keys else pre[-1])
    return pre, keys


def all_symbols():
    os.makedirs(CACHE, exist_ok=True); p = os.path.join(CACHE, "symbols.json")
    if os.path.exists(p): return json.load(open(p))
    pre, _ = _list("data/futures/um/monthly/klines/")
    syms = sorted({x.rstrip("/").split("/")[-1] for x in pre})
    json.dump(syms, open(p, "w")); return syms


def _monthly(sym, kind):
    sub = f"data/futures/um/monthly/klines/{sym}/1h/" if kind == "k" else f"data/futures/um/monthly/fundingRate/{sym}/"
    _, keys = _list(sub, delimiter=False)
    return sorted(k for k in keys if k.endswith(".zip"))


def _read_zip(blob):
    z = zipfile.ZipFile(io.BytesIO(blob)); return z.read(z.namelist()[0]).decode()


def klines(sym, end_month="2026-11"):
    """[ts, o, h, l, c, quote_vol, taker_buy_quote] pe 1h, luni complete pana la end_month inclusiv."""
    p = os.path.join(CACHE, f"k_{sym}.json.gz")
    if os.path.exists(p):
        with gzip.open(p, "rt") as f: return json.load(f)
    rows = []
    keys = [k for k in _monthly(sym, "k") if k[-11:-4] <= end_month]
    with ThreadPoolExecutor(6) as ex:
        blobs = list(ex.map(lambda k: _get(DL + Q(k)), keys))
    for b in blobs:
        if b is None: continue
        for r in csv.reader(io.StringIO(_read_zip(b))):
            if not r or not r[0].isdigit(): continue
            rows.append([int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]), float(r[10])])
    rows.sort(); ded = []
    for r in rows:
        if not ded or r[0] != ded[-1][0]: ded.append(r)
    with gzip.open(p + ".tmp", "wt") as f: json.dump(ded, f)
    os.replace(p + ".tmp", p)
    return ded


def funding(sym, end_month="2026-11"):
    """[(ts_settle, rate)] din arhiva lunara de funding."""
    p = os.path.join(CACHE, f"f_{sym}.json.gz")
    if os.path.exists(p):
        with gzip.open(p, "rt") as f: return json.load(f)
    out = []
    keys = [k for k in _monthly(sym, "f") if k[-11:-4] <= end_month]
    with ThreadPoolExecutor(6) as ex:
        blobs = list(ex.map(lambda k: _get(DL + Q(k)), keys))
    for b in blobs:
        if b is None: continue
        for r in csv.reader(io.StringIO(_read_zip(b))):
            if not r or not r[0].isdigit(): continue
            out.append([int(r[0]), float(r[2])])
    out.sort()
    with gzip.open(p + ".tmp", "wt") as f: json.dump(out, f)
    os.replace(p + ".tmp", p)
    return out
