"""Descarca arhiva zilnica Binance 'metrics' (futures UM, 5 minute) pentru 40 de monede fixe (lista din BU) si pastreaza
doar mediile zilnice: ln(sum_toptrader_long_short_ratio) - ln(count_long_short_ratio) si rapoartele brute.
Zip-urile nu se pastreaza. Iesire: .cache/lotCA/<COIN>.json = {zi: [S, top_poz, top_cont, toate_conturile, n_randuri]}."""
import csv, io, json, math, os, re, sys, time, urllib.request, zipfile, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCA"); os.makedirs(OUT, exist_ok=True)
COINS = ("BTC ETH XRP SOL DOGE ADA TRX LINK AVAX DOT LTC BCH XLM UNI ATOM ETC FIL NEAR APT ARB OP SUI AAVE ICP HBAR VET "
         "ALGO SAND MANA AXS XTZ THETA CHZ CRV SUSHI GRT 1INCH COMP SNX INJ").split()
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix=data/futures/um/daily/metrics/{s}/&marker={m}"
BASE = "https://data.binance.vision/"; LAST = "2026-11-30"
UA = {"User-Agent": "research-client"}


def get(url, tries=6):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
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
    except Exception:
        return key[-14:-4], None
    h = rows[0]; iT, iC, iA = h.index("sum_toptrader_long_short_ratio"), h.index("count_toptrader_long_short_ratio"), h.index("count_long_short_ratio")
    s, t, c, a, n = 0.0, 0.0, 0.0, 0.0, 0
    for r in rows[1:]:
        try: T, C, A = float(r[iT]), float(r[iC]), float(r[iA])
        except (ValueError, IndexError): continue
        if T > 0 and A > 0 and C > 0:
            s += math.log(T) - math.log(A); t += T; c += C; a += A; n += 1
    return key[-14:-4], ([s / n, t / n, c / n, a / n, n] if n else None)


for coin in COINS:
    f = os.path.join(OUT, coin + ".json")
    if os.path.exists(f): continue
    ks = keys(coin + "USDT"); t0 = time.time()
    with cf.ThreadPoolExecutor(12) as ex: res = dict(ex.map(day, ks))
    res = {d: v for d, v in res.items() if v}
    json.dump(res, open(f, "w")); print(coin, len(ks), len(res), min(res) if res else None, "%.0fs" % (time.time() - t0), flush=True)
