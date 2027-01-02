"""Lot BH: lumanari zilnice Binance USDT-M (data.binance.vision, arhiva publica) doar pentru volum quote si numarul de
tranzactii (count). Lunile se iau din cache-ul orar existent (fara listari S3). Iesire: .cache/lotBH/d1_SYM.json
{zi_ms: [quote_volume, count]}."""
import csv, io, json, os, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
OUT = os.path.join(K.data.CACHE, "lotBH"); os.makedirs(OUT, exist_ok=True)


def one(sym):
    p = os.path.join(OUT, f"d1_{sym}.json")
    if os.path.exists(p): return sym, -1
    if not sym.isascii(): return sym, -2
    try:
        return _one(sym, p)
    except Exception:
        return sym, -3


def _one(sym, p):
    rows = K.data.klines(sym)
    months = sorted({datetime.fromtimestamp(r[0] / 1000, timezone.utc).strftime("%Y-%m") for r in rows})
    out = {}
    for m in months:
        b = K.data._get(f"{K.data.DL}data/futures/um/monthly/klines/{sym}/1d/{sym}-1d-{m}.zip")
        if not b: continue
        z = zipfile.ZipFile(io.BytesIO(b))
        for r in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
            if r and r[0].isdigit(): out[int(r[0])] = [float(r[7]), int(r[8])]
    json.dump(out, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
    return sym, len(out)


if __name__ == "__main__":
    syms = K.universe("A") + K.universe("B")
    with ThreadPoolExecutor(16) as ex:
        for i, (s, n) in enumerate(ex.map(one, syms)):
            if i % 50 == 0: print(i, len(syms), s, n, flush=True)
    print("gata", len(syms))
