"""Ipotezele minate din GitHub (lotul 1), reimplementate de la zero ca reguli cauzale.

Fiecare ipoteză = un SPEC înghețat (scris în `docs/search/registry.json` ÎNAINTE de OOS) + o funcție
`prep(bars, spec) -> ctx`. `ctx` conține, aliniate cu barele:

  sig[i]   ∈ {1, -1, 0}  semnal evaluat la ÎNCHIDEREA barei i (intrarea e la open-ul barei i+1)
  exl[i]   bool          condiția de ieșire pentru o poziție long, evaluată la închiderea barei i
  exs[i]   bool          idem pentru short (ieșirea se execută la open-ul barei i+1)
  stop_px  listă|None    preț de stop propus la semnalul i (altfel: entry ∓ stop_k × ATR14[i])
  atr[i]   ATR(14) Wilder la bara i

Toate valorile la indicele i depind doar de barele <= i (anti-look-ahead; testat prin trunchiere pe
fiecare timeframe). NU se copiază cod din repo-uri: sunt reimplementate regulile, cu parametrii
canonici declarați (nu cei tunați din repo-uri).
"""

import features

from . import indicators as ind

DAY_MS = ind.DAY_MS
H = ind.HOUR_MS
TF_MS = {"5m": 300_000, "1h": H, "4h": 4 * H, "1d": DAY_MS}
WARMUP_DAYS = {"5m": 10, "1h": 30, "4h": 100, "1d": 320}


