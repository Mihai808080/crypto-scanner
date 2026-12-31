"""Lot FO (2026-12-31): fan tokeni Binance (spot) si rezultatele meciurilor din campionat (openfootball/football.json, GitHub, gratuit).
Cache: backtests/perp_univ/.cache/lotFO/{TOKEN}.json (lumanari orare spot [t_ms, o, h, l, c, volum_quote]) si matches.json.
Arhivele zip se citesc doar ca date (zipfile + csv), nimic nu se executa."""
import csv, io, json, os, time, urllib.request, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); CD = os.path.join(HERE, "..", "perp_univ", ".cache", "lotFO"); os.makedirs(CD, exist_ok=True)
UA = {"User-Agent": "research-client/1.0"}
TOK = ["PSG", "JUV", "ACM", "ASR", "LAZIO", "BAR", "ATM", "CITY", "PORTO"]


def get(url):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(3 + 5 * k)
        except Exception:
            time.sleep(3 + 5 * k)
    return None


for s in TOK:
    out = os.path.join(CD, s + ".json")
    if os.path.exists(out): continue
    rows = []
    for y in range(2020, 2027):
        for m in range(1, 13):
            if (y, m) < (2020, 8) or (y, m) > (2026, 11): continue
            b = get(f"https://data.binance.vision/data/spot/monthly/klines/{s}USDT/1h/{s}USDT-1h-{y}-{m:02d}.zip")
            if not b: continue
            z = zipfile.ZipFile(io.BytesIO(b))
            for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8")):
                if not r or not r[0].isdigit(): continue
                t = int(r[0]); t = t // 1000 if t > 10 ** 14 else t
                rows.append([t, float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])])
    rows.sort(); json.dump(rows, open(out, "w")); print(s, len(rows), rows[0][0] if rows else None, flush=True)

M = {}
for season in ["2020-21", "2021-22", "2022-23", "2023-24", "2024-25", "2025-26", "2026-27"]:
    for lg in ["it.1", "es.1", "fr.1", "en.1", "pt.1"]:
        b = get(f"https://raw.githubusercontent.com/openfootball/football.json/master/{season}/{lg}.json")
        if b: M[f"{season}/{lg}"] = json.loads(b)["matches"]
json.dump(M, open(os.path.join(CD, "matches.json"), "w")); print("meciuri", {k: len(v) for k, v in M.items()}, flush=True)
