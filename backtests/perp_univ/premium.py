"""Premium index Binance USDT-M pe 1h (perp vs index spot), arhive lunare data.binance.vision.
Randuri: [ts, o, h, l, c] ale premiumului (fractie, ex. 0.001 = 0,1%). Cache .cache/p_<SYM>.json.gz (gitignored).
Rulare: python premium.py A"""
import csv, gzip, io, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import data


def premium(sym, end_month="2026-11", fetch=True):
    p = os.path.join(data.CACHE, f"p_{sym}.json.gz")
    if os.path.exists(p):
        with gzip.open(p, "rt") as f: return json.load(f)
    if not fetch: return None
    _, keys = data._list(f"data/futures/um/monthly/premiumIndexKlines/{sym}/1h/", delimiter=False)
    keys = sorted(k for k in keys if k.endswith(".zip") and k[-11:-4] <= end_month)
    with ThreadPoolExecutor(24) as ex:
        blobs = list(ex.map(lambda k: data._get(data.DL + data.Q(k)), keys))
    rows = []
    for b in blobs:
        if b is None: continue
        for r in csv.reader(io.StringIO(data._read_zip(b))):
            if not r or not r[0].isdigit(): continue
            rows.append([int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])])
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
        print(f"{i + 1}/{len(syms)} {s} {len(premium(s))} ore {time.time() - t0:.0f}s", flush=True)
    print("GATA", flush=True)
