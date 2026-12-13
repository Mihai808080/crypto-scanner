"""Trăsături pure pentru scannerul v2 (strat de features).

Toate funcțiile sunt pure și cauzale: valoarea la indicele i depinde doar de
barele <= i (sau, pentru niveluri, strict de barele < i). Proprietatea e
verificată în teste prin trunchiere: valorile pe seria completă la indicii
comuni trebuie să coincidă cu valorile pe seria trunchiată.

Barele sunt dict-uri {t, o, h, l, c, v, tb} cu t în ms epoch. `tb`
(taker-buy volume) poate fi None când sursa nu-l expune (MEXC) — în cazul
ăsta CVD-ul e marcat indisponibil, NU inventat (v1 punea tb=v/2, ceea ce
produce delta 0 și scoruri necomparabile între surse; vezi analiza I2).
"""

import math
from datetime import datetime, timezone

# Toleranța pentru clusterele equal highs/lows (0,08%) — aceeași ca sfp.TOL.
EQ_TOL = 0.0008


def ema(values, span):
    """EMA pe serie, semănată cu prima valoare (aceeași convenție ca v1).

    Întoarce o listă de aceeași lungime: out[i] depinde doar de values[:i+1].
    """
    if not values:
        return []
    k = 2 / (span + 1)
    out = []
    e = values[0]
    for v in values:
        e = v * k + e * (1 - k)
        out.append(e)
    return out


def _true_ranges(bars):
    tr = []
    for i, b in enumerate(bars):
        if i == 0:
            tr.append(b["h"] - b["l"])
        else:
            pc = bars[i - 1]["c"]
            tr.append(max(b["h"] - b["l"], abs(b["h"] - pc), abs(b["l"] - pc)))
    return tr


def atr(bars, period=14):
    """ATR Wilder, serie aliniată cu barele.

    Până la `period` bare: media simplă a TR-urilor de până acum (ca
    scanner.calc_atr); după: netezire Wilder (prev*(p-1)+TR)/p. Fiecare
    valoare depinde doar de trecut — testul de trunchiere trece.
    """
    if not bars:
        return []
    tr = _true_ranges(bars)
    out = [tr[0]]
    for i in range(1, len(tr)):
        if i < period:
            out.append((out[i - 1] * i + tr[i]) / (i + 1))
        else:
            out.append((out[i - 1] * (period - 1) + tr[i]) / period)
    return out


def adx(bars, period=14):
    """ADX Wilder, serie aliniată cu barele.

    Netezirea Wilder pe TR/+DM/-DM pornește cu suma primelor `period` bare;
    primul DX există la indicele period-1, primul ADX la 2*period-2 (media
    primelor `period` valori DX), apoi netezire Wilder. Înainte de primul
    ADX întoarcem 0.0 (nu umplem retroactiv cu valori viitoare, ca v1 —
    umplerea ar rupe invarianța la trunchiere).
    """
    n = len(bars)
    out = [0.0] * n
    if n < 2 * period - 1:
        return out
    tr = _true_ranges(bars)
    plus_dm = [0.0]
    minus_dm = [0.0]
    for i in range(1, n):
        up = bars[i]["h"] - bars[i - 1]["h"]
        down = bars[i - 1]["l"] - bars[i]["l"]
        plus_dm.append(up if (up > down and up > 0) else 0.0)
        minus_dm.append(down if (down > up and down > 0) else 0.0)

    def smooth(arr):
        # sm[period-1] = suma primelor period valori; apoi Wilder.
        sm = [0.0] * n
        sm[period - 1] = sum(arr[:period])
        for i in range(period, n):
            sm[i] = sm[i - 1] - sm[i - 1] / period + arr[i]
        return sm

    sm_tr, sm_plus, sm_minus = smooth(tr), smooth(plus_dm), smooth(minus_dm)
    dx = [0.0] * n
    for i in range(period - 1, n):
        if sm_tr[i] > 0:
            di_p = 100 * sm_plus[i] / sm_tr[i]
            di_m = 100 * sm_minus[i] / sm_tr[i]
            dx[i] = 100 * abs(di_p - di_m) / (di_p + di_m) if (di_p + di_m) else 0.0
    first = 2 * period - 2
    out[first] = sum(dx[period - 1:first + 1]) / period
    for i in range(first + 1, n):
        out[i] = (out[i - 1] * (period - 1) + dx[i]) / period
    return out


def cvd_series(bars):
    """CVD cumulat (delta = 2*tb - v) sau None dacă vreo bară n-are tb.

    Fără taker-buy real nu există CVD — întoarcem None ca stratul de
    măsurare să marcheze lipsa, nu să o ascundă sub o estimare.
    """
    cum = 0.0
    out = []
    for b in bars:
        tb = b.get("tb")
        if tb is None:
            return None
        cum += 2 * tb - b["v"]
        out.append(cum)
    return out


def confirmed_pivots(bars, k=3):
    """Pivoturi stricte j±k, doar cele confirmate (există bara j+k).

    Întoarce [{index, confirm_index, kind: 'high'|'low', price, t}].
    Un pivot devine cunoscut abia la bara de confirmare — folosirea lui
    înainte ar fi look-ahead (regula Trading-Lab, aceeași ca în v1).
    """
    out = []
    n = len(bars)
    for j in range(k, n - k):
        h = bars[j]["h"]
        if all(bars[m]["h"] < h for m in range(j - k, j + k + 1) if m != j):
            out.append({"index": j, "confirm_index": j + k, "kind": "high",
                        "price": h, "t": bars[j]["t"]})
        l = bars[j]["l"]
        if all(bars[m]["l"] > l for m in range(j - k, j + k + 1) if m != j):
            out.append({"index": j, "confirm_index": j + k, "kind": "low",
                        "price": l, "t": bars[j]["t"]})
    return out


