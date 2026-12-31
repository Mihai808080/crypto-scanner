"""Lot FP (2026-12-31, idee proprie, surse noi): socurile bursei coreene (KOSPI) si ale petrolului -> BTC/ETH. Reguli: preinregistrare-lotFP.md.
Date: Yahoo chart zilnic (^KS11 in ora Seulului, CL=F in ora New Yorkului). Soc: |r(D)| >= p80 din |r| pe cele 252 de zile anterioare (min. 120).
H1: KOSPI soc -> BTC+ETH in aceeasi directie, intrare D 07:00 UTC (dupa inchiderea de la 06:30 UTC), 24h.
H2: petrol soc in sus -> SHORT BTC+ETH; H3: petrol soc in jos -> LONG; intrare la inchiderea SUA + 1h (ca in FH), 24h.
Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile calme (p < 0,5) cu acelasi semn, potrivite pe randamentul zilei."""
import bisect, json, os, sys, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
CDIR = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFP")
NY, SEO = ZoneInfo("America/New_York"), ZoneInfo("Asia/Seoul")
START = S.ms("2020-06-01")


def yahoo(tk, tz):
    p = os.path.join(CDIR, tk.replace("^", "_").replace("=", "_") + ".json")
    if not os.path.exists(p):
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{tk}?period1=1514764800&period2=1798761600&interval=1d"
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
            open(p, "wb").write(r.read())
    j = json.load(open(p, encoding="utf-8"))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0:
            d = datetime.fromtimestamp(t, tz).date(); out[int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)] = c
    return out


def score(tk, tz):
    px = yahoo(tk, tz); ks = sorted(px); sc = {}
    x = {ks[i]: px[ks[i]] / px[ks[i - 1]] - 1 for i in range(1, len(ks))}; kk = sorted(x)
    for i, D in enumerate(kk):
        prev = sorted(abs(x[k]) for k in kk[max(0, i - 252):i])
        if len(prev) >= 120: sc[D] = (x[D], bisect.bisect_left(prev, abs(x[D])) / len(prev))
    return sc


def close_off(D):
    d = datetime.fromtimestamp(D / 1000, timezone.utc).date()
    return datetime(d.year, d.month, d.day, 16, 0, tzinfo=NY).astimezone(timezone.utc).hour + 1 - 24


def build(hk):
    if hk == "H1": sc, dirs, off = score("^KS11", SEO), (1, -1), -17
    else: sc, dirs, off = score("CL=F", NY), ((-1,) if hk == "H2" else (1,)), close_off
    ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        for d in dirs:
            sgn = d if hk == "H1" else -d  # H1: aceeasi directie; H2/H3: directie opusa petrolului
            e, _ = S.events(sc, lambda v, s=sgn: v[1] >= 0.8 and s * v[0] > 0, lambda v, s=sgn: v[1] < 0.5 and s * v[0] > 0,
                            d, off, f"FP-{hk}-{d}", START, cool_days=1, sym=sym)
            for x in e: x["sym"] = sym; x["x"] = x["s"][0]
            ev += e
    return ev, {"events": len(ev), "zile_soc": sum(1 for D, v in sc.items() if D >= START and v[1] >= 0.8)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2"), "H3": lambda: build("H3")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 3, M_CUM, os.path.join(here, "mde_FP.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFP.json"))
