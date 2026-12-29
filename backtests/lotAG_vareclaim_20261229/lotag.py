"""Lot AG: reclaim de Value Area cu tinta POC (regula 2 din transcrierile Jayson Casper, "regula de 80%" din market profile).
Profilul zilei D-1 (zi UTC, 24 de bare 1h, 50 de casute, volum uniform pe [low, high] - ca la lotul AF): POC + Value Area
= casutele din jurul POC-ului extinse spre vecinul cu volum mai mare pana la >= 70% din volum; VAL/VAH = marginile.
In ziua D: o bara 1h INCHIDE in afara VA (sub VAL sau peste VAH), apoi o bara ulterioara din aceeasi zi INCHIDE inapoi
in VA (reclaim) -> directia spre POC (de la VAL: long; de la VAH: short). Primul reclaim pe moneda pe zi.
Intrare la open-ul barei urmatoare. AG1: iesire la prima atingere a POC-ului (la pretul POC) sau dupa 24h la open.
AG2: aceeasi, dar cu stop la extremul atins in afara VA inainte de reclaim (iesire la stop daca e atins primul; daca o bara
atinge si stopul si POC-ul, se ia stopul). Costuri: comision 0,05%/parte + slippage pe benzi (evkit), funding real."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa
NB = 50


def profile(bars):
    lo = min(r[3] for r in bars); hi = max(r[2] for r in bars)
    if hi <= lo: return None
    w = (hi - lo) / NB; vol = [0.0] * NB
    for r in bars:
        a = min(NB - 1, int((r[3] - lo) / w)); b = min(NB - 1, int((r[2] - lo) / w))
        for k in range(a, b + 1): vol[k] += r[5] / (b - a + 1)
    tot = sum(vol)
    if tot <= 0: return None
    k = max(range(NB), key=lambda i: vol[i]); a = b = k; s = vol[k]
    while s < 0.7 * tot:
        up = vol[b + 1] if b + 1 < NB else -1; dn = vol[a - 1] if a > 0 else -1
        if up >= dn: b += 1; s += up
        else: a -= 1; s += dn
    return lo + (k + 0.5) * w, lo + a * w, lo + (b + 1) * w   # POC, VAL, VAH


def events(sym):
    c = Coin(sym); rows = c.rows
    if len(rows) < 24 * 40: return []
    byday = {}
    for i, r in enumerate(rows): byday.setdefault(r[0] // DAY, []).append(i)
    out = []
    for d, idx in byday.items():
        prev = byday.get(d - 1)
        if not prev or len(prev) != 24: continue
        pf = profile([rows[i] for i in prev])
        if not pf: continue
        poc, val, vah = pf
        side = None; ext = None
        for i in idx:
            r = rows[i]
            if side is None:
                if r[4] < val: side, ext = 1, r[3]
                elif r[4] > vah: side, ext = -1, r[2]
                continue
            ext = min(ext, r[3]) if side == 1 else max(ext, r[2])
            if val <= r[4] <= vah:
                e = trade(c, i, side, poc, ext)
                if e: out.append(e)
                break
    return out


def trade(c, i, d, poc, stop):
    rows = c.rows
    if i + 25 >= len(rows): return None
    e0 = rows[i + 1][0]; o0 = rows[i + 1][1]; liq = c.liq(e0)
    if liq is None or liq < MIN_LIQ or rows[i + 25][0] != e0 + 24 * H: return None
    if (poc - o0) * d <= 0 or (o0 - stop) * d <= 0: return None   # deja la/peste tinta sau sub stop la intrare
    x1 = x2 = None
    for j in range(i + 1, i + 25):
        b = rows[j]; hit_t = b[2] >= poc if d == 1 else b[3] <= poc; hit_s = b[3] <= stop if d == 1 else b[2] >= stop
        if x2 is None and hit_s: x2 = (stop, b[0] + H)
        if x2 is None and hit_t: x2 = (poc, b[0] + H)
        if x1 is None and hit_t: x1 = (poc, b[0] + H)
        if x1 and x2: break
    end = (rows[i + 25][1], e0 + 24 * H)
    x1 = x1 or end; x2 = x2 or end
    ev = {"symbol": c.sym, "t": rows[i][0], "e0": e0, "dir": d, "liq": liq, "cost": 2 * FEE + 2 * slip_for(liq)}
    for nm, (px, te) in (("1", x1), ("2", x2)):
        u = px / o0 - 1; f = c.fund_long(e0, te)
        ev["u" + nm], ev["f" + nm], ev["r" + nm] = u, f, d * (u + f)
    ev["hit_poc"] = x1[0] == poc
    return ev


if __name__ == "__main__":
    for s in universe("A")[:3]:
        ev = events(s); print(s, len(ev), sum(e["dir"] == 1 for e in ev))
