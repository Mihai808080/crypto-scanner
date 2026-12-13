"""Detector PB3 (range mean-reversion cu sweep) — cauzal, doar bare închise.

Regulile sunt cele din docs/briefs/PB3-backtest.md §3. Interpretările alese
acolo unde brief-ul lasă loc (scrise înainte de rezultate):

- Contextul 4h la bara M15 i = ultima bară 4h ÎNCHISĂ înainte de deschiderea
  barei i (t4 + 4h <= t15), ca în PB2. Regimul, granițele și ATR(14,4h) se
  citesc de acolo.
- Granița superioară/inferioară = ultimul pivot 4h (k=3) confirmat la acel
  moment (confirm_index <= bara 4h curentă). Range valid doar dacă
  1,5×ATR4h <= înălțime <= 6×ATR4h și sup > inf.
- Un setup se „îngheață” la bara de sweep: granițele, înălțimea și regimul
  de la acea bară se folosesc până la reclaim/expirare/ieșire din trade.
- Sweep: high > sup×1,0005 (sau low < inf×0,9995) într-un regim `range`.
  Fereastra de reclaim = bara de sweep + următoarele 2 bare M15. În
  fereastră: close > graniță×1,0005 (sus) ⇒ `breakout`; close < graniță ⇒
  reclaim (semnal); altfel, la a 3-a bară ⇒ `no_reclaim`.
- „Armare”: după `breakout`/`no_reclaim` partea respectivă nu mai poate
  începe un setup nou până când o bară M15 închide în interiorul range-ului
  (altfel o mișcare susținută dincolo de graniță ar genera un sweep pe
  fiecare bară). După reclaim partea rămâne armată (închiderea e interior).
- Sweep într-un range invalid (graniță existentă, dar înălțime în afara
  benzii ATR) se loghează cu motivul `range_invalid` și nu se urmărește.
- Extremul sweep-ului = max(high) / min(low) de la prima bară de sweep până
  la bara de reclaim inclusiv.
- Varianta (b): o graniță contează doar dacă ultimul pivot are în istoric
  (ultimii 40 de pivoturi confirmate de aceeași parte) un alt pivot în
  toleranța 0,1×ATR4h — echivalentul „≥2 atingeri”.

Toată starea merge doar înainte în timp; evenimentele poartă indicele barei
la care devin cunoscute (`i`), deci seria trunchiată dă aceleași evenimente
pentru i <= T-1 (verificat în teste).
"""

from collections import defaultdict

import features

K_PIVOT = 3
SWEEP_PCT = 0.0005
RECLAIM_WIN = 2          # bare după bara de sweep
RANGE_ATR_MIN = 1.5
RANGE_ATR_MAX = 6.0
EQ_ATR = 0.1
PIV_HISTORY = 40
H4_MS = 4 * 3600 * 1000


def h4_index(bars15, bars4h):
    """Indicele ultimei bare 4h închise înainte de fiecare bară M15 (−1 dacă nu există)."""
    out, k = [], -1
    for b in bars15:
        while k + 1 < len(bars4h) and bars4h[k + 1]["t"] + H4_MS <= b["t"]:
            k += 1
        out.append(k)
    return out


def _touch_ok(piv, price, tol):
    """Există un alt pivot în istoric în toleranța `tol` față de `price`?"""
    return any(abs(q - price) <= tol for q in piv)


