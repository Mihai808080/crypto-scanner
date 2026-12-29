"""Lot AY: momentul listarii pe piata KRW a Upbit (date publice, API de cotatii fara cheie).
Pentru fiecare piata KRW-XXX activa: prima lumanare zilnica (paginare inapoi), apoi prima lumanare de 60 de minute
din acea zi = ora deschiderii pietei KRW. Iesire: .cache/upbit/listings.json  {simbol: {"t_ms":..., "first_day":...}}.
Limitare declarata: API-ul nu listeaza pietele delistate (bias de supravietuire)."""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "upbit"); os.makedirs(OUT, exist_ok=True)
API = "https://api.upbit.com/v1"


def get(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            time.sleep(0.15)
            return data
        except Exception as e:
            time.sleep(1.5 * (k + 1))
    raise RuntimeError("esec la " + url)


def first_day(market):
    to = None; earliest = None
    for _ in range(40):
        url = f"{API}/candles/days?market={market}&count=200" + (f"&to={to}" if to else "")
        rows = get(url)
        if not rows: break
        earliest = min(rows, key=lambda r: r["candle_date_time_utc"])["candle_date_time_utc"]
        if len(rows) < 200: break
        to = earliest.replace("T", "%20")
    return earliest


def first_hour(market, day_utc):
    d = datetime.strptime(day_utc, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    to = (d + timedelta(days=2)).strftime("%Y-%m-%d%%20%H:%M:%S")
    rows = get(f"{API}/candles/minutes/60?market={market}&count=200&to={to}")
    if not rows: return None
    return min(rows, key=lambda r: r["candle_date_time_utc"])["candle_date_time_utc"]


if __name__ == "__main__":
    p = os.path.join(OUT, "listings.json")
    res = json.load(open(p)) if os.path.exists(p) else {}
    mk = [m["market"] for m in get(f"{API}/market/all?isDetails=false") if m["market"].startswith("KRW-")]
    for i, m in enumerate(mk):
        sym = m[4:]
        if sym in res: continue
        fd = first_day(m)
        if fd is None: continue
        fh = first_hour(m, fd)
        t = datetime.strptime(fh or fd, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        res[sym] = {"market": m, "first_day": fd, "first_hour": fh, "t_ms": int(t.timestamp() * 1000)}
        if i % 20 == 0:
            json.dump(res, open(p, "w"), indent=0); print(i, len(mk), sym, fh, flush=True)
    json.dump(res, open(p, "w"), indent=0)
    print("gata", len(res))
