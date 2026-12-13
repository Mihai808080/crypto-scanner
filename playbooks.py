"""Playbook-uri v2: detectoare independente, semnal structurat.

Fiecare playbook întoarce un dict Signal:
{playbook, symbol, dir, bar_ts, entry_ref, entry_signal, invalidare, tp1,
 tp2, valid_until_ms, context{regime, funding_rate, funding_grade,
 level_kind, cost_r, in_window, ...}}.

Contextul se loghează, nu se amestecă într-un scor (principiul 3 din
redesign). Porțile de risc decid separat dacă semnalul e acționabil;
semnalele suprimate se jurnalizează cu motivul.
"""

import logging
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import sfp

log = logging.getLogger("playbooks")

# Ferestre locale (ore locale reale, cu DST): primele 90 min Londra + NY.
LOCAL_WINDOWS = [
    (ZoneInfo("Europe/London"), 8 * 60, 9 * 60 + 30),
    (ZoneInfo("America/New_York"), 9 * 60 + 30, 11 * 60),
]

LIMIT_VALID_MS = 30 * 60 * 1000  # limit-ul SFP e valabil ~30 min (ca în v1)


def _in_local_window(ts_ms):
    dt_utc = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)
    for tz, start, end in LOCAL_WINDOWS:
        local = dt_utc.astimezone(tz)
        mins = local.hour * 60 + local.minute
        if start <= mins < end:
            return True
    return False


def pb1_sfp(symbol, bars5m, funding, windows_mode="utc", now_ms=None):
    """PB1 — SFP Sweep & Reclaim M5 (detectorul validat, parametri înghețați).

    `bars5m` urmează convenția sfp: ultima bară e cea în formare, deci
    ultima bară închisă e la len-2 (data2.get_bars_with_forming livrează
    exact forma asta). Detectarea, stopul, TP-urile și gradul de funding
    refolosesc sfp.py fără nicio modificare de parametri.

    windows_mode="utc" (implicit): ferestrele fixe UTC din backtest
    (sfp.in_window). windows_mode="local": ferestre pe ore locale
    Europe/London 08:00–09:30 și America/New_York 09:30–11:00, aplicate pe
    timestamp-ul barei. ATENȚIE: modul local cere re-backtest înainte de
    folosire live — backtestul validat a folosit ferestre UTC fixe, iar
    iarna cele două diferă cu o oră (vezi analiza I12).

    Stop sub sfp.MIN_STOP_PCT: semnalul se întoarce marcat
    context["skipped"]="fees" (nu None), ca jurnalul să-l înregistreze —
    altfel poarta de fees n-ar putea fi evaluată contrafactual.
    """
    if symbol not in sfp.ROUND_STEP:
        return None  # PB1 e validat doar pe simbolurile cu ROUND_STEP definit
    if len(bars5m) < 30:
        return None
    i = len(bars5m) - 2  # ultima bară închisă (ultima e în formare)
    bar = bars5m[i]
    if windows_mode == "local":
        in_win = _in_local_window(bar["t"])
    else:
        in_win = sfp.in_window(bar["t"])
    if not in_win:
        return None

    sig = sfp.detect_sfp(bars5m, i, sfp.ROUND_STEP[symbol])
    if not sig:
        return None

    d = sig["dir"]
    limit = sig["level"]["p"]
    stop = sig["wick"] * (1 - sfp.BUFFER) if d == 1 else sig["wick"] * (1 + sfp.BUFFER)
    risk = abs(limit - stop)
    tp1 = limit + risk if d == 1 else limit - risk
    # Aceeași matematică TP2 ca sfp.build_sfp_message: pool opus, dar dacă
    # pool-ul e mai aproape de 1,5R (sau lipsește) → fallback 2R.
    tp2 = sfp.opposite_pool(bars5m, i, d, limit, sfp.ROUND_STEP[symbol])
    min_tp2 = limit + 1.5 * risk if d == 1 else limit - 1.5 * risk
    if tp2 is None or (tp2 < min_tp2 if d == 1 else tp2 > min_tp2):
        tp2 = limit + 2 * risk if d == 1 else limit - 2 * risk
    grade, frate = sfp.funding_grade(funding, d)

    context = {
        "regime": None,          # completat de apelant (regime.classify_regime)
        "funding_rate": frate,
        "funding_grade": grade,
        "level_kind": sig["level"]["kind"],
        "cost_r": None,          # completat de apelant (features.cost_r)
        "in_window": True,
        "windows_mode": windows_mode,
    }
    if risk / limit < sfp.MIN_STOP_PCT:
        context["skipped"] = "fees"

    return {
        "playbook": "PB1",
        "symbol": symbol,
        "dir": d,
        "bar_ts": bar["t"],
        "entry_ref": limit,
        "entry_signal": bar["c"],
        "invalidare": stop,
        "tp1": tp1,
        "tp2": tp2,
        "valid_until_ms": bar["t"] + LIMIT_VALID_MS,
        "context": context,
    }
