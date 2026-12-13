"""Detector PB4 (breakout din compresie de volatilitate 4h) — cauzal, doar bare închise.

Regulile sunt cele din docs/briefs/PB4-backtest.md §3. Interpretările alese
acolo unde brief-ul lasă loc (scrise înainte de rezultate):

- Contextul 4h la bara M15 i = ultima bară 4h ÎNCHISĂ înainte de deschiderea
  barei i (t4 + 4h <= t15) — `backtests.pb3.signals.h4_index`, ca în PB2/PB3.
- Percentila ATR = % din ultimele 180 de valori ATR(14,4h) (inclusiv cea
  curentă) care sunt <= valoarea curentă. Definită doar când există 180 de
  valori (altfel None ⇒ fără compresie). „Compresie” = percentila <= prag
  (20; 10 în varianta (b)); „susținută” = adevărată la fiecare dintre ultimele
  6 bare 4h închise; „activă” = susținută ȘI ADX(14,4h) < 25.
- Cutia = max(high)/min(low) pe ultimele 12 bare 4h închise (inclusiv ultima
  închisă la momentul barei M15); se recalculează la fiecare bară 4h nouă și
  se îngheață în evenimentul de breakout (high/low/mijloc rămân în eveniment).
- Breakout = close M15 > high_cutie + 0,1×ATR(14,M15) (long) sau
  < low_cutie − 0,1×ATR(14,M15) (short), cât timp compresia e activă.
  Breakout-ul e un eveniment de PREȚ; volumul și CVD sunt porți aplicate în
  `sim` (un breakout fără confirmări se loghează suprimat și consumă
  episodul, conform regulii de armare din brief).
- Episod de compresie = interval în care condiția „susținută” e adevărată, de
  la prima bară M15 de după a 6-a bară 4h consecutivă în compresie, până la
  prima bară 4h închisă cu percentila > prag (resetare). Cât timp ADX >= 25
  episodul rămâne deschis dar nu produce breakout-uri (nu e „activ”); doar
  percentila > prag îl resetează (interpretare: brief-ul definește resetarea
  numai prin percentilă).
- Armare: un singur breakout (tranzacționat sau suprimat) per episod per
  simbol; următorul episod cere resetare + formare nouă (≥6 bare 4h).
- Mediana de volum = mediana volumelor celor 48 de bare M15 DINAINTEA barei
  curente (excluse bara curentă). Delta CVD = Σ(2·tb − v) pe ultimele 12 bare
  M15, inclusiv bara de breakout; None dacă vreo bară n-are tb (⇒ `cvd_missing`).
- Un breakout cu <48 de bare M15 de istoric (volum) sau <12 (CVD) are
  vol_ratio/cvd_delta None; apare doar în încălzire, nu în perioada evaluată.

Toată starea merge doar înainte în timp: evenimentele poartă indicele barei
la care devin cunoscute (`i`), deci seria trunchiată dă aceleași evenimente
pentru i <= T-1 (verificat în teste, inclusiv percentila și mediana).
"""

from statistics import median

import features
from backtests.pb3.signals import H4_MS, cvd_delta, h4_index  # noqa: F401

ATR_PERIOD = 14
PCT_WINDOW = 180
PCT_THR = 20.0
SUSTAIN_BARS = 6
ADX_MAX = 25.0
BOX_BARS = 12
BREAKOUT_ATR = 0.1
VOL_WINDOW = 48
VOL_MULT = 1.5
CVD_WINDOW = 12


def atr_percentile(atr_vals, window=PCT_WINDOW):
    """Percentila cauzală a ATR: out[i] = 100·#{j în (i-window, i]: atr[j] <= atr[i]} / window.

    None pentru i < window-1 (distribuție incompletă). out[i] depinde doar de
    atr_vals[:i+1].
    """
    out = [None] * len(atr_vals)
    for i in range(window - 1, len(atr_vals)):
        cur = atr_vals[i]
        out[i] = 100.0 * sum(1 for x in atr_vals[i - window + 1:i + 1] if x <= cur) / window
    return out


def compression_context(bars4h, thr=PCT_THR):
    """Per bară 4h {pct, reset, sustained, active, adx, hi, lo, mid, atr, t_close}, cunoscute după închiderea ei."""
    atr4 = features.atr(bars4h, ATR_PERIOD)
    adx4 = features.adx(bars4h, ATR_PERIOD)
    pct = atr_percentile(atr4)
    low = [p is not None and p <= thr for p in pct]
    out = []
    for i, b in enumerate(bars4h):
        sustained = i >= SUSTAIN_BARS - 1 and all(low[i - SUSTAIN_BARS + 1:i + 1])
        box = bars4h[i - BOX_BARS + 1:i + 1] if i >= BOX_BARS - 1 else None
        hi = max(x["h"] for x in box) if box else None
        lo = min(x["l"] for x in box) if box else None
        out.append({"pct": pct[i], "reset": pct[i] is not None and pct[i] > thr,
                    "sustained": sustained, "active": bool(sustained and box and adx4[i] < ADX_MAX),
                    "adx": adx4[i], "hi": hi, "lo": lo,
                    "mid": (hi + lo) / 2 if box else None, "atr": atr4[i], "t_close": b["t"] + H4_MS})
    return out


def volume_ratio(bars, i, window=VOL_WINDOW):
    """(volum_i / mediana celor `window` bare dinainte, mediana) sau (None, None). Excluse bara curentă."""
    if i < window:
        return None, None
    med = median(b["v"] for b in bars[i - window:i])
    return (bars[i]["v"] / med if med > 0 else None), med


def detect(bars, k15, ctx, atr15):
    """Breakout-uri brute din compresie + episoadele, indiferent de porțile de volum/CVD.

    Întoarce (events, episodes). Event: {i, t, dir, side, hi, lo, mid, atr4, atr15, close, adx4, pct4,
    vol_ratio, vol_med, cvd_delta, ep_t_start}. Episod: {i_start, t_start, t_end (None = deschis),
    fired}. Un singur eveniment per episod.
    """
    events, episodes = [], []
    ep, last_k = None, -2
    for i, b in enumerate(bars):
        k = k15[i]
        if k < 0:
            continue
        c = ctx[k]
        if k != last_k:
            last_k = k
            if c["reset"] and ep is not None:  # percentila > prag la o bară 4h închisă: episodul se încheie
                ep["t_end"] = c["t_close"]
                ep = None
        if c["sustained"] and ep is None:
            ep = {"i_start": i, "t_start": b["t"], "t_end": None, "fired": False}
            episodes.append(ep)
        if ep is None or ep["fired"] or not c["active"]:
            continue
        a = atr15[i]
        if b["c"] > c["hi"] + BREAKOUT_ATR * a:
            d = 1
        elif b["c"] < c["lo"] - BREAKOUT_ATR * a:
            d = -1
        else:
            continue
        ep["fired"] = True
        vr, vm = volume_ratio(bars, i)
        events.append({"i": i, "t": b["t"], "dir": d, "side": "up" if d == 1 else "down",
                       "hi": c["hi"], "lo": c["lo"], "mid": c["mid"], "atr4": c["atr"], "atr15": a,
                       "close": b["c"], "adx4": c["adx"], "pct4": c["pct"], "vol_ratio": vr, "vol_med": vm,
                       "cvd_delta": cvd_delta(bars, i, CVD_WINDOW), "ep_t_start": ep["t_start"]})
    return events, episodes
