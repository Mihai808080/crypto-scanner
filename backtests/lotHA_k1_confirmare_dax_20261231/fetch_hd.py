"""Descarca bare de 1 minut GRXEUR (indicele DAX) de pe HistData.com (formular public, fara cont): ani intregi, 2026 pe luni.
Ritm lent (o cerere la 3 s). Zip-urile merg in perp_univ/.cache/lotHA/hd (date nesigure, doar citite ca text)."""
import os, re, sys, time, urllib.request, urllib.parse
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ", ".cache", "lotHA", "hd"); os.makedirs(OUT, exist_ok=True)
BASE = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/grxeur"
UA = {"User-Agent": "research-client/1.0"}


def get(url, data=None, ref=None):
    h = dict(UA)
    if ref: h["Referer"] = ref
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers=h)
    with urllib.request.urlopen(req, timeout=120) as r: return r.read()


def one(path_tail, fname):
    p = os.path.join(OUT, fname)
    if os.path.exists(p): return "cache"
    page = BASE + path_tail; html = get(page).decode("utf8", "ignore")
    f = dict(re.findall(r'name="(tk|date|datemonth|platform|timeframe|fxpair)" id="\w+" value="([^"]*)"', html))
    if "tk" not in f: return "fara formular"
    b = get("https://www.histdata.com/get.php", f, ref=page)
    if not b.startswith(b"PK"): return "nu e zip"
    open(p, "wb").write(b); return len(b)


if __name__ == "__main__":
    for y in range(int(sys.argv[1]) if len(sys.argv) > 1 else 2008, 2026):
        print(y, one(f"/{y}", f"GRX_{y}.zip"), flush=True); time.sleep(3)
    for m in range(1, 12):
        print("2026", m, one(f"/2026/{m}", f"GRX_2026_{m:02d}.zip"), flush=True); time.sleep(3)
