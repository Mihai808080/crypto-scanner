"""Indicatori cauzali pentru harness-ul SEARCH (doar stdlib).

Fiecare funcție întoarce o listă aliniată cu seria de intrare; valoarea de la
indicele i depinde DOAR de datele <= i (verificat în teste prin trunchiere).
Acolo unde indicatorul nu e încă definit, valoarea e None (strategiile nu emit
semnale cât timp un indicator necesar e None).
"""

import math

import features

DAY_MS = 86_400_000
HOUR_MS = 3_600_000


def sma(values, n):
    out, s = [], 0.0
    for i, v in enumerate(values):
        s += v
        if i >= n:
            s -= values[i - n]
        out.append(s / n if i >= n - 1 else None)
    return out


def ema(values, span):
    return features.ema(values, span)


def atr(bars, period=14):
    return features.atr(bars, period)


def rsi(closes, n):
    """RSI Wilder: medii simple pe primele n variații, apoi netezire Wilder."""
    out = [None] * len(closes)
    if len(closes) <= n:
        return out
    gains = losses = 0.0
    for i in range(1, n + 1):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0.0)
        losses += max(-d, 0.0)
    ag, al = gains / n, losses / n
    out[n] = _rsi_val(ag, al)
    for i in range(n + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        ag = (ag * (n - 1) + max(d, 0.0)) / n
        al = (al * (n - 1) + max(-d, 0.0)) / n
        out[i] = _rsi_val(ag, al)
    return out


def _rsi_val(ag, al):
    if al == 0:
        return 100.0 if ag > 0 else 50.0
    return 100.0 - 100.0 / (1.0 + ag / al)


def adx_di(bars, period=14):
    """(ADX, +DI, −DI) Wilder; aceeași netezire ca `features.adx` (ADX identic, verificat în test).

    Înainte de primul ADX valorile sunt 0.0 (nu se umple retroactiv).
    """
    n = len(bars)
    adx = [0.0] * n
    dip = [0.0] * n
    dim = [0.0] * n
    if n < 2 * period - 1:
        return adx, dip, dim
    tr = features._true_ranges(bars)
    pdm, mdm = [0.0], [0.0]
    for i in range(1, n):
        up = bars[i]["h"] - bars[i - 1]["h"]
        down = bars[i - 1]["l"] - bars[i]["l"]
        pdm.append(up if (up > down and up > 0) else 0.0)
        mdm.append(down if (down > up and down > 0) else 0.0)

    def smooth(arr):
        sm = [0.0] * n
        sm[period - 1] = sum(arr[:period])
        for i in range(period, n):
            sm[i] = sm[i - 1] - sm[i - 1] / period + arr[i]
        return sm

    st, sp, sm_ = smooth(tr), smooth(pdm), smooth(mdm)
    dx = [0.0] * n
    for i in range(period - 1, n):
        if st[i] > 0:
            dip[i] = 100 * sp[i] / st[i]
            dim[i] = 100 * sm_[i] / st[i]
            s = dip[i] + dim[i]
            dx[i] = 100 * abs(dip[i] - dim[i]) / s if s else 0.0
    first = 2 * period - 2
    adx[first] = sum(dx[period - 1:first + 1]) / period
    for i in range(first + 1, n):
        adx[i] = (adx[i - 1] * (period - 1) + dx[i]) / period
    return adx, dip, dim


def bollinger(closes, n=20, k=2.0):
    """(mid, lower, upper); deviația standard populațională (ddof=0), ca TA-Lib."""
    mid, lo, up = [], [], []
    for i in range(len(closes)):
        if i < n - 1:
            mid.append(None); lo.append(None); up.append(None)
            continue
        w = closes[i - n + 1:i + 1]
        m = sum(w) / n
        sd = math.sqrt(sum((x - m) ** 2 for x in w) / n)
        mid.append(m); lo.append(m - k * sd); up.append(m + k * sd)
    return mid, lo, up


def supertrend(bars, period=10, mult=3.0):
    """(linie, direcție) — direcție 1 = uptrend (linia = bandă inferioară), -1 = downtrend.

    Benzile finale se ratează (nu se retrag împotriva trendului); flip când închiderea
    trece de banda finală a trendului curent. Recursie cauzală; ATR Wilder (features.atr).
    """
    n = len(bars)
    a = features.atr(bars, period)
    line, dr = [None] * n, [0] * n
    fu = fl = None
    d = 1
    for i in range(n):
        if i < period:
            continue
        hl2 = (bars[i]["h"] + bars[i]["l"]) / 2
        bu, bl = hl2 + mult * a[i], hl2 - mult * a[i]
        if fu is None:
            fu, fl = bu, bl
        else:
            pc = bars[i - 1]["c"]
            fu = bu if (bu < fu or pc > fu) else fu
            fl = bl if (bl > fl or pc < fl) else fl
        c = bars[i]["c"]
        if d == -1 and c > fu:
            d = 1
        elif d == 1 and c < fl:
            d = -1
        dr[i] = d
        line[i] = fl if d == 1 else fu
    return line, dr


def psar(bars, af0=0.02, step=0.02, afmax=0.2):
    """(sar, direcție) Parabolic SAR Wilder; direcția 1 = long (SAR sub preț). Recursie cauzală."""
    n = len(bars)
    sar, dr = [None] * n, [0] * n
    if n < 2:
        return sar, dr
    up = bars[1]["c"] >= bars[0]["c"]
    ep = bars[1]["h"] if up else bars[1]["l"]
    s = bars[0]["l"] if up else bars[0]["h"]
    af = af0
    sar[1], dr[1] = s, (1 if up else -1)
    for i in range(2, n):
        s = s + af * (ep - s)
        if up:
            s = min(s, bars[i - 1]["l"], bars[i - 2]["l"])
            if bars[i]["l"] < s:      # flip în jos
                up, s, ep, af = False, ep, bars[i]["l"], af0
            elif bars[i]["h"] > ep:
                ep, af = bars[i]["h"], min(af + step, afmax)
        else:
            s = max(s, bars[i - 1]["h"], bars[i - 2]["h"])
            if bars[i]["h"] > s:      # flip în sus
                up, s, ep, af = True, ep, bars[i]["h"], af0
            elif bars[i]["l"] < ep:
                ep, af = bars[i]["l"], min(af + step, afmax)
        sar[i], dr[i] = s, (1 if up else -1)
    return sar, dr


def heikin_ashi(bars):
    """(ha_open, ha_close) — ha_open[0] = (o+c)/2, apoi (ha_open+ha_close)/2 al barei anterioare."""
    hao, hac = [], []
    for i, b in enumerate(bars):
        c = (b["o"] + b["h"] + b["l"] + b["c"]) / 4
        o = (b["o"] + b["c"]) / 2 if i == 0 else (hao[-1] + hac[-1]) / 2
        hao.append(o); hac.append(c)
    return hao, hac


def day_vwap(bars):
    """VWAP ancorat la începutul zilei UTC (preț tipic (h+l+c)/3 × volum), cumulat până la bara i inclusiv."""
    out, day, pv, vv = [], None, 0.0, 0.0
    for b in bars:
        d = b["t"] // DAY_MS
        if d != day:
            day, pv, vv = d, 0.0, 0.0
        pv += (b["h"] + b["l"] + b["c"]) / 3 * b["v"]
        vv += b["v"]
        out.append(pv / vv if vv > 0 else None)
    return out


def crossed_above(a, b, i):
    """a[i-1] <= b[i-1] și a[i] > b[i] (valori None -> False)."""
    if i < 1 or None in (a[i], b[i], a[i - 1], b[i - 1]):
        return False
    return a[i - 1] <= b[i - 1] and a[i] > b[i]


def crossed_below(a, b, i):
    if i < 1 or None in (a[i], b[i], a[i - 1], b[i - 1]):
        return False
    return a[i - 1] >= b[i - 1] and a[i] < b[i]
