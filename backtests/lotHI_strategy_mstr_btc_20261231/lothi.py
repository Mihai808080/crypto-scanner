"""Lot HI (2026-12-31): anunturile de cumparare BTC ale Strategy (MicroStrategy) -> BTC. Reguli: preinregistrare-lotHI.md.
Evenimente: registrul public strategy.com/ledger (data raportarii, BTC cumparati), ora = acceptarea 8-K-ului in EDGAR
(data.sec.gov) din aceeasi zi; intrarea la prima ora fixa >= 30 min dupa acceptare (implicit 13:00 UTC daca lipseste).
H1: cumparare >= 100 BTC -> LONG 24h (pauza 1z); H2: idem 72h (pauza 3z). Null C: zile fara anunt. Motor sig2 din lotul ET."""
import glob, json, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "72"}
START = S.ms("2020-08-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHI")
_E = {}


def ledger():
    out = []
    for r in open(os.path.join(CD, "ledger.txt")).read().strip().split(";"):
        n, d, b, c = r.split("|"); m, dd, y = map(int, d.split("/"))
        btc = -int(b.strip("()").replace(",", "")) if b.startswith("(") else int(b.replace(",", ""))
        out.append({"n": int(n), "date": "%04d-%02d-%02d" % (y, m, dd), "btc": btc, "usd_m": int(c.replace(",", ""))})
    return sorted(out, key=lambda x: x["date"])


def accept_times():
    acc = {}
    for fn in ("sub.json", "sub001.json"):
        d = json.load(open(os.path.join(CD, fn))); r = d["filings"]["recent"] if "filings" in d else d
        for i in range(len(r["form"])):
            if r["form"][i] != "8-K": continue
            pri = 0 if ("8.01" in r["items"][i] or "7.01" in r["items"][i]) else 1
            t = datetime.strptime(r["acceptanceDateTime"][i][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            acc.setdefault(r["filingDate"][i], []).append((pri, t))
    return {k: min(v)[1] for k, v in acc.items()}


def events_table():
    if _E: return _E
    acc = accept_times(); rows = []
    for x in ledger():
        a = acc.get(x["date"]); src = "edgar"
        if a is None: a = datetime.strptime(x["date"] + " 13:00", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc); src = "implicit"
        ms = int(a.timestamp() * 1000); e = (ms // S.H + 1) * S.H
        if e - ms < 30 * 60 * 1000: e += S.H
        x.update({"accept": a.isoformat(), "src": src, "entry": e, "D": (e // S.DAY - 1) * S.DAY, "off": (e % S.DAY) // S.H}); rows.append(x)
    _E["rows"] = rows; return _E


def score(min_btc):
    rows = events_table()["rows"]; ev = {x["D"]: x for x in rows if x["btc"] >= min_btc}
    allD = {x["D"] for x in rows}; out = {}
    for D in range(START - S.DAY, S.LAST + S.DAY, S.DAY): out[D] = 1 if D in ev else (-1 if D in allD else 0)
    return out


def off_h(D):
    x = next((r for r in events_table()["rows"] if r["D"] == D), None)
    return x["off"] if x else 14


def mk(tag, d, cool, hz=None):
    def f():
        return S.events(score(100), lambda q: q == 1, lambda q: q == 0, d, off_h, "HI-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", +1, 1), "H2": mk("H2", +1, 3)}

if __name__ == "__main__":
    if sys.argv[1] == "table":
        rows = events_table()["rows"]
        print(len(rows), "anunturi;", sum(1 for r in rows if r["btc"] >= 100), ">=100 BTC;", sum(1 for r in rows if r["btc"] < 0), "vanzari;",
              sum(1 for r in rows if r["src"] == "implicit"), "fara 8-K in aceeasi zi")
        from collections import Counter; print(Counter(r["off"] for r in rows))
        json.dump(rows, open(os.path.join(HERE, "evenimente_HI.json"), "w"), indent=0)
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HI.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHI.json"))
