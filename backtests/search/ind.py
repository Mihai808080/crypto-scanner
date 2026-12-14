"""Indicatori cauzali pentru harness-ul SEARCH. Doar stdlib.

Convenție: fiecare funcție întoarce o listă aliniată cu seria de intrare, iar valoarea de la
indicele i depinde DOAR de datele de la indici <= i (verificat prin trunchiere în teste).
Unde nu există destule date, valoarea e None (nu se umple retroactiv).
"""

import bisect


def sma(vals, n):
    out = [None] * len(vals)
    s = 0.0
    for i, v in enumerate(vals):
        s += v
        if i >= n:
            s -= vals[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def rolling_std(vals, n):
    """Abatere standard populațională pe fereastra [i-n+1, i] (calcul direct, stabil numeric)."""
    out = [None] * len(vals)
    for i in range(n - 1, len(vals)):
        w = vals[i - n + 1:i + 1]
        m = sum(w) / n
        out[i] = (sum((x - m) ** 2 for x in w) / n) ** 0.5
    return out


def rolling_max_prev(vals, n):
    """max(vals[i-n .. i-1]) — fereastra exclude bara curentă; None dacă i < n."""
    out = [None] * len(vals)
    for i in range(n, len(vals)):
        out[i] = max(vals[i - n:i])
    return out


def rolling_min_prev(vals, n):
    out = [None] * len(vals)
    for i in range(n, len(vals)):
        out[i] = min(vals[i - n:i])
    return out


def rsi_wilder(closes, n=14):
    """RSI Wilder; primul RSI la indicele n (medie simplă pe primele n variații), apoi netezire Wilder."""
    out = [None] * len(closes)
    if len(closes) <= n:
        return out
    gains = losses = 0.0
    for i in range(1, n + 1):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0.0)
        losses += max(-d, 0.0)
    ag, al = gains / n, losses / n
    out[n] = 100.0 if al == 0 else 100.0 - 100.0 / (1 + ag / al)
    for i in range(n + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        ag = (ag * (n - 1) + max(d, 0.0)) / n
        al = (al * (n - 1) + max(-d, 0.0)) / n
        out[i] = 100.0 if al == 0 else 100.0 - 100.0 / (1 + ag / al)
    return out


def trailing_rank(vals, win, count_le=True):
    """Rangul percentilic (0–100) al lui vals[i] în fereastra [i-win+1, i] (include valoarea curentă):
    % din valorile ferestrei <= vals[i]. None dacă i < win-1 sau valoarea e None.
    Fereastră sortată menținută cu bisect — O(n log win)."""
    out = [None] * len(vals)
    srt, q = [], []
    for i, v in enumerate(vals):
        if v is None:
            srt, q = [], []  # serie întreruptă: reset (nu se folosește niciodată viitorul)
            continue
        bisect.insort(srt, v)
        q.append(v)
        if len(q) > win:
            old = q.pop(0)
            del srt[bisect.bisect_left(srt, old)]
        if len(q) == win:
            out[i] = 100.0 * bisect.bisect_right(srt, v) / win
    return out


def vwap_daily(bars):
    """VWAP ancorat la ziua UTC (preț tipic (h+l+c)/3 × volum). Întoarce (vwap, bare_în_zi);
    ziua UTC = t // 86_400_000. Volum zero → preț tipic (fără diviziune la zero)."""
    day_ms = 86_400_000
    vw, nin = [], []
    cur_day, pv, vv, cnt = None, 0.0, 0.0, 0
    for b in bars:
        d = b["t"] // day_ms
        if d != cur_day:
            cur_day, pv, vv, cnt = d, 0.0, 0.0, 0
        tp = (b["h"] + b["l"] + b["c"]) / 3
        pv += tp * b["v"]
        vv += b["v"]
        cnt += 1
        vw.append(pv / vv if vv > 0 else tp)
        nin.append(cnt)
    return vw, nin
