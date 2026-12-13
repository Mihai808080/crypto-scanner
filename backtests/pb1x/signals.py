"""Semnale PB1X: detectorul SFP ÎNGHEȚAT din `sfp.py`, apelat neschimbat pe o fereastră glisantă cauzală.

Nimic din `sfp.py` nu se modifică (BUFFER, TOL, PIVOT_K, EQ_LOOKBACK, CVD_WIN, MIN_STOP_PCT, FUNDING_PCTILE,
WINDOWS rămân cele validate). Singura adaptare e de PERFORMANȚĂ: `sfp.build_levels` scanează `bars[:i]` pentru
PDH/PDL (O(i) per apel), imposibil pe 315k bare M5/simbol; de aceea detectorul primește `bars[i-LOOKBACK:i+1]`.
Fereastra (700 bare ≈ 2,43 zile) acoperă ziua UTC anterioară completă (max 576 bare înapoi), ziua curentă,
EQ_LOOKBACK=150 și CVD_WIN=12, deci rezultatul e IDENTIC cu apelul pe seria completă (verificat în test) și
cauzal prin construcție (nicio bară > i nu intră în fereastră).

ROUND_STEP: BTC/ETH/SOL/DOGE rămân cele înghețate din `sfp.ROUND_STEP`; pentru celelalte 8 simboluri
pasul = elementul din {1,2,5}×10^k cel mai apropiat LOGARITMIC de 3% × prețul median (close) al primelor
30 de zile ale perioadei. Acele 30 de zile sunt doar încălzire pentru pas (semnale nu se evaluează în ele).
"""

import bisect
import math
from statistics import median

import sfp

LOOKBACK = 700
M5_MS = 5 * 60 * 1000
FUNDING_N = 91                      # `sfp.funding_grade` folosește ultimele 91 de settle-uri
STEP_PCT = 0.03
FROZEN_STEPS = dict(sfp.ROUND_STEP)  # BTC 1000, ETH 100, SOL 5, DOGE 0,01 (înghețate din validare)


def round_step_for(price):
    """Pasul din {1,2,5}×10^k cel mai apropiat (log) de STEP_PCT × price. La egalitate (practic imposibil) → mai mic."""
    target = STEP_PCT * price
    best = None
    for k in range(-10, 9):
        for m in (1, 2, 5):
            c = m * 10.0 ** k
            dist = abs(math.log(c / target))
            if best is None or dist < best[0] - 1e-12:
                best = (dist, c)
    return float(f"{best[1]:.10g}")


def derive_steps(symbols, closes_first30d):
    """{simbol: (pas, sursă)}. `closes_first30d[sym]` = lista de close-uri din primele 30 de zile ale perioadei."""
    out = {}
    for s in symbols:
        if s in FROZEN_STEPS:
            out[s] = (FROZEN_STEPS[s], "înghețat")
        else:
            med = median(closes_first30d[s])
            out[s] = (round_step_for(med), f"regulă 3%×mediană={med:.6g}")
    return out


def funding_series(raw):
    """Istoric MEXC brut [{settleTime, fundingRate}] → [{t, r}] sortat (formatul lui `sfp.funding_grade`)."""
    return sorted(({"t": int(f["settleTime"]), "r": float(f["fundingRate"])} for f in raw), key=lambda f: f["t"])


def grade_at(fund, fund_times, close_ms, direction):
    """(grad, rată, funding_missing) la momentul închiderii barei de semnal — doar settle-uri cu t <= close_ms.
    Fără 91 de settle-uri reale anterioare gradul e B + funding_missing (brief §2), nu se estimează percentila."""
    n = bisect.bisect_right(fund_times, close_ms)
    if n < FUNDING_N:
        return "B", (fund[n - 1]["r"] if n else 0.0), True
    g, rate = sfp.funding_grade(fund[n - FUNDING_N:n], direction)
    return g, rate, False


def level_stop_targets(sig, win, i_local, step):
    """(limit, stop, tp1, tp2) ca în `sfp.build_sfp_message` (aceleași formule), pe fereastra cauzală."""
    d, limit = sig["dir"], sig["level"]["p"]
    stop = sig["wick"] * (1 - sfp.BUFFER) if d == 1 else sig["wick"] * (1 + sfp.BUFFER)
    risk = abs(limit - stop)
    tp1 = limit + risk if d == 1 else limit - risk
    tp2 = sfp.opposite_pool(win, i_local, d, limit, step)
    min_tp2 = limit + 1.5 * risk if d == 1 else limit - 1.5 * risk
    if tp2 is None or (tp2 < min_tp2 if d == 1 else tp2 > min_tp2):
        tp2 = limit + 2 * risk if d == 1 else limit - 2 * risk
    return limit, stop, tp1, tp2


def detect(bars, step, fund, eval_start_ms, eval_end_ms):
    """Toate semnalele SFP din [eval_start, eval_end) (bara de semnal închisă în fereastră), în ordine cronologică.

    Eveniment: {i, t, dir, kind, level, wick, step, limit, stop, tp1, tp2, sl_pct, grade, funding_rate,
    funding_missing}. Gradarea folosește doar settle-uri cu t <= închiderea barei de semnal (cauzal).
    """
    fund_times = [f["t"] for f in fund]
    out = []
    for i, b in enumerate(bars):
        if b["t"] < eval_start_ms or (eval_end_ms is not None and b["t"] >= eval_end_ms):
            continue
        if not sfp.in_window(b["t"]) or i < sfp.EQ_LOOKBACK + sfp.PIVOT_K:
            continue
        lo = max(0, i - LOOKBACK)
        win, il = bars[lo:i + 1], i - lo
        sig = sfp.detect_sfp(win, il, step)
        if not sig:
            continue
        limit, stop, tp1, tp2 = level_stop_targets(sig, win, il, step)
        grade, rate, miss = grade_at(fund, fund_times, b["t"] + M5_MS, sig["dir"])
        out.append({"i": i, "t": b["t"], "dir": sig["dir"], "kind": sig["level"]["kind"], "level": limit,
                    "wick": sig["wick"], "step": step, "limit": limit, "stop": stop, "tp1": tp1, "tp2": tp2,
                    "sl_pct": abs(limit - stop) / limit, "grade": grade, "funding_rate": rate,
                    "funding_missing": miss})
    return out
