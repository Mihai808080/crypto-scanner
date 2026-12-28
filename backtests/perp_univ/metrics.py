"""Metrici Binance USDT-M (data.binance.vision, fisiere zilnice, din 2021-12 pentru altcoins): open interest,
raport long/short top traderi (conturi si pozitii), raport long/short toate conturile, raport taker.
Doar zilele lichide (vezi liquid_days). Pastram doar instantaneul de la fiecare ora fixa: [ts, oi, oi_value, top_acc, top_pos, all_acc, taker].
Cache in .cache/m_<SYM>.json.gz (gitignored). Date publice, nimic secret.
Rulare: python metrics.py A   (descarca pentru jumatatea A; reluabil)"""
import csv, gzip, io, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import threading
import requests
import data

LAST_DAY = "2026-11-30"
MIN_LIQ = 10e6   # descarcam doar zilele cu mediana volumului pe 30 de zile >= $10 mil (+31 de zile in urma)
DAY = 86400000
_tl = threading.local()


def _get(url, tries=6):
    s = getattr(_tl, "s", None)
    if s is None: s = _tl.s = requests.Session()
    for a in range(tries):
        try:
            r = s.get(url, timeout=60)
            if r.status_code == 404: return None
            if r.status_code == 200: return r.content
        except Exception:
            pass
        time.sleep(2 * (a + 1))
    raise RuntimeError("download esuat: " + url)


def liquid_days(sym):
    """Zilele (YYYY-MM-DD) cu mediana volumului zilnic pe 30 de zile anterioare >= MIN_LIQ, plus 31 de zile in urma."""
    v = {}
    for r in data.klines(sym): v[r[0] // DAY] = v.get(r[0] // DAY, 0.0) + r[5]
    ks = sorted(v); keep = set()
    for i, k in enumerate(ks):
        prev = [v[x] for x in ks[max(0, i - 30):i]]
        if len(prev) >= 20 and sorted(prev)[len(prev) // 2] >= MIN_LIQ:
            keep.update(range(k - 31, k + 1))
    return {datetime.fromtimestamp(k * 86400, timezone.utc).strftime("%Y-%m-%d") for k in keep}


def _parse(blob):
    out = []
    for r in csv.reader(io.StringIO(data._read_zip(blob))):
        if not r or not r[0][:2].isdigit(): continue
        t = r[0]
        if t[14:16] != "00": continue
        try:
            ts = int(datetime.strptime(t[:16], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp() * 1000)
            vals = [float(x) if x not in ("", None) else None for x in r[2:8]]
        except ValueError:
            continue
        out.append([ts] + vals)
    return out


def metrics(sym, fetch=True):
    p = os.path.join(data.CACHE, f"m_{sym}.json.gz")
    if os.path.exists(p):
        with gzip.open(p, "rt") as f: return json.load(f)
    if not fetch: return None
    _, keys = data._list(f"data/futures/um/daily/metrics/{sym}/", delimiter=False)
    days = liquid_days(sym)
    keys = sorted(k for k in keys if k.endswith(".zip") and k[-14:-4] <= LAST_DAY and k[-14:-4] in days)
    with ThreadPoolExecutor(32) as ex:
        blobs = list(ex.map(lambda k: _get(data.DL + data.Q(k)), keys))
    rows = []
    for b in blobs:
        if b is None: continue
        try: rows += _parse(b)
        except Exception: pass
    rows.sort(); ded = []
    for r in rows:
        if not ded or r[0] != ded[-1][0]: ded.append(r)
    with gzip.open(p + ".tmp", "wt") as f: json.dump(ded, f)
    os.replace(p + ".tmp", p)
    return ded


if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    u = json.load(open(os.path.join(data.HERE, "universe.json"), encoding="utf-8"))
    syms = [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]
    t0 = time.time()
    for i, s in enumerate(syms):
        n = len(metrics(s))
        print(f"{i + 1}/{len(syms)} {s} {n} ore {time.time() - t0:.0f}s", flush=True)
    print("GATA", flush=True)