def _hour(b):
    return (b["t"] // H) % 24


def _blank(n):
    return [0] * n, [False] * n, [False] * n


# ---------------------------------------------------------------- Donchian (Turtle) 1d
def prep_donchian(bars, spec):
    p = spec["params"]
    n_in, n_out = p["n_entry"], p["n_exit"]
    n = len(bars)
    sig, exl, exs = _blank(n)
    # filtru EMA opțional (folosit doar în testul de paritate cu PB6; nicio ipoteză din lot nu îl activează)
    ema = ind.ema([b["c"] for b in bars], p["ema_filter"]) if p.get("ema_filter") else None
    for i in range(n):
        if i >= n_out:
            lo = min(b["l"] for b in bars[i - n_out:i])
            hi = max(b["h"] for b in bars[i - n_out:i])
            exl[i] = bars[i]["c"] < lo
            exs[i] = bars[i]["c"] > hi
        if i >= max(n_in, spec["min_i"]):
            hi = max(b["h"] for b in bars[i - n_in:i])
            lo = min(b["l"] for b in bars[i - n_in:i])
            c = bars[i]["c"]
            sig[i] = 1 if c > hi else (-1 if c < lo else 0)
            if ema is not None and ((sig[i] == 1 and c <= ema[i]) or (sig[i] == -1 and c >= ema[i])):
                sig[i] = 0
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- Supertrend
def prep_supertrend(bars, spec):
    p = spec["params"]
    line, dr = ind.supertrend(bars, p["period"], p["mult"])
    n = len(bars)
    sig, exl, exs = _blank(n)
    stop_px = [None] * n
    for i in range(1, n):
        if i < spec["min_i"] or dr[i] == 0 or dr[i - 1] == 0:
            continue
        if dr[i] != dr[i - 1]:
            sig[i] = dr[i]
            stop_px[i] = line[i]
        exl[i] = dr[i] == -1
        exs[i] = dr[i] == 1
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": stop_px, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- HLHB (EMA5/10 + RSI10 cross 50 + ADX>25)
def prep_hlhb(bars, spec):
    p = spec["params"]
    n = len(bars)
    c = [b["c"] for b in bars]
    hl2 = [(b["o"] + b["c"]) / 2 for b in bars]  # „hl2” din repo = (open+close)/2 (o definiție a repo-ului)
    e5, e10 = ind.ema(c, p["fast"]), ind.ema(c, p["slow"])
    r = ind.rsi(hl2, p["rsi"])
    adx, _, _ = ind.adx_di(bars, 14)
    sig, exl, exs = _blank(n)
    for i in range(1, n):
        if i < spec["min_i"] or r[i] is None or r[i - 1] is None:
            continue
        up = ind.crossed_above(e5, e10, i) and r[i - 1] <= 50 < r[i]
        dn = ind.crossed_below(e5, e10, i) and r[i - 1] >= 50 > r[i]
        if adx[i] > p["adx_min"]:
            sig[i] = 1 if up else (-1 if dn else 0)
        exl[i] = sig[i] == -1  # ieșirea = semnalul opus (repo: exit_long = oglinda intrării)
        exs[i] = sig[i] == 1
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- EMA20/50 + Heikin-Ashi (Strategy001)
def prep_ema_ha(bars, spec):
    p = spec["params"]
    n = len(bars)
    c = [b["c"] for b in bars]
    ef, es = ind.ema(c, p["fast"]), ind.ema(c, p["slow"])
    hao, hac = ind.heikin_ashi(bars)
    sig, exl, exs = _blank(n)
    for i in range(1, n):
        if i < spec["min_i"]:
            continue
        up = ind.crossed_above(ef, es, i)
        dn = ind.crossed_below(ef, es, i)
        if up and hac[i] > ef[i] and hao[i] < hac[i]:
            sig[i] = 1
        elif dn and hac[i] < ef[i] and hao[i] > hac[i]:
            sig[i] = -1
        exl[i] = dn  # ieșire: încrucișare opusă EMA20/50 (abatere declarată față de repo: exit pe EMA50×EMA100)
        exs[i] = up
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- EMA9/21 + SMA50 + ADX + volum
def prep_ema_adx(bars, spec):
    p = spec["params"]
    n = len(bars)
    c = [b["c"] for b in bars]
    v = [b["v"] for b in bars]
    ef, es = ind.ema(c, p["fast"]), ind.ema(c, p["slow"])
    s50 = ind.sma(c, p["sma"])
    vavg = ind.sma(v, 20)
    adx, _, _ = ind.adx_di(bars, 14)
    sig, exl, exs = _blank(n)
    for i in range(1, n):
        if i < spec["min_i"] or s50[i] is None or s50[i - 1] is None or vavg[i] is None:
            continue
        up, dn = ind.crossed_above(ef, es, i), ind.crossed_below(ef, es, i)
        ok = adx[i] > p["adx_min"] and v[i] > vavg[i]
        if up and ok and c[i] > s50[i] and s50[i] >= s50[i - 1]:
            sig[i] = 1
        elif dn and ok and c[i] < s50[i] and s50[i] <= s50[i - 1]:
            sig[i] = -1
        exl[i], exs[i] = dn, up
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- EWMA 16/48 pe log-preț (1d)
def prep_ewma_sign(bars, spec):
    import math
    p = spec["params"]
    n = len(bars)
    lp = [math.log(b["c"]) for b in bars]
    ef, es = ind.ema(lp, p["fast"]), ind.ema(lp, p["slow"])
    sig, exl, exs = _blank(n)
    for i in range(1, n):
        if i < spec["min_i"]:
            continue
        up = (ef[i] - es[i]) > 0 >= (ef[i - 1] - es[i - 1])
        dn = (ef[i] - es[i]) < 0 <= (ef[i - 1] - es[i - 1])
        sig[i] = 1 if up else (-1 if dn else 0)
        exl[i], exs[i] = dn, up
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- Parabolic SAR flip
def prep_psar(bars, spec):
    p = spec["params"]
    sar, dr = ind.psar(bars, p["af0"], p["step"], p["afmax"])
    n = len(bars)
    sig, exl, exs = _blank(n)
    for i in range(2, n):
        if i < spec["min_i"] or dr[i] == 0 or dr[i - 1] == 0:
            continue
        if dr[i] != dr[i - 1]:
            sig[i] = dr[i]
        exl[i] = dr[i] == -1
        exs[i] = dr[i] == 1
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- ADX/DI trend start
def prep_adx_di(bars, spec):
    p = spec["params"]
    n = len(bars)
    c = [b["c"] for b in bars]
    v = [b["v"] for b in bars]
    s50 = ind.sma(c, p["sma"])
    vavg = ind.sma(v, 20)
    adx, dip, dim = ind.adx_di(bars, 14)
    sig, exl, exs = _blank(n)
    state = [0] * n  # condiția completă adevărată (1/-1) — semnalul e frontul crescător
    for i in range(4, n):
        if i < spec["min_i"] or s50[i] is None or vavg[i] is None:
            continue
        rng = bars[i]["h"] - bars[i]["l"]
        pos = (c[i] - bars[i]["l"]) / rng if rng > 0 else 0.5
        base = adx[i] > p["adx_min"] and adx[i] > adx[i - 3] and v[i] > vavg[i]
        gap, gap_prev = dip[i] - dim[i], dip[i - 1] - dim[i - 1]
        if base and gap > 0 and gap > gap_prev and c[i] > s50[i] and pos >= 0.5:
            state[i] = 1
        elif base and gap < 0 and gap < gap_prev and c[i] < s50[i] and pos <= 0.5:
            state[i] = -1
        if state[i] != 0 and state[i - 1] != state[i]:
            sig[i] = state[i]
        exl[i] = dim[i] > dip[i] or adx[i] < p["adx_exit"]
        exs[i] = dip[i] > dim[i] or adx[i] < p["adx_exit"]
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- Breakout pe intervalul zilei anterioare (Williams / Dual Thrust)
def prep_prevday_breakout(bars, spec):
    p = spec["params"]
    n = len(bars)
    sig, exl, exs = _blank(n)
    cur_day = None
    day_open = None
    prev = None       # (high, low) al zilei complete anterioare
    day_hi = day_lo = None
    taken = False
    for i, b in enumerate(bars):
        d = b["t"] // DAY_MS
        if d != cur_day:
            if cur_day is not None:
                prev = (day_hi, day_lo)
            cur_day, day_open, day_hi, day_lo, taken = d, b["o"], b["h"], b["l"], False
        else:
            day_hi, day_lo = max(day_hi, b["h"]), min(day_lo, b["l"])
        hr = _hour(b)
        exl[i] = exs[i] = False
        if prev is None or i < spec["min_i"] or taken or hr > p["last_entry_hour"]:
            continue
        rng = prev[0] - prev[1]
        up, lo = day_open + p["k"] * rng, day_open - p["k"] * rng
        if b["c"] > up:
            sig[i], taken = 1, True
        elif b["c"] < lo:
            sig[i], taken = -1, True
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- Breakout din intervalul Asiei (London breakout)
def prep_session_breakout(bars, spec):
    p = spec["params"]
    n = len(bars)
    sig, exl, exs = _blank(n)
    cur_day = None
    rng_hi = rng_lo = None
    taken = False
    for i, b in enumerate(bars):
        d = b["t"] // DAY_MS
        hr = _hour(b)
        if d != cur_day:
            cur_day, rng_hi, rng_lo, taken = d, None, None, False
        if hr < p["range_end_hour"]:  # bare 00:00 … 07:00 deschise => interval Asia complet la 08:00
            rng_hi = b["h"] if rng_hi is None else max(rng_hi, b["h"])
            rng_lo = b["l"] if rng_lo is None else min(rng_lo, b["l"])
            continue
        if i < spec["min_i"] or taken or rng_hi is None or hr > p["last_signal_hour"]:
            continue
        if b["c"] > rng_hi:
            sig[i], taken = 1, True
        elif b["c"] < rng_lo:
            sig[i], taken = -1, True
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- Connors RSI(2) + SMA200 (1d)
def prep_rsi2(bars, spec):
    p = spec["params"]
    n = len(bars)
    c = [b["c"] for b in bars]
    r = ind.rsi(c, p["rsi"])
    s = ind.sma(c, p["sma"])
    sig, exl, exs = _blank(n)
    for i in range(1, n):
        if i < spec["min_i"] or r[i] is None or s[i] is None:
            continue
        if c[i] > s[i] and r[i] < p["lo"]:
            sig[i] = 1
        elif c[i] < s[i] and r[i] > p["hi"]:
            sig[i] = -1
        exl[i] = r[i] > p["exit_hi"] or c[i] < s[i]
        exs[i] = r[i] < p["exit_lo"] or c[i] > s[i]
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- RSI(14) re-intrare din extrem
def prep_rsi_reentry(bars, spec):
    p = spec["params"]
    n = len(bars)
    r = ind.rsi([b["c"] for b in bars], p["rsi"])
    sig, exl, exs = _blank(n)
    for i in range(1, n):
        if i < spec["min_i"] or r[i] is None or r[i - 1] is None:
            continue
        if r[i - 1] < p["lo"] <= r[i]:
            sig[i] = 1
        elif r[i - 1] > p["hi"] >= r[i]:
            sig[i] = -1
        exl[i] = r[i] >= p["mid"]
        exs[i] = r[i] <= p["mid"]
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- Bollinger re-intrare în bandă, țintă la medie
def prep_bb_reentry(bars, spec):
    p = spec["params"]
    n = len(bars)
    c = [b["c"] for b in bars]
    mid, lo, up = ind.bollinger(c, p["n"], p["k"])
    sig, exl, exs = _blank(n)
    for i in range(1, n):
        if i < spec["min_i"] or mid[i] is None or mid[i - 1] is None:
            continue
        if c[i - 1] < lo[i - 1] and c[i] >= lo[i]:
            sig[i] = 1
        elif c[i - 1] > up[i - 1] and c[i] <= up[i]:
            sig[i] = -1
        exl[i] = c[i] >= mid[i]
        exs[i] = c[i] <= mid[i]
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


# ---------------------------------------------------------------- VWAP reclaim (ancorat zilnic)
def prep_vwap_reclaim(bars, spec):
    p = spec["params"]
    n = len(bars)
    c = [b["c"] for b in bars]
    v = [b["v"] for b in bars]
    vw = ind.day_vwap(bars)
    va = ind.sma(v, p["vol_n"])
    sig, exl, exs = _blank(n)
    cur_day, taken = None, False
    for i, b in enumerate(bars):
        d = b["t"] // DAY_MS
        if d != cur_day:
            cur_day, taken = d, False
        if i < 1 or i < spec["min_i"] or vw[i] is None or vw[i - 1] is None:
            continue
        hr = _hour(b)
        exl[i] = c[i] < vw[i]
        exs[i] = c[i] > vw[i]
        # volumul mediu al barelor ANTERIOARE (fără bara curentă): va[i-1]
        if taken or va[i - 1] is None or hr < p["first_hour"] or hr > p["last_hour"]:
            continue
        surge = v[i] > p["vol_mult"] * va[i - 1]
        if c[i - 1] < vw[i - 1] and c[i] > vw[i] and surge:
            sig[i], taken = 1, True
        elif c[i - 1] > vw[i - 1] and c[i] < vw[i] and surge:
            sig[i], taken = -1, True
    return {"sig": sig, "exl": exl, "exs": exs, "stop_px": None, "atr": ind.atr(bars, 14)}


PREP = {
    "donchian": prep_donchian, "supertrend": prep_supertrend, "hlhb": prep_hlhb, "ema_ha": prep_ema_ha,
    "ema_adx": prep_ema_adx, "ewma_sign": prep_ewma_sign, "psar": prep_psar, "adx_di": prep_adx_di,
    "prevday": prep_prevday_breakout, "session": prep_session_breakout, "rsi2": prep_rsi2,
    "rsi_reentry": prep_rsi_reentry, "bb_reentry": prep_bb_reentry, "vwap_reclaim": prep_vwap_reclaim,
}


def prep(bars, spec):
    return PREP[spec["kind"]](bars, spec)


def _src(repo, stars, lic):
    return {"repo": repo, "stars": stars, "license": lic}


# Stele/licențe: valori citite din API-ul GitHub la 2026-12-14 (vezi docs/search/mining-lot-1.md).
_FT = _src("freqtrade/freqtrade-strategies", 5721, "GPL-3.0")
_QT = _src("je-suis-tm/quant-trading", 11465, "Apache-2.0")
_SW = _src("sofus-nl/swing-trading-strategies", 28, "MIT")
_PL = _src("pplonski/turtle-trading-python", 50, "MIT")
_HM = _src("hackingthemarkets/supertrend-crypto-bot", 413, "none")
_OC = _src("OctopusTakopi/crypto-trend-following", 35, "MIT")
_KS = _src("kuncle/supertrend-trading", 75, "MIT")
_SC = _src("SC4RECOIN/simple-crypto-breakout-strategy", 28, "none")

SPECS = [
    {"id": "M01", "name": "turtle_1d_20_10", "kind": "donchian", "tf": "1d", "family": "trend/Donchian",
     "sources": [_PL, _SW],
     "mechanism": "Trend following: breakout-ul de maxim pe 20 de zile e plătit de cei care vând prea devreme/contra-trend și "
                  "de cei care intră târziu; coada dreaptă a tendințelor plătește pierderile mici repetate.",
     "rules": "Long: close > max(high[i-20..i-1]); short: close < min(low[i-20..i-1]). Fără filtru.",
     "exit": "Close dincolo de canalul invers de 10 bare -> ieșire la open-ul barei următoare; stop 2×ATR(14).",
     "params": {"n_entry": 20, "n_exit": 10}, "stop_k": 2.0, "flip_ok": False, "min_i": 25,
     "dedup": "PB6 = aceeași regulă pe 4h (cu/fără EMA200). Alt timeframe (1d) => ipoteză nouă (cerută explicit de SEARCH-program)."},
    {"id": "M02", "name": "turtle_1d_55_20", "kind": "donchian", "tf": "1d", "family": "trend/Donchian",
     "sources": [_SW, _PL],
     "mechanism": "Idem M01, orizont lung (Turtle System 2): mai puține semnale false, tendințe mai durabile.",
     "rules": "Long: close > max(high[i-55..i-1]); short: oglindit.",
     "exit": "Close dincolo de canalul invers de 20 de bare; stop 2×ATR(14).",
     "params": {"n_entry": 55, "n_exit": 20}, "stop_k": 2.0, "flip_ok": False, "min_i": 60,
     "dedup": "PB6 variantă (b) = 55/20 pe 4h cu EMA200. 1d fără filtru => distinct."},
    {"id": "M03", "name": "supertrend_4h_10_3", "kind": "supertrend", "tf": "4h", "family": "trend/Supertrend",
     "sources": [_HM, _KS, _FT],
     "mechanism": "Trend following cu stop adaptiv la volatilitate (banda ATR); flip-ul indică ruperea regimului de trend.",
     "rules": "Supertrend(ATR Wilder 10, mult 3): flip jos->sus = long, sus->jos = short (semnal la închidere).",
     "exit": "Flip opus (la open-ul barei următoare; intră imediat în direcția nouă); stop dur = linia Supertrend la bara semnalului.",
     "params": {"period": 10, "mult": 3.0}, "stop_k": None, "flip_ok": True, "min_i": 60,
     "dedup": "Nicio ipoteză PB* nu folosește Supertrend."},
    {"id": "M04", "name": "supertrend_1h_10_3", "kind": "supertrend", "tf": "1h", "family": "trend/Supertrend",
     "sources": [_FT, _HM],
     "mechanism": "Idem M03 pe 1h (freqtrade Supertrend.py rulează pe 1h).",
     "rules": "Idem M03.", "exit": "Idem M03.",
     "params": {"period": 10, "mult": 3.0}, "stop_k": None, "flip_ok": True, "min_i": 100,
     "dedup": "Nou (alt timeframe decât M03)."},
    {"id": "M05", "name": "hlhb_4h", "kind": "hlhb", "tf": "4h", "family": "trend/momentum-confluență",
     "sources": [_FT],
     "mechanism": "Confluență de momentum: încrucișare de EMA scurte + RSI peste 50 + ADX>25 (trend existent) — intrare doar când "
                  "momentumul și trendul se aliniază pe aceeași bară.",
     "rules": "Long: EMA5 crossed_above EMA10 ȘI RSI(10) pe (open+close)/2 crossed_above 50 ȘI ADX(14)>25 pe aceeași bară; short: oglindit.",
     "exit": "Semnalul opus (oglinda intrării, ca în repo); stop 2×ATR(14).",
     "params": {"fast": 5, "slow": 10, "rsi": 10, "adx_min": 25.0}, "stop_k": 2.0, "flip_ok": True, "min_i": 100,
     "dedup": "PB2 = pullback SMC; aici încrucișări EMA/RSI/ADX — distinct."},
    {"id": "M06", "name": "ema2050_ha_1h", "kind": "ema_ha", "tf": "1h", "family": "trend/MA-cross",
     "sources": [_FT],
     "mechanism": "MA cross confirmat de lumânare Heikin-Ashi (filtru de zgomot): intră când trendul scurt depășește pe cel mediu și "
                  "lumânarea netezită confirmă direcția.",
     "rules": "Long: EMA20 crossed_above EMA50 ȘI HA_close>EMA20 ȘI HA verde (ha_close>ha_open); short: oglindit.",
     "exit": "Încrucișarea opusă EMA20/50 (abatere declarată: repo ieșea pe EMA50×EMA100 + HA roșu — regulă tunată); stop 2×ATR(14).",
     "params": {"fast": 20, "slow": 50}, "stop_k": 2.0, "flip_ok": True, "min_i": 100,
     "dedup": "Nou. Strategy001 rulează pe 5m în repo; 1h aici (aceeași regulă pe timeframe-ul sursei: M17)."},
    {"id": "M07", "name": "ema921_adx_4h", "kind": "ema_adx", "tf": "4h", "family": "trend/MA-cross",
     "sources": [_SW],
     "mechanism": "MA cross filtrat de trend de fond (SMA50 în direcție), forță de trend (ADX>20) și participare (volum>media 20).",
     "rules": "Long: EMA9 crossed_above EMA21 ȘI close>SMA50 ȘI SMA50 nedescrescătoare ȘI ADX14>20 ȘI volum>SMA20(volum); short: oglindit.",
     "exit": "Încrucișarea opusă EMA9/21; stop 1,5×ATR(14) (valoarea din sursă).",
     "params": {"fast": 9, "slow": 21, "sma": 50, "adx_min": 20.0}, "stop_k": 1.5, "flip_ok": True, "min_i": 100,
     "dedup": "Nou. Filtrul RSI 50–70 și 'rezistență majoră' din sursă omise (neexprimabile fără parametri aleși)."},
    {"id": "M08", "name": "ewma_16_48_1d", "kind": "ewma_sign", "tf": "1d", "family": "momentum/time-series",
     "sources": [_OC],
     "mechanism": "Momentum time-series (CTA): semnul diferenței EWMA rapid−lent pe log-preț; tendințele crypto persistă "
                  "(subreacție la informație, flux de retail cu întârziere).",
     "rules": "Long când EWMA16(log close) trece peste EWMA48 (flip de semn); short la flip invers.",
     "exit": "Flip de semn opus; stop 3×ATR(14). (Normalizarea cu volatilitatea nu schimbă semnul; sizing-ul de portofoliu din sursă nu e exprimabil per-trade.)",
     "params": {"fast": 16, "slow": 48}, "stop_k": 3.0, "flip_ok": True, "min_i": 60,
     "dedup": "Nou: MA cross pe log-preț 1d; PB6 = breakout Donchian."},
    {"id": "M09", "name": "psar_4h", "kind": "psar", "tf": "4h", "family": "trend/SAR",
     "sources": [_QT],
     "mechanism": "Trend following cu stop-and-reverse accelerat: întoarcerea SAR marchează ruperea tendinței.",
     "rules": "Parabolic SAR Wilder (AF 0,02 pas 0,02 max 0,20): flip -> semnal în direcția nouă.",
     "exit": "Flip opus la open-ul barei următoare; stop 2×ATR(14).",
     "params": {"af0": 0.02, "step": 0.02, "afmax": 0.20}, "stop_k": 2.0, "flip_ok": True, "min_i": 60,
     "dedup": "Nou."},
    {"id": "M10", "name": "adx_di_trend_4h", "kind": "adx_di", "tf": "4h", "family": "trend/ADX",
     "sources": [_SW],
     "mechanism": "Intrare doar când trendul e deja direcțional și în accelerare (ADX>25 în creștere, DI dominant și crescând).",
     "rules": "Long (front crescător al condiției): ADX14>25 ȘI ADX>ADX[-3] ȘI +DI>−DI cu diferența crescând ȘI close>SMA50 ȘI close în jumătatea superioară a barei ȘI volum>SMA20; short oglindit.",
     "exit": "DI opus domină SAU ADX<20; stop 1,5×ATR(14).",
     "params": {"adx_min": 25.0, "adx_exit": 20.0, "sma": 50}, "stop_k": 1.5, "flip_ok": True, "min_i": 100,
     "dedup": "Nou (PB6 nu folosește ADX/DI)."},
    {"id": "M11", "name": "prevday_breakout_1h", "kind": "prevday", "tf": "1h", "family": "sesiuni/breakout-zi",
     "sources": [_SC, _QT],
     "mechanism": "Volatility breakout (Williams/Dual Thrust): o mișcare de peste jumătate din intervalul zilei precedente față de deschiderea zilei "
                  "semnalează continuare intrazilnică; ieșirea la sfârșitul zilei limitează expunerea la reversie peste noapte.",
     "rules": "Zi UTC; prag = open_zi ± 0,5×(high−low al zilei anterioare); primul close de oră (00:00–21:00) dincolo de prag = semnal (max 1/zi).",
     "exit": "Close-ul barei 23:00 -> ieșire la 00:00; stop 2×ATR(14,1h).",
     "params": {"k": 0.5, "last_entry_hour": 21}, "stop_k": 2.0, "flip_ok": False, "min_i": 100, "exit_hour": 23, "max_per_day": 1,
     "dedup": "Nou (PB4 = compresie ATR; aici interval al zilei anterioare)."},
    {"id": "M12", "name": "asia_range_london_breakout_1h", "kind": "session", "tf": "1h", "family": "sesiuni/Londra",
     "sources": [_QT],
     "mechanism": "Efect de sesiune: lichiditatea Londrei rupe intervalul comprimat al Asiei; direcția primei rupturi tinde să continue până la mijlocul zilei.",
     "rules": "Interval Asia = high/low al barelor 1h deschise 00:00–07:00 UTC; primul close 1h (barele 08:00–11:00) dincolo de interval = semnal (max 1/zi).",
     "exit": "Close-ul barei 19:00 UTC -> ieșire la 20:00; stop 2×ATR(14,1h).",
     "params": {"range_end_hour": 8, "last_signal_hour": 11}, "stop_k": 2.0, "flip_ok": False, "min_i": 100, "exit_hour": 19, "max_per_day": 1,
     "dedup": "Nou. Abatere declarată: sursa (FX) folosește ora dinaintea Londrei; aici intervalul Asiei 00–08 UTC (fără DST în crypto)."},
    {"id": "M13", "name": "connors_rsi2_1d", "kind": "rsi2", "tf": "1d", "family": "mean-reversion/RSI",
     "sources": [_SW, _QT],
     "mechanism": "Mean reversion de scurtă durată: supravânzarea extremă (RSI2<10) într-un trend de fond ascendent e plătită de vânzătorii forțați; "
                  "reversie rapidă la medie.",
     "rules": "Long: RSI(2) Wilder<10 ȘI close>SMA200; short oglindit (RSI2>90 ȘI close<SMA200). Filtrele pentru acțiuni (gap pe știri, 52w low) omise.",
     "exit": "RSI2>70 (long) / <30 (short) SAU close de partea greșită a SMA200 SAU 5 bare (time-stop); stop 2×ATR(14).",
     "params": {"rsi": 2, "sma": 200, "lo": 10.0, "hi": 90.0, "exit_hi": 70.0, "exit_lo": 30.0}, "stop_k": 2.0, "flip_ok": False, "min_i": 210, "max_hold": 5,
     "dedup": "PB3 = range mean-reversion cu sweep (structură de preț), aici oscilator RSI(2) + filtru SMA200 — distinct."},
    {"id": "M14", "name": "rsi14_reentry_4h", "kind": "rsi_reentry", "tf": "4h", "family": "mean-reversion/RSI",
     "sources": [_QT, _FT],
     "mechanism": "Mean reversion cu confirmare: după extrem (RSI<30/>70) intrarea se face abia la revenirea RSI în interior (nu cuțit în cădere).",
     "rules": "Long: RSI14[i-1]<30 ȘI RSI14[i]>=30; short: RSI14[i-1]>70 ȘI RSI14[i]<=70.",
     "exit": "RSI14 ajunge la 50; stop 2×ATR(14).",
     "params": {"rsi": 14, "lo": 30.0, "hi": 70.0, "mid": 50.0}, "stop_k": 2.0, "flip_ok": False, "min_i": 100,
     "dedup": "Nou."},
    {"id": "M15", "name": "bb_reentry_4h", "kind": "bb_reentry", "tf": "4h", "family": "mean-reversion/Bollinger",
     "sources": [_FT, _QT],
     "mechanism": "Mean reversion: închiderile în afara benzii (2σ) sunt excese de lichiditate; revenirea în bandă țintește media.",
     "rules": "Long: close[i-1]<banda inferioară[i-1] ȘI close[i]>=banda inferioară[i] (Bollinger 20, 2σ pe close); short: oglindit pe banda superioară.",
     "exit": "Close atinge media (SMA20); stop 2×ATR(14).",
     "params": {"n": 20, "k": 2.0}, "stop_k": 2.0, "flip_ok": False, "min_i": 100,
     "dedup": "PB3 = granițe de range cu sweep; Bollinger e o definiție diferită, fără regim de range."},
    {"id": "M16", "name": "vwap_reclaim_1h", "kind": "vwap_reclaim", "tf": "1h", "family": "mean-reversion/VWAP",
     "sources": [_SW],
     "mechanism": "VWAP-ul zilei ca referință de execuție a algoritmilor (VWAP/TWAP): recuperarea lui cu volum anormal indică schimbarea fluxului intrazilnic. "
                  "(Mecanism slab pentru crypto 24/7 — ipoteză mai degrabă de verificat decât de crezut.)",
     "rules": "VWAP ancorat la 00:00 UTC. Long: close[i-1]<VWAP ȘI close[i]>VWAP ȘI volum>1,5×media volumului din ultimele 20 de bare anterioare, între 03:00 și 20:00; short oglindit (max 1/zi).",
     "exit": "Close revine de partea opusă a VWAP SAU close-ul barei 23:00; stop 2×ATR(14,1h).",
     "params": {"vol_n": 20, "vol_mult": 1.5, "first_hour": 3, "last_hour": 20}, "stop_k": 2.0, "flip_ok": False, "min_i": 100, "exit_hour": 23, "max_per_day": 1,
     "dedup": "Nou."},
    {"id": "M17", "name": "ema2050_ha_5m", "kind": "ema_ha", "tf": "5m", "family": "trend/MA-cross",
     "sources": [_FT],
     "mechanism": "Idem M06, la timeframe-ul original al sursei (freqtrade Strategy001 rulează pe 5m): sonda de cost arată cost_R median 0,18 la 5m "
                  "(sub pragul structural 0,35), deci regula poate fi testată fidel la taker, cu poarta de cost 0,25R activă.",
     "rules": "Idem M06 (EMA20 crossed_above EMA50 ȘI HA_close>EMA20 ȘI HA verde; short oglindit).",
     "exit": "Idem M06 (încrucișarea opusă EMA20/50; stop 2×ATR(14)).",
     "params": {"fast": 20, "slow": 50}, "stop_k": 2.0, "flip_ok": True, "min_i": 300,
     "dedup": "Nou (alt timeframe decât M06; M06 și M17 răspund la întrebarea dacă timeframe-ul sursei contează)."},
]

BY_ID = {s["id"]: s for s in SPECS}
