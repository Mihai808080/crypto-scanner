"""Descarca lumanarile zilnice BtcTurk (perechi TRY active azi + USDTTRY) din API-ul public graph-api.btcturk.com.
Iesire: .cache/btcturk/days_<BASE>.json = [[t_ms (zi UTC), o, h, l, c (TRY), valoare_usd]], valoare_usd = v * c / USDTTRY(c)."""
import json, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "btcturk"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "research-client"}
T0, T1 = 1575158400, 1796083200  # 1 dec 2019 .. 1 dec 2026


def get(url, tries=6):
    for k in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except Exception:
            time.sleep(3 * (k + 1))
    return None


def kl(sym):
    d = get(f"https://graph-api.btcturk.com/v1/klines/history?symbol={sym}&resolution=1D&from={T0}&to={T1}")
    if not d or d.get("s") != "ok": return []
    return [(t * 1000, o, h, l, c, v) for t, o, h, l, c, v in zip(d["t"], d["o"], d["h"], d["l"], d["c"], d["v"]) if t * 1000 < 1796083200000 - 86400000 * 0]


info = get("https://api.btcturk.com/api/v2/server/exchangeinfo")["data"]["symbols"]
bases = sorted({s["numerator"] for s in info if s.get("denominator") == "TRY" and s.get("status") == "TRADING"} - {"USDT", "USDC"})
usd = {t: c for t, o, h, l, c, v in kl("USDTTRY")}
print("USDTTRY", len(usd), min(usd), max(usd), flush=True)
n_ok = 0
for b in bases:
    rows = kl(b + "TRY"); time.sleep(0.4)
    out = [[t, o, h, l, c, v * c / usd[t]] for t, o, h, l, c, v in rows if t in usd and usd[t] > 0 and c > 0]
    if out:
        json.dump(out, open(os.path.join(OUT, f"days_{b}.json"), "w")); n_ok += 1
print("perechi", len(bases), "cu date", n_ok, flush=True)
