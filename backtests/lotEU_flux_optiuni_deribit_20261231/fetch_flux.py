"""Lot EU: descarca toate tranzactiile publice de optiuni BTC Deribit (history.deribit.com), pe zile UTC intregi, din 21 nov. 2024
(inceputul arhivei publice) pana pe 30 nov. 2026, si pastreaza doar sumele pe zi (nu tranzactiile).
Iesire: .cache/lotEU/flux.jsonl, un rand pe zi: {"day", "n", "bC", "sC", "bP", "sP"} = numar de tranzactii si cantitatea (BTC)
cumparata / vanduta de initiator (taker, campul direction) pe call-uri si put-uri. Reluabil."""
import json, os, sys, time, urllib.request
from datetime import datetime, timedelta, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "perp_univ", ".cache", "lotEU", "flux.jsonl")
URL = ("https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time?currency=BTC&kind=option"
       "&start_timestamp={a}&end_timestamp={b}&count=1000&sorting=asc&include_old=true")
import threading
from concurrent.futures import ThreadPoolExecutor
done = set()
if os.path.exists(OUT):
    for ln in open(OUT, encoding="utf-8"): done.add(json.loads(ln)["day"])
LOCK = threading.Lock(); f = open(OUT, "a", encoding="utf-8")


def one(d):
    day = d.strftime("%Y-%m-%d")
    a = int(d.timestamp() * 1000); b = a + 86400 * 1000 - 1; agg = {"day": day, "n": 0, "bC": 0.0, "sC": 0.0, "bP": 0.0, "sP": 0.0}; seen = set()
    while True:
        for k in range(8):
            try:
                r = json.loads(urllib.request.urlopen(urllib.request.Request(URL.format(a=a, b=b), headers={"User-Agent": "research-client"}), timeout=60).read())["result"]; break
            except Exception:
                time.sleep(3 * (k + 1))
        else:
            print("esec", day, flush=True); return
        tr = r["trades"]
        for x in tr:
            if x["trade_id"] in seen: continue
            seen.add(x["trade_id"]); side = x["instrument_name"][-1]
            if side not in "CP": continue
            agg["n"] += 1; agg[("b" if x["direction"] == "buy" else "s") + side] += x["amount"]
        if not r["has_more"] or not tr: break
        a = tr[-1]["timestamp"]; time.sleep(0.1)
    with LOCK:
        f.write(json.dumps(agg) + "\n"); f.flush()
    if d.day == 1: print(day, agg["n"], flush=True)


days = []; d = datetime(2024, 11, 21, tzinfo=timezone.utc); end = datetime(2026, 11, 30, tzinfo=timezone.utc)
while d <= end:
    if d.strftime("%Y-%m-%d") not in done: days.append(d)
    d += timedelta(days=1)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, days))
print("GATA", flush=True)
