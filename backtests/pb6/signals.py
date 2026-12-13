"""Detector PB6 (breakout Donchian 4h + filtru EMA200) — cauzal, doar bare închise.

Regulile sunt cele din docs/briefs/PB6-backtest.md §3. Interpretări alese acolo
unde brief-ul lasă loc (scrise înainte de rezultate):

- Canalul de intrare la bara i = [min low, max high] pe barele închise
  i−N … i−1 (bara curentă nu intră). Canalul de ieșire: aceeași definiție cu M.
  Canalele se calculează pe high/low (nu pe close).
- Semnal long: close_i > max(high[i−N..i−1]); short: close_i < min(low[i−N..i−1]).
  Egalitatea nu e breakout (comparație strictă).
- EMA200 = `features.ema(closes, 200)`, semănată cu prima valoare (convenția v1),
  cauzală (out[i] depinde doar de closes[:i+1]). Încălzirea e de ≥100 de zile
  (≈600 bare 4h), deci ponderea semințel e ~0,25% la începutul perioadei evaluate;
  oricum, bare cu i < MIN_BARS (indicatori incompleți) nu produc semnale.
- ATR = `features.atr(bars, 14)` (Wilder, cauzal), valoarea de la bara de semnal.

Toate funcțiile sunt pure; valoarea la indicele i depinde doar de barele <= i
(verificat în teste prin trunchiere).
"""

import features

H4_MS = 4 * 3600 * 1000
EMA_SPAN = 200
ATR_PERIOD = 14
MIN_BARS = 220  # sub acest indice EMA200/canalele nu sunt considerate valide


def channel_hi(bars, i, n):
    """max(high) pe barele i−n … i−1 (None dacă nu sunt n bare anterioare)."""
    if i < n:
        return None
    return max(b["h"] for b in bars[i - n:i])


def channel_lo(bars, i, n):
    """min(low) pe barele i−n … i−1 (None dacă nu sunt n bare anterioare)."""
    if i < n:
        return None
    return min(b["l"] for b in bars[i - n:i])


def indicators(bars):
    """(ema200, atr14) aliniate cu barele — cauzale."""
    return features.ema([b["c"] for b in bars], EMA_SPAN), features.atr(bars, ATR_PERIOD)


def detect(bars, n_entry, ema200, atr14):
    """Semnale brute de breakout (fără stare de poziție, fără filtru).

    Event: {i, t, dir, side, close, ch_hi, ch_lo, ema, atr, ema_ok}. `ema_ok` = filtrul de
    trend e satisfăcut (long: close > EMA200; short: close < EMA200); aplicarea lui e
    decizia variantei (în sim), nu a detectorului.
    """
    events = []
    for i, b in enumerate(bars):
        if i < max(n_entry, MIN_BARS):
            continue
        hi, lo = channel_hi(bars, i, n_entry), channel_lo(bars, i, n_entry)
        c = b["c"]
        if c > hi:
            d = 1
        elif c < lo:
            d = -1
        else:
            continue
        events.append({"i": i, "t": b["t"], "dir": d, "side": "up" if d == 1 else "down", "close": c,
                       "ch_hi": hi, "ch_lo": lo, "ema": ema200[i], "atr": atr14[i],
                       "ema_ok": (c > ema200[i]) if d == 1 else (c < ema200[i])})
    return events


def exit_signal(bars, j, d, n_exit):
    """Închiderea barei j dincolo de canalul invers de n_exit bare (long: sub min; short: peste max)."""
    if d == 1:
        lo = channel_lo(bars, j, n_exit)
        return lo is not None and bars[j]["c"] < lo
    hi = channel_hi(bars, j, n_exit)
    return hi is not None and bars[j]["c"] > hi
