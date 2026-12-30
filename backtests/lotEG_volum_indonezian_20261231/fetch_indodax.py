"""Descarca lumanarile zilnice Indodax (perechi IDR active azi + USDTIDR) din API-ul public tradingview/history_v2.
Iesire: .cache/indodax/days_<BASE>.json = [[t_ms, o, h, l, c (IDR), valoare_usd]], valoare_usd = v * c / USDTIDR(c), acelasi format ca BtcTurk (lotul CE).
Alinierea zilei se verifica separat (verifica_ziua.py), inainte de orice calcul cu semn."""
import json, os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "indodax"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "research-client"}; T0, T1 = 1575158400, 1796083200


def get(url, tries=6):
    for k in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except Exception: time.sleep(3 * (k + 1))


def kl(sym):
    d = get(f"https://indodax.com/tradingview/history_v2?symbol={sym}&tf=1D&from={T0}&to={T1}") or []
    return [(int(x["Time"]) * 1000, float(x["Open"]), float(x["High"]), float(x["Low"]), float(x["Close"]), float(x["Volume"])) for x in d if x.get("Close")]


pairs = get("https://indodax.com/api/pairs")
bases = sorted({p["traded_currency"].upper() for p in pairs if p.get("base_currency") == "idr"} - {"USDT", "USDC"})
usd = {t: c for t, o, h, l, c, v in kl("USDTIDR")}
print("USDTIDR", len(usd), flush=True); n = 0
for b in bases:
    rows = kl(b + "IDR"); time.sleep(0.4)
    out = [[t, o, h, l, c, v * c / usd[t]] for t, o, h, l, c, v in rows if t in usd and usd[t] > 0 and c > 0]
    if out: json.dump(out, open(os.path.join(OUT, f"days_{b}.json"), "w")); n += 1
print("perechi", len(bases), "cu date", n, flush=True)