def range_context(bars4h, reg4, k=K_PIVOT, two_touch=False):
    """Per bară 4h: {regime, upper, lower, atr, valid} cunoscute după închiderea ei."""
    atr4 = features.atr(bars4h, 14)
    by_conf = defaultdict(list)
    for p in features.confirmed_pivots(bars4h, k):
        by_conf[p["confirm_index"]].append(p)
    highs, lows, out = [], [], []
    for i in range(len(bars4h)):
        for p in by_conf.get(i, ()):
            (highs if p["kind"] == "high" else lows).append(p["price"])
        tol = EQ_ATR * atr4[i]

        def pick(prices):
            if not prices:
                return None
            if not two_touch:
                return prices[-1]
            for j in range(len(prices) - 1, max(-1, len(prices) - 1 - PIV_HISTORY), -1):
                if _touch_ok(prices[max(0, j - PIV_HISTORY):j], prices[j], tol):
                    return prices[j]
            return None

        up, lo = pick(highs), pick(lows)
        valid = (up is not None and lo is not None and up > lo
                 and RANGE_ATR_MIN * atr4[i] <= up - lo <= RANGE_ATR_MAX * atr4[i])
        out.append({"regime": reg4[i], "upper": up, "lower": lo, "atr": atr4[i], "valid": valid})
    return out


def cvd_delta(bars, i, window):
    """Delta CVD pe ultimele `window` bare (<= i) sau None dacă lipsește tb."""
    if i - window + 1 < 0:
        return None
    s = features.cvd_series(bars[i - window + 1:i + 1])
    return None if s is None else s[-1]


def detect(bars, k15, ctx, atr15, cvd_window=6):
    """Evenimente brute PB3 (ambele direcții), indiferent de porți.

    Întoarce lista ordonată după (i, dir) de dict-uri
    {i, t, i_sweep, side, dir, outcome, regime, upper, lower, atr4, ext, atr15,
     cvd_delta}; outcome ∈ {reclaim, no_reclaim, breakout, range_invalid}.
    `i` = indicele barei la care evenimentul devine cunoscut. Doar pentru
    outcome=reclaim există semnal tranzacționabil (entry la open-ul barei i+1).
    """
    out = []
    active = {"upper": None, "lower": None}
    armed = {"upper": True, "lower": True}
    for i, b in enumerate(bars):
        k = k15[i]
        c4 = ctx[k] if k >= 0 else None
        for side in ("upper", "lower"):
            up = side == "upper"
            st = active[side]
            if st is None:
                if c4 is None or c4["regime"] != "range":
                    continue
                lvl = c4["upper"] if up else c4["lower"]
                if lvl is None:
                    continue
                swept = b["h"] > lvl * (1 + SWEEP_PCT) if up else b["l"] < lvl * (1 - SWEEP_PCT)
                if not swept:
                    if (b["c"] < lvl) if up else (b["c"] > lvl):
                        armed[side] = True
                    continue
                if not armed[side]:
                    continue
                base = {"t": b["t"], "i_sweep": i, "side": side, "dir": -1 if up else 1,
                        "regime": c4["regime"], "upper": c4["upper"], "lower": c4["lower"],
                        "atr4": c4["atr"]}
                if not c4["valid"]:
                    out.append(dict(base, i=i, outcome="range_invalid", ext=b["h"] if up else b["l"],
                                    atr15=atr15[i], cvd_delta=None))
                    continue
                st = dict(base, ext=b["h"] if up else b["l"])
                active[side] = st
            else:
                st["ext"] = max(st["ext"], b["h"]) if up else min(st["ext"], b["l"])
            lvl = st["upper"] if up else st["lower"]
            beyond = b["c"] > lvl * (1 + SWEEP_PCT) if up else b["c"] < lvl * (1 - SWEEP_PCT)
            inside = b["c"] < lvl if up else b["c"] > lvl
            ev = None
            if beyond:
                ev = "breakout"
            elif inside:
                ev = "reclaim"
            elif i - st["i_sweep"] >= RECLAIM_WIN:
                ev = "no_reclaim"
            if ev:
                active[side] = None
                armed[side] = ev == "reclaim"
                out.append(dict(st, i=i, t=b["t"], outcome=ev, atr15=atr15[i],
                                cvd_delta=cvd_delta(bars, i, cvd_window) if ev == "reclaim" else None))
    out.sort(key=lambda e: (e["i"], e["dir"]))
    return out
