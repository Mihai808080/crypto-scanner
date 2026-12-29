"""Lot AH: divergenta de oscilator la extrem de lichiditate pe 4h (regulile 3/4 din transcrierile Jayson Casper; Market
Cipher B e proprietar -> PROXY DECLARAT: RSI(14) Wilder pe inchideri 4h). Bare 4h agregate din 1h complete (UTC 0/4/8/..).
Extrem de lichiditate: bara 4h i strapunge minimul (maximul) celor 30 de bare 4h anterioare (5 zile), fixat la bara k.
Divergenta regulata: la strapungerea minimului RSI[i] > RSI[k] (bullish -> long); la maxim RSI[i] < RSI[k] (bearish -> short).
AH1: doar strapungere + divergenta.  AH2: AH1 + inchiderea barei i revine dincolo de nivel (close > minimul vechi /
< maximul vechi) = respingere la nivel.  Intrare la open-ul barei 4h urmatoare, iesire fixa dupa 24h. Pauza: dupa un
eveniment, aceeasi moneda si directie nu mai da semnal 24h. Costuri/funding: evkit."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa
B4 = 4 * H; LB = 30


def bars4(rows):
    g = {}
    for r in rows:
        k = r[0] // B4 * B4
        if k not in g: g[k] = [k, r[1], r[2], r[3], r[4], 1]
        else:
            x = g[k]; x[2] = max(x[2], r[2]); x[3] = min(x[3], r[3]); x[4] = r[4]; x[5] += 1
    return [x for _, x in sorted(g.items()) if x[5] == 4]


def rsi(cl_, n=14):
    out = [None] * len(cl_); ag = al = 0.0
    for i in range(1, len(cl_)):
        ch = cl_[i] - cl_[i - 1]; g, l = max(ch, 0), max(-ch, 0)
        if i <= n:
            ag += g / n; al += l / n
            if i == n: out[i] = 100 - 100 / (1 + ag / al) if al > 0 else 100
        else:
            ag = (ag * (n - 1) + g) / n; al = (al * (n - 1) + l) / n
            out[i] = 100 - 100 / (1 + ag / al) if al > 0 else 100
    return out


def events(sym):
    c = Coin(sym)
    if len(c.rows) < 24 * 40: return []
    b = bars4(c.rows); R = rsi([x[4] for x in b]); out = []; last = {1: -1e18, -1: -1e18}
    for i in range(LB + 15, len(b) - 1):
        if b[i + 1][0] != b[i][0] + B4: continue
        lows = [x[3] for x in b[i - LB:i]]; highs = [x[2] for x in b[i - LB:i]]
        kl = i - LB + min(range(LB), key=lambda j: lows[j]); kh = i - LB + max(range(LB), key=lambda j: highs[j])
        for d, brk, k, lvl in ((1, b[i][3] < b[kl][3], kl, b[kl][3]), (-1, b[i][2] > b[kh][2], kh, b[kh][2])):
            if not brk or R[i] is None or R[k] is None: continue
            if not ((R[i] > R[k]) if d == 1 else (R[i] < R[k])): continue
            e0 = b[i + 1][0]
            if e0 - last[d] < 24 * H: continue
            rej = (b[i][4] > lvl) if d == 1 else (b[i][4] < lvl)
            e = c.event(b[i][0], e0, d, {"1": 24 * H}, rej=rej, rsi=R[i])
            if e: out.append(e); last[d] = e0
    return out


if __name__ == "__main__":
    for s in universe("A")[:3]:
        ev = events(s); print(s, len(ev), sum(e["rej"] for e in ev), sum(e["dir"] == 1 for e in ev))
