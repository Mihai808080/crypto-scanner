"""Lot AF: Naked Point of Control (tema din cursul Jayson Casper, playlist trimis de Mihai). Perpetue Binance, jumatatea A.
POC zilnic (zi UTC) aproximat din bare 1h: intervalul [min, max] al zilei in 50 de casute, volumul fiecarei bare impartit
uniform pe casutele acoperite de [low, high]; POC = mijlocul casutei cu volum maxim. Un POC e "naked" din ziua urmatoare
pana la prima bara 1h care il atinge (low <= POC <= high); se urmaresc POC-uri de cel mult 30 de zile.
AF1 REACTIE: la prima atingere, directia = contra venirii (bara a deschis peste POC -> long, sub -> short); intrare la
    open-ul barei urmatoare, iesire dupa 24h.
AF2 MAGNET: prima bara 1h (dupa ziua POC-ului, inca neatins) care inchide la <= 1% de POC fara sa-l atinga; directia =
    spre POC; intrare la open-ul barei urmatoare, iesire dupa 24h (fix).
AF3 REACTIE WEEKLY: ca AF1, dar POC-ul saptamanii (luni 00:00 UTC, 168 de bare 1h), naked din saptamana urmatoare,
    urmarit cel mult 12 saptamani.
Cel mult un eveniment AF1 si unul AF2 pe moneda pe bara (cel mai recent POC). Costuri/funding: evkit. Reguli:
preinregistrare-lotAF.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa

NB = 50; MAXAGE = 30; NEAR = 0.01


def poc(bars):
    lo = min(r[3] for r in bars); hi = max(r[2] for r in bars)
    if hi <= lo: return None
    w = (hi - lo) / NB; vol = [0.0] * NB
    for r in bars:
        a = min(NB - 1, int((r[3] - lo) / w)); b = min(NB - 1, int((r[2] - lo) / w))
        for k in range(a, b + 1): vol[k] += r[5] / (b - a + 1)
    k = max(range(NB), key=lambda i: vol[i])
    return lo + (k + 0.5) * w


def events(sym):
    c = Coin(sym); rows = c.rows
    if len(rows) < 24 * 40: return []
    byday = {}
    for r in rows: byday.setdefault(r[0] // DAY, []).append(r)
    pocs = {d: poc(b) for d, b in byday.items() if len(b) == 24}
    naked = []  # [day, poc, near_done]
    out = []
    cur = None
    for r in rows:
        d = r[0] // DAY
        if d != cur:
            if cur is not None and pocs.get(cur): naked.append([cur, pocs[cur], False])
            naked = [x for x in naked if d - x[0] <= MAXAGE]; cur = d
        o, h, l, cl_ = r[1], r[2], r[3], r[4]
        touched = [x for x in naked if l <= x[1] <= h]
        if touched:
            x = max(touched, key=lambda z: z[0])
            dr = 1 if o > x[1] else -1
            e = c.event(r[0], r[0] + H, dr, {"1": 24 * H}, kind="AF1", poc_day=x[0])
            if e: out.append(e)
            naked = [z for z in naked if z not in touched]
        cand = [x for x in naked if not x[2] and abs(cl_ / x[1] - 1) <= NEAR]
        if cand:
            x = max(cand, key=lambda z: z[0])
            for z in cand: z[2] = True
            e = c.event(r[0], r[0] + H, 1 if x[1] > cl_ else -1, {"2": 24 * H}, kind="AF2", poc_day=x[0])
            if e: out.append(e)
    out += weekly(c)
    return out


WK = 7 * DAY; MONDAY0 = 4 * DAY  # 1970-01-01 a fost joi: saptamanile incep la t % WK == 4 zile


def weekly(c):
    rows = c.rows; bw = {}
    for r in rows: bw.setdefault((r[0] - MONDAY0) // WK, []).append(r)
    pocs = {w: poc(b) for w, b in bw.items() if len(b) == 168}
    naked = []; out = []; cur = None
    for r in rows:
        w = (r[0] - MONDAY0) // WK
        if w != cur:
            if cur is not None and pocs.get(cur): naked.append([cur, pocs[cur]])
            naked = [x for x in naked if w - x[0] <= 12]; cur = w
        touched = [x for x in naked if r[3] <= x[1] <= r[2]]
        if touched:
            x = max(touched, key=lambda z: z[0])
            e = c.event(r[0], r[0] + H, 1 if r[1] > x[1] else -1, {"3": 24 * H}, kind="AF3", poc_day=(x[0] * WK + MONDAY0) // DAY)
            if e: out.append(e)
            naked = [z for z in naked if z not in touched]
    return out


if __name__ == "__main__":
    for s in universe("A")[:3]:
        ev = events(s); print(s, sum(e["kind"] == "AF1" for e in ev), sum(e["kind"] == "AF2" for e in ev), sum(e["kind"] == "AF3" for e in ev))
