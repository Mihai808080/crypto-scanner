"""Clasificator de regim v2: trend / range / tranziție, din bare 4h.

Reguli transparente, nu ML opac (principiul 1 din redesign): fiecare
playbook declară regimurile permise, iar regimul se loghează pe semnal
pentru meta-analiză. Implicitul e tranziție (cautious default): fără
evidență de trend sau de range confirmat, playbook-urile de trend/range
nu rulează.
"""

import features

ADX_TREND = 25.0       # peste: trend confirmat (dacă și EMA confirmă)
ADX_RANGE = 20.0       # sub: candidat de range (dacă extremele sunt atinse)
RANGE_WINDOW = 100     # bare pentru extremele range-ului
TOUCH_TOL = 0.003      # 0,3% toleranță atingere extremă
VOL_TRANSITION = 80.0  # percentilă volatilitate peste care e tranziție
BREAKOUT_ATR = 0.5     # închidere dincolo de extremă cu >0,5×ATR = rupere


def classify_regime(bars4h):
    """Clasifică regimul din bare 4h închise.

    Întoarce {regime, adx, ema_slope, vol_pctile, range_high, range_low,
    touches}. Extremele range-ului și atingerile se calculează pe fereastra
    de 100 de bare dinaintea ultimei bare (ca ruperea să fie măsurabilă:
    închiderea curentă comparată cu extremele anterioare).

    Ordinea de precedență (documentată): trend confirmat (ADX>=25 + pantă
    EMA21 consistentă pe ultimele 5 bare + close de aceeași parte a EMA50)
    câștigă; altfel tranziție dacă volatilitatea > percentila 80 sau
    închiderea rupe extrema cu >0,5×ATR; altfel range dacă ADX<20 și
    ambele extreme au fost atinse de pivoturi confirmate (>=2 atingeri în
    total, cel puțin una pe fiecare parte); altfel tranziție (implicit).
    """
    closes = [b["c"] for b in bars4h]
    result = {"regime": "transition", "adx": 0.0, "ema_slope": 0.0,
              "vol_pctile": None, "range_high": None, "range_low": None,
              "touches": 0}
    if len(bars4h) < 60:
        # Prea puține bare pentru ADX/EMA50 fiabile — rămânem prudenți.
        if closes:
            result["range_high"] = max(b["h"] for b in bars4h)
            result["range_low"] = min(b["l"] for b in bars4h)
        return result

    adx_val = features.adx(bars4h)[-1]
    atr_val = features.atr(bars4h)[-1]
    ema21 = features.ema(closes, 21)
    ema50 = features.ema(closes, 50)
    diffs = [ema21[i] - ema21[i - 1] for i in range(len(ema21) - 5, len(ema21))]
    slope = ema21[-1] - ema21[-6]
    slope_up = all(d > 0 for d in diffs)
    slope_down = all(d < 0 for d in diffs)
    vol_pctile = features.realized_vol_percentile(closes, window=100)

    window = bars4h[-(RANGE_WINDOW + 1):-1]
    range_high = max(b["h"] for b in window)
    range_low = min(b["l"] for b in window)
    pivots = features.confirmed_pivots(window, k=3)
    touches_high = sum(1 for p in pivots if p["kind"] == "high"
                       and abs(p["price"] - range_high) / range_high <= TOUCH_TOL)
    touches_low = sum(1 for p in pivots if p["kind"] == "low"
                      and abs(p["price"] - range_low) / range_low <= TOUCH_TOL)
    touches = touches_high + touches_low

    result.update({"adx": adx_val, "ema_slope": slope,
                   "vol_pctile": vol_pctile, "range_high": range_high,
                   "range_low": range_low, "touches": touches})

    close = closes[-1]
    # 1) Trend confirmat.
    if adx_val >= ADX_TREND and slope_up and close > ema50[-1]:
        result["regime"] = "trend_up"
        return result
    if adx_val >= ADX_TREND and slope_down and close < ema50[-1]:
        result["regime"] = "trend_down"
        return result
    # 2) Tranziție: volatilitate extremă sau rupere de range.
    breakout = (close > range_high + BREAKOUT_ATR * atr_val
                or close < range_low - BREAKOUT_ATR * atr_val)
    if (vol_pctile is not None and vol_pctile > VOL_TRANSITION) or breakout:
        result["regime"] = "transition"
        return result
    # 3) Range confirmat.
    if adx_val < ADX_RANGE and touches >= 2 and touches_high >= 1 and touches_low >= 1:
        result["regime"] = "range"
        return result
    # 4) Implicit prudent.
    result["regime"] = "transition"
    return result
