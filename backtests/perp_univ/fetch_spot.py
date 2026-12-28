"""Klines spot 1h (data.binance.vision, arhive lunare) pentru monedele din jumatatea A, doar lunile cu zile lichide
(metrics.liquid_days). Perpetuele cu prefix 1000 / 1000000 (ex. 1000PEPEUSDT) se leaga de spotul fara prefix (PEPEUSDT);
pretul nu conteaza aici, doar volumul in $. Cache: .cache/s_<SYM perp>.json.gz = [ts,o,h,l,c,quote_vol,taker_buy_quote]
([] daca nu exista spot). Date publice, nimic secret. Rulare: python fetch_spot.py A   (reluabil)"""
import csv, gzip, io, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import data, metrics


def spot_name(sym):
    m = re.match(r"^(1000000|100000|10000|1000|1M)(.+)$", sym)
    return [sym] + ([m.group(2)] if m else [])


def fetch(sym, fetch=True):
    p = os.path.join(data.CACHE, f"s_{sym}.json.gz")
    if os.path.exists(p):
        with gzip.open(p, "rt") as f: return json.load(f)
    if not fetch: return None
    months = sorted({d[:7] for d in metrics.liquid_days(sym) if d <= metrics.LAST_DAY})
    rows = []
    for nm in spot_name(sym):
        _, keys = data._list(f"data/spot/monthly/klines/{nm}/1h/", delimiter=False)
        keys = [k for k in keys if k.endswith(".zip") and k[-11:-4] in months]
        if not keys: continue
        with ThreadPoolExecutor(24) as ex:
            blobs = list(ex.map(lambda k: metrics._get(data.DL + data.Q(k)), keys))
        for b in blobs:
            if b is None: continue
            for r in csv.reader(io.StringIO(data._read_zip(b))):
                if not r or not r[0].isdigit(): continue
                t = int(r[0])
                if t > 10 ** 14: t //= 1000  # arhiva spot din 2025 e in microsecunde
                rows.append([t, float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]), float(r[10])])
        break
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
        print(f"{i + 1}/{len(syms)} {ascii(s)} {len(fetch(s))} ore {time.time() - t0:.0f}s", flush=True)
    print("GATA", flush=True)
