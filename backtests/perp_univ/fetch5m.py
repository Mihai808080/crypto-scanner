"""Date de 5 minute pentru lotul S (revenire dupa lichidare fortata): klines 5m (lunare) + open interest la 5 minute
(din fisierele zilnice `metrics`). Doar zilele lichide (metrics.liquid_days) din 2021-12 incoace (de cand exista OI pe altcoins).
Cache: .cache/k5_<SYM>.json.gz = [ts,o,h,l,c,quote_vol,taker_buy_quote], .cache/o5_<SYM>.json.gz = [ts, oi].
Date publice, nimic secret. Rulare: python fetch5m.py A   (reluabil)"""
import csv, gzip, io, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import data, metrics

FIRST_DAY = "2021-12-01"


def _save(p, rows):
    rows.sort(); ded = []
    for r in rows:
        if not ded or r[0] != ded[-1][0]: ded.append(r)
    with gzip.open(p + ".tmp", "wt") as f: json.dump(ded, f)
    os.replace(p + ".tmp", p); return ded


def _load(p):
    with gzip.open(p, "rt") as f: return json.load(f)


def fetch(sym, fetch=True):
    pk = os.path.join(data.CACHE, f"k5_{sym}.json.gz"); po = os.path.join(data.CACHE, f"o5_{sym}.json.gz")
    if os.path.exists(pk) and os.path.exists(po): return _load(pk), _load(po)
    if not fetch: return None, None
    days = {d for d in metrics.liquid_days(sym) if FIRST_DAY <= d <= metrics.LAST_DAY}
    if not days: return _save(pk, []), _save(po, [])
    months = sorted({d[:7] for d in days})
    _, kk = data._list(f"data/futures/um/monthly/klines/{sym}/5m/", delimiter=False)
    kk = [k for k in kk if k.endswith(".zip") and k[-11:-4] in months]
    _, mk = data._list(f"data/futures/um/daily/metrics/{sym}/", delimiter=False)
    mk = [k for k in mk if k.endswith(".zip") and k[-14:-4] in days]
    with ThreadPoolExecutor(32) as ex:
        kb = list(ex.map(lambda k: metrics._get(data.DL + data.Q(k)), kk))
        mb = list(ex.map(lambda k: metrics._get(data.DL + data.Q(k)), mk))
    krows = []
    for b in kb:
        if b is None: continue
        for r in csv.reader(io.StringIO(data._read_zip(b))):
            if not r or not r[0].isdigit(): continue
            t = int(r[0])
            if datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y-%m-%d") not in days: continue
            krows.append([t, float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]), float(r[10])])
    orows = []
    for b in mb:
        if b is None: continue
        try:
            for r in csv.reader(io.StringIO(data._read_zip(b))):
                if not r or not r[0][:2].isdigit() or not r[2]: continue
                ts = int(datetime.strptime(r[0][:16], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp() * 1000)
                orows.append([ts, float(r[2])])
        except Exception:
            pass
    return _save(pk, krows), _save(po, orows)


if __name__ == "__main__":
    half = sys.argv[1] if len(sys.argv) > 1 else "A"
    u = json.load(open(os.path.join(data.HERE, "universe.json"), encoding="utf-8"))
    syms = [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]
    t0 = time.time()
    for i, s in enumerate(syms):
        k, o = fetch(s)
        print(f"{i + 1}/{len(syms)} {ascii(s)} k5={len(k)} oi5={len(o)} {time.time() - t0:.0f}s", flush=True)
    print("GATA", flush=True)
