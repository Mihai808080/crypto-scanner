"""Lot CI: descarca tranzactiile publice de optiuni BTC Deribit (history.deribit.com), zilnic 06:00-08:00 UTC
(cele doua ore dinaintea expirarii zilnice de la 08:00). Iesire: .cache/lotCI/trades.jsonl, un rand pe zi:
{"day": "YYYY-MM-DD", "t": [[ts, instrument, iv, index_price, amount], ...]}. Reluabil."""
import json, os, sys, time, urllib.request
from datetime import datetime, timedelta, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "perp_univ", ".cache", "lotCI", "trades.jsonl")
URL = ("https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time?currency=BTC&kind=option"
       "&start_timestamp={a}&end_timestamp={b}&count=1000&sorting=asc&include_old=true")
done = set()
if os.path.exists(OUT):
    for ln in open(OUT, encoding="utf-8"): done.add(json.loads(ln)["day"])
d = datetime(2024, 9, 1, tzinfo=timezone.utc); end = datetime(2026, 11, 30, tzinfo=timezone.utc)
f = open(OUT, "a", encoding="utf-8")
while d <= end:
    day = d.strftime("%Y-%m-%d")
    if day not in done:
        a = int((d + timedelta(hours=6)).timestamp() * 1000); b = a + 2 * 3600 * 1000; rows = []
        while True:
            for k in range(5):
                try:
                    r = json.loads(urllib.request.urlopen(urllib.request.Request(URL.format(a=a, b=b), headers={"User-Agent": "research-client"}), timeout=60).read())["result"]; break
                except Exception:
                    time.sleep(3 * (k + 1))
            else:
                sys.exit("esec " + day)
            tr = r["trades"]
            rows += [[x["timestamp"], x["instrument_name"], x.get("iv"), x["index_price"], x["amount"]] for x in tr]
            if not r["has_more"] or not tr: break
            a = tr[-1]["timestamp"] + 1
        f.write(json.dumps({"day": day, "t": rows}) + "\n"); f.flush()
        if d.day == 1: print(day, len(rows), flush=True)
    d += timedelta(days=1)
print("GATA", flush=True)