def _utc(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)


def _day_key(ts_ms):
    return _utc(ts_ms).strftime("%Y-%m-%d")


def liquidity_levels(bars, i, round_step):
    """Niveluri de lichiditate la bara i, din trecut strict (bare < i).

    Ziua de referință e ziua UTC a barei i (timestamp-ul e cunoscut la
    deschiderea barei); prețurile vin doar din barele anterioare.
    Niveluri: PDH/PDL, high/low ziua curentă, equal highs/lows din
    pivoturi confirmate (toleranță 0,08%), numere rotunde sub/peste
    close-ul ultimei bare din trecut, range Asia (00–07 UTC azi) după
    ora 07. Fiecare nivel: {p, kind, side}.
    """
    if i <= 0 or i >= len(bars):
        return []
    ref = bars[i]
    past = bars[:i]
    out = []
    today = _day_key(ref["t"])
    prev_day = _day_key(ref["t"] - 86_400_000)

    ph = [b["h"] for b in past if _day_key(b["t"]) == prev_day]
    pl = [b["l"] for b in past if _day_key(b["t"]) == prev_day]
    if ph:
        out.append({"p": max(ph), "kind": "PDH", "side": "high"})
        out.append({"p": min(pl), "kind": "PDL", "side": "low"})

    dh = [b["h"] for b in past if _day_key(b["t"]) == today]
    dl = [b["l"] for b in past if _day_key(b["t"]) == today]
    if dh:
        out.append({"p": max(dh), "kind": "DAYH", "side": "high"})
        out.append({"p": min(dl), "kind": "DAYL", "side": "low"})

    # Numere rotunde imediat sub/peste ultimul close din trecut.
    last_close = past[-1]["c"]
    below = (last_close // round_step) * round_step
    out.append({"p": below, "kind": "RN", "side": "low"})
    out.append({"p": below + round_step, "kind": "RN", "side": "high"})

    if _utc(ref["t"]).hour >= 7:
        ah = [b["h"] for b in past if _day_key(b["t"]) == today and _utc(b["t"]).hour < 7]
        al = [b["l"] for b in past if _day_key(b["t"]) == today and _utc(b["t"]).hour < 7]
        if ah:
            out.append({"p": max(ah), "kind": "ASIAH", "side": "high"})
            out.append({"p": min(al), "kind": "ASIAL", "side": "low"})

    # Equal highs/lows: clustere de pivoturi confirmate în trecut.
    pivots = confirmed_pivots(past, k=3)

    def clusters(prices, side):
        prices = sorted(prices)
        a = 0
        while a < len(prices):
            grp = [prices[a]]
            b = a + 1
            while b < len(prices) and (prices[b] - prices[a]) / prices[a] <= EQ_TOL:
                grp.append(prices[b])
                b += 1
            if len(grp) >= 2:
                out.append({"p": sum(grp) / len(grp), "kind": "EQ", "side": side})
            a = b if len(grp) >= 2 else a + 1

    clusters([p["price"] for p in pivots if p["kind"] == "high"], "high")
    clusters([p["price"] for p in pivots if p["kind"] == "low"], "low")
    return out


def funding_percentile(history_rates, current):
    """Percentila (0–100) ratei curente în istoric: % din istoric <= curent.

    None dacă istoricul are <10 valori (percentila ar fi zgomot).
    Acceptă rate ca float sau dict-uri cu cheia 'r' (formatul sfp).
    """
    rates = []
    for x in history_rates or []:
        rates.append(float(x["r"]) if isinstance(x, dict) else float(x))
    if len(rates) < 10 or current is None:
        return None
    below = sum(1 for r in rates if r <= current)
    return 100.0 * below / len(rates)


def _pstdev(xs):
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))


def realized_vol_percentile(closes, window=100, short=20):
    """Percentila volatilității realizate curente față de istoric.

    Volatilitatea curentă = deviația standard (populație) a ultimelor
    `short` log-returnuri. Distribuția = volatilitățile rulante pe aceleași
    ferestre scurte, ultimele `window` valori (inclusiv curentul).
    Întoarce % din distribuție <= volatilitatea curentă, sau None dacă nu
    sunt destule închideri (>= short+2) ori prețuri nepozitive.
    """
    if not closes or len(closes) < short + 2 or any(c <= 0 for c in closes):
        return None
    rets = [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]
    vols = [_pstdev(rets[j - short + 1:j + 1]) for j in range(short - 1, len(rets))]
    if len(vols) < 2:
        return None
    dist = vols[-window:]
    cur = vols[-1]
    return 100.0 * sum(1 for v in dist if v <= cur) / len(dist)


def cost_r(spread_pct, fee_per_side, sl_pct):
    """Costul rotund (intrare+ieșire) în unități R: (2*fee + spread/2)/sl.

    spread_pct e spread-ul complet bid/ask ca fracțiune; pe un leg se
    plătește jumătate. None dacă sl_pct <= 0 (gardă: R nedefinit).
    """
    if sl_pct is None or sl_pct <= 0:
        return None
    return (2 * fee_per_side + spread_pct / 2) / sl_pct
