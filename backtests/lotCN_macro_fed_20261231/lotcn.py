"""Lot CN (2026-12-31): socuri macro (dolar + randament 10 ani; VIX) si deriva dinaintea anuntului Fed -> BTC.
Reguli: preinregistrare-lotCN.md. Date gratuite: Yahoo ^TNX, DX-Y.NYB, ^VIX (bare zilnice, inchiderea sedintei SUA);
calendarul FOMC de pe federalreserve.gov (doar sedintele programate). Intrare dupa inchiderea SUA (D+1 01:00 UTC);
FOMC: intrare la 14:00 New York cu o zi inainte de anunt, iesire la 14:00 in ziua anuntului (24h)."""
import json, math, os, re, sys
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigcore as S  # noqa

M_LOT, M_CUM = 4, 230
RUN_HYPS = ("H1", "H2", "H3", "H4")
CDIR = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCN")
NY = ZoneInfo("America/New_York")
S.HZ = {"24": 24 * S.H, "48": 48 * S.H, "72": 72 * S.H}; S.PRIM = "48"
S.PRIMS.update({"H1": "48", "H2": "48", "H3": "24", "H4": "24"})
START = S.ms("2018-01-01")
key = lambda d: int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)


def yahoo(name):
    j = json.load(open(os.path.join(CDIR, name + ".json"), encoding="utf-8"))["chart"]["result"][0]
    out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0: out[key(datetime.fromtimestamp(t, NY).date())] = c
    return out


def macro_score():
    tnx, dxy = yahoo("tnx"), yahoo("dxy"); ks = sorted(set(tnx) & set(dxy))
    dy = {ks[i]: tnx[ks[i]] - tnx[ks[i - 2]] for i in range(2, len(ks))}
    dd = {ks[i]: math.log(dxy[ks[i]] / dxy[ks[i - 2]]) for i in range(2, len(ks))}
    py, pd = S.pct_prior(dy, 252, 120, by_index=True), S.pct_prior(dd, 252, 120, by_index=True)
    return {k: (py[k], pd[k]) for k in py if k in pd}


def vix_score():
    v = yahoo("vix"); ks = sorted(v)
    lv = {ks[i]: math.log(v[ks[i]] / v[ks[i - 1]]) for i in range(1, len(ks))}
    return S.pct_prior(lv, 252, 120, by_index=True)


MON = "January|February|March|April|May|June|July|August|September|October|November|December"
MI = {m[:3]: i + 1 for i, m in enumerate(MON.split("|"))}


def fomc_dates():
    """Ziua anuntului (ultima zi) a sedintelor PROGRAMATE; fara cele neprogramate, anulate sau prin vot notational."""
    out = set()
    for y in (2017, 2018, 2019, 2020):
        s = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", open(os.path.join(CDIR, f"fomc_{y}.html"), encoding="utf-8").read()))
        for m in re.finditer(rf"({MON})(?:/({MON}))? (\d+)(?:-(\d+))? (\([a-z ]+\) )?Meeting - {y}", s):
            if m.group(5): continue
            mon = MI[(m.group(2) or m.group(1))[:3]]; out.add(date(y, mon, int(m.group(4) or m.group(3))))
    t = open(os.path.join(CDIR, "fomc_cal.html"), encoding="utf-8").read()
    for y in range(2021, 2027):
        i = t.find(f"{y} FOMC Meetings"); seg = t[i:t.find("FOMC Meetings", i + 20)]
        for m in re.finditer(r"fomc-meeting__month[^>]*>\s*<strong>([^<]+)</strong>.*?fomc-meeting__date[^>]*>([^<]+)<", seg, re.S):
            mo, dt = m.group(1).strip(), m.group(2).strip()
            if "(" in dt: continue
            mon = MI[mo.split("/")[-1][:3]]; dd = re.findall(r"\d+", dt)[-1]; out.add(date(y, mon, int(dd)))
    out.add(date(2018, 8, 1))  # sedinta 31 iul.-1 aug. 2018: antetul istoric "July/August 31-1" nu e prins de tipar (verificat in lista)
    return sorted(out)


def fomc_score():
    A = {key(d) for d in fomc_dates()}; c, _ = S.btc(); t0 = key(date(2017, 9, 1)); out = {}
    for D in range(t0, S.LAST + S.DAY, S.DAY): out[D] = 1 if D + 2 * S.DAY in A else 0
    return out


def fomc_off(D):
    """ore de la 00:00 UTC a zilei D+1 pana la 14:00 New York in ziua D+1 (ziua dinaintea anuntului)."""
    d = datetime.fromtimestamp((D + S.DAY) / 1000, timezone.utc).date()
    return datetime(d.year, d.month, d.day, 14, tzinfo=NY).astimezone(timezone.utc).hour


_SC = {}
def sc(n, f):
    if n not in _SC: _SC[n] = f()
    return _SC[n]


NM = lambda s: 0.25 <= s[0] <= 0.75 and 0.25 <= s[1] <= 0.75
HYPS = {"H1": lambda: S.events(sc("m", macro_score), lambda s: s[0] >= 0.8 and s[1] >= 0.8, NM, -1, 1, "CN-H1", START, 2),
        "H2": lambda: S.events(sc("m", macro_score), lambda s: s[0] <= 0.2 and s[1] <= 0.2, NM, +1, 1, "CN-H2", START, 2),
        "H3": lambda: S.events(sc("v", vix_score), lambda p: p >= 0.9, lambda p: 0.25 <= p <= 0.75, -1, 1, "CN-H3", START),
        "H4": lambda: S.events(sc("f", fomc_score), lambda x: x == 1, lambda x: x == 0, +1, fomc_off, "CN-H4", START)}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1:] == ["dates"]:
        print([str(d) for d in fomc_dates() if d.year >= 2018])
    elif sys.argv[1:] == ["mde"]:
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_CN.json"))
    elif sys.argv[1:] == ["run"]:
        S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(here, "results_lotCN.json"))
