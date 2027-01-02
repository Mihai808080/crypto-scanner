"""Descarca indicele Binance BVOL (volatilitatea implicita din optiuni, la secunda) pentru BTC si ETH, din
data.binance.vision (public). Pastreaza doar valoarea de inchidere a fiecarei zile UTC (ultimul rand) si media zilei.
Zip-urile nu se pastreaza. Iesire: .cache/lotCB/<ASSET>.json = {zi: [inchidere, medie, n_randuri]}."""
import csv, io, json, os, re, time, urllib.request, zipfile, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCB"); os.makedirs(OUT, exist_ok=True)
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix=data/option/daily/BVOLIndex/{s}/&marker={m}"
BASE = "https://data.binance.vision/"; LAST = "2026-11-30"; UA = {"User-Agent": "research-client"}


def get(url, tries=6):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as ex:
            if "404" in str(ex): return None
            time.sleep(3 * (k + 1))
    return None


def keys(sym):
    out, marker = [], ""
    while True:
        x = get(S3.format(s=sym, m=marker)).decode()
        ks = re.findall(r"<Key>([^<]*\.zip)</Key>", x); out += ks
        if "<IsTruncated>true</IsTruncated>" not in x or not ks: break
        marker = re.findall(r"<Key>([^<]*)</Key>", x)[-1]
    return [k for k in out if k[-14:-4] <= LAST]


def day(key):
    b = get(BASE + key)
    if not b: return key[-14:-4], None
    try:
        z = zipfile.ZipFile(io.BytesIO(b)); rows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
        vals = [(int(r[0]), float(r[4])) for r in rows[1:] if len(r) >= 5 and r[4]]
    except Exception:
        return key[-14:-4], None
    if not vals: return key[-14:-4], None
    vals.sort()
    return key[-14:-4], [vals[-1][1], sum(v for _, v in vals) / len(vals), len(vals)]


for sym in ("BTCBVOLUSDT", "ETHBVOLUSDT"):
    f = os.path.join(OUT, sym[:3] + ".json")
    if os.path.exists(f): continue
    ks = keys(sym); t0 = time.time()
    with cf.ThreadPoolExecutor(6) as ex: res = dict(ex.map(day, ks))
    res = {d: v for d, v in res.items() if v}
    json.dump(res, open(f, "w")); print(sym, len(ks), len(res), min(res), max(res), "%.0fs" % (time.time() - t0), flush=True)
