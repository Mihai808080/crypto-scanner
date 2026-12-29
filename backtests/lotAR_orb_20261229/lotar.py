"""Lot AR (2026-12-29): Opening Range Breakout 5m (Zarattini-Aziz, video Lewis Jackson trimis de Mihai) adaptat la crypto.
Regula: prima lumanare 5m dupa deschidere; directia = semnul inchiderii fata de deschiderea ei (doji = fara tranzactie);
intrare la open-ul barei 5m urmatoare; stop la capatul opus al primei lumanari; tinta = 10R (R = intrare - stop);
iesire la stop, la tinta sau la ora de inchidere a sesiunii; o tranzactie pe zi pe instrument; luni-vineri.
AR1: deschiderea US 09:30 ET (iesire 16:00 ET), altcoin-uri jumatatea A (fara BTC/ETH).
AR2: deschiderea US, BTC + ETH (analogul instrumentului unic din lucrare).
AR3: deschiderea europeana 08:00 Londra (iesire 16:30 Londra), altcoin-uri jumatatea A.
Descriptiv (fara vot): prima lumanare de 15m in loc de 5m.
Costuri: intrare taker 0,05% + slippage pe benzi; stop si iesirea la inchidere taker 0,05% + slippage; tinta = limita
maker 0,02%; funding real. Risc minim 0,15% din pret. Pe o bara care atinge si stopul si tinta se ia STOPUL.
Reguli: preinregistrare-lotAR.md."""
import gzip, json, os, random, sys
from datetime import datetime, timezone, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa

M5 = 300000
TGT = 10.0
MIN_RISK = 0.0015
MAKER = 0.0002
EXCL = {"BTCUSDT", "ETHUSDT"}
NNULL = 200


def _nth_sunday(y, m, k):
    d = datetime(y, m, 1, tzinfo=timezone.utc); d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=k - 1)


def _last_sunday(y, m):
    d = datetime(y, m + 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - 6) % 7)


def us_dst(d):
    a = _nth_sunday(d.year, 3, 2) + timedelta(hours=7); b = _nth_sunday(d.year, 11, 1) + timedelta(hours=6)
    return a <= d < b


def uk_dst(d):
    a = _last_sunday(d.year, 3) + timedelta(hours=1); b = _last_sunday(d.year, 10) + timedelta(hours=1)
    return a <= d < b


def session(day_ms, kind):
    """(t_open, t_exit) in ms UTC pentru ziua UTC data, sau None in weekend."""
    d = datetime.fromtimestamp(day_ms / 1000, timezone.utc)
    if d.weekday() >= 5: return None
    if kind == "US":
        o = d.replace(hour=13, minute=30) if us_dst(d.replace(hour=13)) else d.replace(hour=14, minute=30)
        x = o + timedelta(hours=6, minutes=30)
    else:
        o = d.replace(hour=7) if uk_dst(d.replace(hour=7)) else d.replace(hour=8)
        x = o + timedelta(hours=8, minutes=30)
    return int(o.timestamp() * 1000), int(x.timestamp() * 1000)


def load5(sym):
    p = os.path.join(data.CACHE, f"k5_{sym}.json.gz")
    if not os.path.exists(p): return None
    with gzip.open(p, "rt") as f: return json.load(f)


def trade(c, k5, idx, i, nfirst, d, t_exit, liq):
    """prima lumanare = barele i..i+nfirst-1; intrare la open-ul barei j=i+nfirst; directia d. dict sau None."""
    hi = max(k5[x][2] for x in range(i, i + nfirst)); lo = min(k5[x][3] for x in range(i, i + nfirst))
    j = i + nfirst; e = k5[j][1]; stop = lo if d == 1 else hi
    risk = d * (e - stop)
    if risk <= 0 or risk / e < MIN_RISK: return None
    tgt = e + d * TGT * risk; last = idx[t_exit - M5]
    px = kind = None
    for m in range(j, last + 1):
        o, h, l = k5[m][1], k5[m][2], k5[m][3]
        if m > j and ((o <= stop) if d == 1 else (o >= stop)): px, kind, mx = o, "stop", m; break
        if (l <= stop) if d == 1 else (h >= stop): px, kind, mx = stop, "stop", m; break
        if m > j and ((o >= tgt) if d == 1 else (o <= tgt)): px, kind, mx = o, "tinta", m; break
        if (h >= tgt) if d == 1 else (l <= tgt): px, kind, mx = tgt, "tinta", m; break
    if px is None: px, kind, mx = k5[last][4], "inchidere", last
    rp = risk / e; sl = slip_for(liq)
    cost = FEE + sl + (MAKER if kind == "tinta" else FEE + sl)
    gross = d * (px - e) / risk
    fund = d * c.fund_long(k5[j][0], k5[mx][0] + M5) / rp
    return {"gross": gross, "net": gross - cost / rp + fund, "cost_r": cost / rp, "fund_r": fund, "risk_pct": rp,
            "exit": kind, "net_pct": (gross - cost / rp + fund) * rp}


def events(sym, kind, nfirst=1, alts=True):
    if alts and sym in EXCL: return []
    k5 = load5(sym)
    if not k5: return []
    c = Coin(sym); idx = {r[0]: n for n, r in enumerate(k5)}
    days = sorted({r[0] // DAY for r in k5}); out = []
    for dk in days:
        s = session(dk * DAY, kind)
        if s is None: continue
        t0, tx = s
        if t0 >= END_MS or tx > END_MS: continue
        i = idx.get(t0); last = idx.get(tx - M5)
        if i is None or last is None or last - i != (tx - t0) // M5 - 1: continue  # bare lipsa in sesiune
        if k5[i + nfirst - 1][0] != t0 + (nfirst - 1) * M5: continue
        liq = c.liq(t0)
        if liq is None or liq < MIN_LIQ: continue
        o0 = k5[i][1]; c0 = k5[i + nfirst - 1][4]
        if c0 == o0: continue
        d = 1 if c0 > o0 else -1
        r = trade(c, k5, idx, i, nfirst, d, tx, liq)
        if r is None: continue
        opp = trade(c, k5, idx, i, nfirst, -d, tx, liq)
        r.update({"symbol": sym, "t": t0, "dir": d, "liq": liq, "opp_net": opp["net"] if opp else None,
                  "opp_gross": opp["gross"] if opp else None})
        out.append(r)
    return out


VARIANTS = {"AR1": ("US", 1, True), "AR2": ("US", 1, False), "AR3": ("EU", 1, True),
            "AR1_15m": ("US", 3, True), "AR2_15m": ("US", 3, False), "AR3_15m": ("EU", 3, True)}


def coin_all(sym):
    out = {}
    for nm, (kind, nf, alts) in VARIANTS.items():
        if alts and sym in EXCL: continue
        if not alts and sym not in EXCL: continue
        out[nm] = events(sym, kind, nf, alts)
    return out


def syms_all():
    return universe("A") + ["BTCUSDT", "ETHUSDT"]


def pool_all():
    from multiprocessing import Pool
    with Pool(4) as p: res = p.map(coin_all, syms_all(), chunksize=4)
    ev = {nm: [] for nm in VARIANTS}
    for r in res:
        for nm, v in r.items(): ev[nm] += v
    return ev
