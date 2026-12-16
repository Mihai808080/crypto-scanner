"""Constructori de semnale SEARCH — toate cauzale, doar bare închise.

Contract: `BUILDERS[nume](bars, p, ctx) -> (events, exit_fn)`.

- `bars`: bare închise [{t,o,h,l,c,v,tb}] pe timeframe-ul ipotezei; `p`: parametrii înghețați din registru;
  `ctx`: {"step": ms/bară, "funding": [{settleTime, fundingRate}] sortat}.
- `events`: semnale brute (ambele direcții). Eveniment = {i, t, dir, close, atr, fails, info, [limit_px], [tp_px]}.
  `fails` = filtre eșuate (semnalul se loghează cu motivul, nu se tranzacționează). Evenimentul de la
  indicele i depinde DOAR de bare <= i (testat prin trunchiere pe fiecare timeframe).
- `exit_fn(m, d)`: True dacă poziția de direcție d trebuie închisă (la open-ul barei m+1) pe baza barelor <= m
  (și ea cauzală; același test de trunchiere). None dacă ipoteza nu are ieșire pe semnal.

Interpretările alese sunt cele din docs/search/registry.md (scrise înainte de orice cifră OOS).
"""

import bisect

import features

from . import ind

DAY_MS = 86_400_000
HOUR_MS = 3_600_000


def _ev(i, bars, d, atr, fails, info, **kw):
    e = {"i": i, "t": bars[i]["t"], "dir": d, "close": bars[i]["c"], "atr": atr[i],
         "fails": fails, "info": info}
    e.update(kw)
    return e


# ----------------------------------------------------------------------------------------------------- trend

def donchian(bars, p, ctx):
    """Breakout Donchian: close_i > max(high[i-N..i-1]) (long) / < min(low[...]) (short), egalitatea nu e breakout.
    Filtru EMA (opțional): long doar peste EMA(span), short doar sub. Ieșire: close dincolo de canalul invers de M bare."""
    n_in, n_out = p["n_entry"], p["n_exit"]
    closes = [b["c"] for b in bars]
    atr = features.atr(bars, 14)
    ema = features.ema(closes, p["ema_span"]) if p.get("ema_span") else None
    hi_in = ind.rolling_max_prev([b["h"] for b in bars], n_in)
    lo_in = ind.rolling_min_prev([b["l"] for b in bars], n_in)
    hi_out = ind.rolling_max_prev([b["h"] for b in bars], n_out)
    lo_out = ind.rolling_min_prev([b["l"] for b in bars], n_out)
    events = []
    for i in range(max(n_in, p["min_idx"]), len(bars)):
        c = closes[i]
        if c > hi_in[i]:
            d = 1
        elif c < lo_in[i]:
            d = -1
        else:
            continue
        fails = []
        if ema is not None and not ((c > ema[i]) if d == 1 else (c < ema[i])):
            fails.append("ema_filter")
        events.append(_ev(i, bars, d, atr, fails, {"ch_hi": hi_in[i], "ch_lo": lo_in[i],
                                                  "ema": ema[i] if ema else None}))

    def exit_fn(m, d):
        if d == 1:
            return lo_out[m] is not None and closes[m] < lo_out[m]
        return hi_out[m] is not None and closes[m] > hi_out[m]
    return events, exit_fn


def ma_cross(bars, p, ctx):
    """Încrucișare EMA(fast)/EMA(slow). Filtru de volatilitate (opțional): rangul percentilic al ATR/close în
    fereastra `vol_win` >= 50. Ieșire: încrucișare opusă (flip), indiferent de filtru."""
    closes = [b["c"] for b in bars]
    atr = features.atr(bars, 14)
    f, s = features.ema(closes, p["fast"]), features.ema(closes, p["slow"])
    cross = [0] * len(bars)
    for i in range(1, len(bars)):
        if f[i] > s[i] and f[i - 1] <= s[i - 1]:
            cross[i] = 1
        elif f[i] < s[i] and f[i - 1] >= s[i - 1]:
            cross[i] = -1
    rank = None
    if p.get("vol_win"):
        rank = ind.trailing_rank([atr[i] / closes[i] for i in range(len(bars))], p["vol_win"])
    events = []
    for i in range(p["min_idx"], len(bars)):
        if cross[i] == 0:
            continue
        fails = []
        if rank is not None and (rank[i] is None or rank[i] < 50.0):
            fails.append("vol_filter")
        events.append(_ev(i, bars, cross[i], atr, fails,
                          {"ema_fast": f[i], "ema_slow": s[i], "vol_rank": rank[i] if rank else None}))
    return events, (lambda m, d: cross[m] == -d)


def tsmom(bars, p, ctx):
    """Momentum time-series: sign(close_i/close_{i-L}-1). Eveniment la schimbarea stării (flip); ieșire: starea opusă."""
    L = p["lookback"]
    closes = [b["c"] for b in bars]
    atr = features.atr(bars, 14)
    state = [0] * len(bars)
    for i in range(L, len(bars)):
        r = closes[i] / closes[i - L] - 1.0
        state[i] = 1 if r > 0 else (-1 if r < 0 else 0)
    events = []
    for i in range(max(L + 1, p["min_idx"]), len(bars)):
        if state[i] != 0 and state[i] != state[i - 1]:
            events.append(_ev(i, bars, state[i], atr, [], {"ret": closes[i] / closes[i - L] - 1.0}))
    return events, (lambda m, d: state[m] == -d)


# ----------------------------------------------------------------------------------------- breakout / vol

def squeeze(bars, p, ctx):
    """Compresie → expansiune: lățimea BB(20,2) = 4σ/SMA20 în percentila <= `rank_thr` (fereastră `rank_win`)
    la bara i-1, apoi close_i dincolo de canalul de `ch` bare (i-ch..i-1). Ieșire: close înapoi dincolo de SMA20."""
    closes = [b["c"] for b in bars]
    atr = features.atr(bars, 14)
    ma = ind.sma(closes, 20)
    sd = ind.rolling_std(closes, 20)
    width = [None if ma[i] is None else 4.0 * sd[i] / ma[i] for i in range(len(bars))]
    rank = ind.trailing_rank(width, p["rank_win"])
    hi = ind.rolling_max_prev([b["h"] for b in bars], p["ch"])
    lo = ind.rolling_min_prev([b["l"] for b in bars], p["ch"])
    events = []
    for i in range(max(p["ch"] + 1, p["min_idx"]), len(bars)):
        if rank[i - 1] is None or rank[i - 1] > p["rank_thr"]:
            continue
        c = closes[i]
        d = 1 if c > hi[i] else (-1 if c < lo[i] else 0)
        if d:
            events.append(_ev(i, bars, d, atr, [], {"width_rank_prev": rank[i - 1], "sma20": ma[i]}))

    def exit_fn(m, d):
        return ma[m] is not None and ((closes[m] < ma[m]) if d == 1 else (closes[m] > ma[m]))
    return events, exit_fn


def atr_expansion(bars, p, ctx):
    """Expansiune de volatilitate: ATR_i / medie(ATR[i-W..i-1]) >= thr, corp |c-o| >= body×ATR_{i-1} și close dincolo
    de canalul de `ch` bare — continuare în direcția barei."""
    closes = [b["c"] for b in bars]
    atr = features.atr(bars, 14)
    W = p["ratio_win"]
    hi = ind.rolling_max_prev([b["h"] for b in bars], p["ch"])
    lo = ind.rolling_min_prev([b["l"] for b in bars], p["ch"])
    events = []
    for i in range(max(W + 1, p["min_idx"]), len(bars)):
        base = sum(atr[i - W:i]) / W
        if base <= 0 or atr[i] / base < p["ratio_thr"]:
            continue
        b = bars[i]
        if abs(b["c"] - b["o"]) < p["body_mult"] * atr[i - 1]:
            continue
        d = 1 if b["c"] > hi[i] else (-1 if b["c"] < lo[i] else 0)
        if d:
            events.append(_ev(i, bars, d, atr, [], {"atr_ratio": atr[i] / base}))
    return events, None


# ----------------------------------------------------------------------------------------- mean reversion

def rsi_reversal(bars, p, ctx):
    """RSI extrem la bara i-1 (< lo / > hi) + confirmare: close_i peste high_{i-1} (long) / sub low_{i-1} (short).
    Ieșire: RSI revine peste/sub 50."""
    closes = [b["c"] for b in bars]
    atr = features.atr(bars, 14)
    rsi = ind.rsi_wilder(closes, p["rsi_n"])
    events = []
    for i in range(max(2, p["min_idx"]), len(bars)):
        r1 = rsi[i - 1]
        if r1 is None:
            continue
        if r1 < p["lo"] and closes[i] > bars[i - 1]["h"]:
            events.append(_ev(i, bars, 1, atr, [], {"rsi_prev": r1}))
        elif r1 > p["hi"] and closes[i] < bars[i - 1]["l"]:
            events.append(_ev(i, bars, -1, atr, [], {"rsi_prev": r1}))

    def exit_fn(m, d):
        return rsi[m] is not None and ((rsi[m] >= 50.0) if d == 1 else (rsi[m] <= 50.0))
    return events, exit_fn


def bb_reversion(bars, p, ctx):
    """Revenire în range: close în afara BB(20,k) → contra, țintă SMA20; filtru: ADX(14) < adx_max (regim de range)."""
    closes = [b["c"] for b in bars]
    atr = features.atr(bars, 14)
    adx = features.adx(bars, 14)
    ma = ind.sma(closes, p["n"])
    sd = ind.rolling_std(closes, p["n"])
    events = []
    for i in range(p["min_idx"], len(bars)):
        if ma[i] is None:
            continue
        up, dn = ma[i] + p["k"] * sd[i], ma[i] - p["k"] * sd[i]
        d = 1 if closes[i] < dn else (-1 if closes[i] > up else 0)
        if not d:
            continue
        fails = [] if adx[i] < p["adx_max"] else ["adx_filter"]
        events.append(_ev(i, bars, d, atr, fails, {"adx": adx[i], "sma": ma[i]}, tp_px=ma[i]))
    return events, None


def vwap_reversion(bars, p, ctx):
    """Deviație de la VWAP ancorat zilnic (UTC): dev = (close-VWAP)/ATR. Eveniment la INTRAREA în zona extremă
    (|dev| >= thr, bara anterioară nu era extremă), după >= min_into_day bare din zi. Țintă: VWAP la momentul semnalului.
    Variantă maker: ordin limit la close-ul barei de semnal (limit_px)."""
    atr = features.atr(bars, 14)
    vw, nin = ind.vwap_daily(bars)
    dev = [(bars[i]["c"] - vw[i]) / atr[i] if atr[i] > 0 else 0.0 for i in range(len(bars))]
    thr = p["dev_thr"]

    def extreme(i):
        if nin[i] < p["min_into_day"]:
            return 0
        return 1 if dev[i] <= -thr else (-1 if dev[i] >= thr else 0)

    events = []
    for i in range(max(1, p["min_idx"]), len(bars)):
        d = extreme(i)
        if not d or extreme(i - 1) == d:
            continue
        kw = {"tp_px": vw[i]}
        if p.get("maker"):
            kw["limit_px"] = bars[i]["c"]
        events.append(_ev(i, bars, d, atr, [], {"dev": dev[i], "vwap": vw[i]}, **kw))
    return events, None


# ------------------------------------------------------------------------------------------- funding

def _funding_state(bars, ctx, hist=90, min_hist=60):
    """Pentru fiecare bară: (k, rate, pct_hi, pct_lo, nou) cu k = indicele ultimului settle cu settleTime <= închiderea
    barei. pct_hi = % din ultimele `hist` settle-uri ANTERIOARE strict sub rata curentă; pct_lo = % strict peste.
    Necesită >= min_hist settle-uri anterioare. `nou` = settle nou față de bara precedentă."""
    fund = ctx["funding"]
    times = [f["settleTime"] for f in fund]
    rates = [f["fundingRate"] for f in fund]
    step = ctx["step"]
    out, prev_k = [], -1
    for b in bars:
        k = bisect.bisect_right(times, b["t"] + step) - 1
        if k < min_hist:
            out.append(None)
            prev_k = k
            continue
        prior = rates[max(0, k - hist):k]
        cur = rates[k]
        hi = 100.0 * sum(1 for x in prior if x < cur) / len(prior)
        lo = 100.0 * sum(1 for x in prior if x > cur) / len(prior)
        out.append({"k": k, "rate": cur, "hi": hi, "lo": lo, "new": k != prev_k})
        prev_k = k
    return out


def funding_extreme(bars, p, ctx):
    """Funding extrem la un settle NOU: percentila >= pct (față de ultimele 90 settle-uri anterioare) și rata > 0
    → short (mulțime long aglomerată); percentila de jos >= pct și rata < 0 → long."""
    atr = features.atr(bars, 14)
    st = _funding_state(bars, ctx)
    events = []
    for i in range(p["min_idx"], len(bars)):
        s = st[i]
        if s is None or not s["new"]:
            continue
        if s["hi"] >= p["pct"] and s["rate"] > 0:
            events.append(_ev(i, bars, -1, atr, [], {"rate": s["rate"], "pct": s["hi"]}))
        elif s["lo"] >= p["pct"] and s["rate"] < 0:
            events.append(_ev(i, bars, 1, atr, [], {"rate": s["rate"], "pct": s["lo"]}))
    return events, None


def funding_momloss(bars, p, ctx):
    """Aglomerare + pierdere de impuls: la încrucișarea close/EMA20 CONTRA mulțimii. Short: close trece sub EMA20 cât
    timp ultimul settle e extrem de pozitiv (percentila >= pct, rată > 0); long: simetric. Filtrul de funding eșuat
    se loghează (`funding_not_extreme`)."""
    closes = [b["c"] for b in bars]
    atr = features.atr(bars, 14)
    ema = features.ema(closes, p["ema_span"])
    st = _funding_state(bars, ctx)
    events = []
    for i in range(max(1, p["min_idx"]), len(bars)):
        d = -1 if (closes[i - 1] >= ema[i - 1] and closes[i] < ema[i]) else (
            1 if (closes[i - 1] <= ema[i - 1] and closes[i] > ema[i]) else 0)
        if not d or st[i] is None:
            continue
        s = st[i]
        ok = (s["hi"] >= p["pct"] and s["rate"] > 0) if d == -1 else (s["lo"] >= p["pct"] and s["rate"] < 0)
        events.append(_ev(i, bars, d, atr, [] if ok else ["funding_not_extreme"],
                          {"rate": s["rate"], "pct_hi": s["hi"], "pct_lo": s["lo"]}))
    return events, None


# --------------------------------------------------------------------------------------------- sesiuni

def london_breakout(bars, p, ctx):
    """Londra: range Asia = [min low, max high] pe barele cu ora UTC în [00:00, 07:00) din aceeași zi (necesită toate
    barele). Prima bară cu open în [07:00, 11:00) a cărei închidere iese din range → semnal în acea direcție
    (max. un semnal/zi/simbol). Ieșire: la 16:00 UTC (open-ul barei de 16:00)."""
    step = ctx["step"]
    atr = features.atr(bars, 14)
    n_asia = 7 * HOUR_MS // step
    events, done_day = [], None
    for i in range(p["min_idx"], len(bars)):
        b = bars[i]
        day, tod = b["t"] // DAY_MS, b["t"] % DAY_MS
        if tod < 7 * HOUR_MS or tod >= 11 * HOUR_MS or done_day == day:
            continue
        j0 = i - (tod // step)  # indicele barei de 00:00 a zilei
        if j0 < 0 or bars[j0]["t"] != day * DAY_MS or j0 + n_asia > i:
            continue
        asia = bars[j0:j0 + n_asia]
        if len(asia) < n_asia or asia[-1]["t"] != day * DAY_MS + 7 * HOUR_MS - step:
            continue
        hi, lo = max(x["h"] for x in asia), min(x["l"] for x in asia)
        d = 1 if b["c"] > hi else (-1 if b["c"] < lo else 0)
        if d:
            done_day = day
            events.append(_ev(i, bars, d, atr, [], {"asia_hi": hi, "asia_lo": lo}))
    end_tod = 16 * HOUR_MS
    return events, (lambda m, d: (bars[m]["t"] + step) % DAY_MS == end_tod)


def ny_momentum(bars, p, ctx):
    """New York (ora fixă 13:30 UTC): mișcarea primelor 30 min (open-ul barei 13:30 → close-ul barei 13:45), dacă
    |mișcare| >= mult × ATR → continuare în direcția ei, intrare la open-ul barei 14:00. Ieșire: 17:00 UTC.
    Ora e fixă UTC (nu urmărește DST-ul SUA) — limitare declarată."""
    step = ctx["step"]
    atr = features.atr(bars, 14)
    events = []
    for i in range(max(1, p["min_idx"]), len(bars)):
        b, a = bars[i], bars[i - 1]
        if b["t"] % DAY_MS != 13 * HOUR_MS + 45 * 60_000 or a["t"] != b["t"] - step:
            continue
        mv = b["c"] - a["o"]
        if abs(mv) >= p["mult"] * atr[i]:
            events.append(_ev(i, bars, 1 if mv > 0 else -1, atr, [], {"move_atr": mv / atr[i]}))
    end_tod = 17 * HOUR_MS
    return events, (lambda m, d: (bars[m]["t"] + step) % DAY_MS == end_tod)


def _legs(bars_ctx, k, min_leg_atr, atr_ctx):
    """Picioare 4h din pivoturi confirmate: (dir, origin_px, extreme_px, extreme_t, available_from_ms).

    dir=+1: pivot low -> pivot high (picior în sus); dir=-1 oglindă. Un picior e cunoscut abia la
    închiderea barei de confirmare a pivotului extrem (available_from = t_confirm + step_ctx).
    """
    piv = features.confirmed_pivots(bars_ctx, k)
    step_ctx = bars_ctx[1]["t"] - bars_ctx[0]["t"] if len(bars_ctx) > 1 else 0
    legs = []
    for a, b in zip(piv, piv[1:]):
        if a["kind"] == b["kind"]:
            continue
        d = 1 if b["kind"] == "high" else -1
        height = abs(b["price"] - a["price"])
        if atr_ctx[b["confirm_index"]] is None or height < min_leg_atr * atr_ctx[b["confirm_index"]]:
            continue
        legs.append({"dir": d, "origin": a["price"], "extreme": b["price"],
                     "extreme_t": b["t"], "available_from": bars_ctx[b["confirm_index"]]["t"] + step_ctx})
    return legs


LADDER_DCA1H = ((0.5, 1), (0.618, 2), (0.786, 3))  # scara înghețată a lotului 6 (DCA-1H)


def mss_retrace(bars, p, ctx):
    """MSS după retragere (lotul 2): picior 4h -> retragere la `retrace` -> MSS 15m -> entry la open următor.

    Evenimentul MSS poartă stop_px structural (minimul retragerii ∓ 0,1×ATR15) și tp_px = extremul
    piciorului 4h. Setup-urile moarte (invalid/expirat/înlocuit) emit evenimente cu fails, fără trade.
    Totul cauzal: pivoturile 4h sunt folosite doar după confirmare; pivoturile 15m (k=2) doar confirmate.
    """
    bars_ctx = ctx["ctx_bars"]
    atr = features.atr(bars, 14)
    atr_ctx = features.atr(bars_ctx, 14)
    legs = _legs(bars_ctx, p["pivot_k_ctx"], p["min_leg_atr"], atr_ctx)
    piv15 = features.confirmed_pivots(bars, p["pivot_k_trig"])
    step = ctx["step"]
    events = []
    setup = None  # {leg, touched, retr_extreme, retr_idx, deadline_idx}
    li = 0

    def close_setup(i, reason):
        nonlocal setup
        if setup is not None:
            leg = setup["leg"]
            events.append(_ev(i, bars, leg["dir"], atr, [reason],
                              {"leg_origin": leg["origin"], "leg_extreme": leg["extreme"],
                               "touched": setup["touched"]}))
            setup = None

    for i in range(len(bars)):
        if i < p["min_idx"] or atr[i] is None:
            continue
        bar_close_t = bars[i]["t"] + step
        # activează picioarele nou-cunoscute (cel mai recent câștigă)
        while li < len(legs) and legs[li]["available_from"] <= bar_close_t:
            if setup is not None and legs[li]["extreme_t"] > setup["leg"]["extreme_t"]:
                close_setup(i, "setup_superseded")
            if setup is None:
                leg = legs[li]
                setup = {"leg": leg, "touched": False, "retr_extreme": None, "retr_idx": None,
                         "deadline_idx": i + p["expiry_bars"]}
                # retragerea poate fi deja în curs la confirmarea piciorului: o reconstruim din barele
                # 15m trecute (toate <= i, cauzal) de la extremul piciorului încoace
                d0 = leg["dir"]
                zone0 = leg["extreme"] - d0 * p["retrace"] * abs(leg["extreme"] - leg["origin"])
                for j in range(i + 1):
                    if bars[j]["t"] < leg["extreme_t"]:
                        continue
                    ext = bars[j]["l"] if d0 == 1 else bars[j]["h"]
                    if setup["retr_extreme"] is None or (ext < setup["retr_extreme"] if d0 == 1 else ext > setup["retr_extreme"]):
                        setup["retr_extreme"], setup["retr_idx"] = ext, j
                    if (bars[j]["l"] <= zone0) if d0 == 1 else (bars[j]["h"] >= zone0):
                        setup["touched"] = True
            li += 1
        if setup is None:
            continue
        leg, d = setup["leg"], setup["leg"]["dir"]
        height = abs(leg["extreme"] - leg["origin"])
        zone = leg["extreme"] - d * p["retrace"] * height
        # invalidare: close dincolo de originea piciorului
        if (bars[i]["c"] < leg["origin"]) if d == 1 else (bars[i]["c"] > leg["origin"]):
            close_setup(i, "setup_invalid")
            continue
        if i > setup["deadline_idx"]:
            close_setup(i, "setup_expired")
            continue
        # urmărire retragere (doar bare de la extremul piciorului încoace)
        if bars[i]["t"] >= leg["extreme_t"]:
            ext = bars[i]["l"] if d == 1 else bars[i]["h"]
            if setup["retr_extreme"] is None or (ext < setup["retr_extreme"] if d == 1 else ext > setup["retr_extreme"]):
                setup["retr_extreme"], setup["retr_idx"] = ext, i
            if not setup["touched"] and ((bars[i]["l"] <= zone) if d == 1 else (bars[i]["h"] >= zone)):
                setup["touched"] = True
        if not setup["touched"] or setup["retr_idx"] is None:
            continue
        # MSS: close dincolo de ultimul pivot opus confirmat format după extremul retragerii
        cand = [pv for pv in piv15 if pv["confirm_index"] <= i and pv["index"] > setup["retr_idx"]
                and pv["kind"] == ("high" if d == 1 else "low")]
        if not cand:
            continue
        swing = cand[-1]["price"]
        if (bars[i]["c"] > swing) if d == 1 else (bars[i]["c"] < swing):
            if p.get("entry_mode") == "ladder786":
                # Scară DCA (designul lui Mihai): MSS declanșează; intrări la întoarcere prin 0,5 / 0,618 / 0,786,
                # sume crescătoare 1/2/3; stop dincolo de origine; țintă extremul piciorului.
                # niveluri/ponderi: implicit scara DCA-1H (lotul 6); lotul 8 le declară în parametri (`ladder_levels`)
                levels = p.get("ladder_levels") or LADDER_DCA1H
                ladder = [(leg["extreme"] - d * r * height, w) for r, w in levels]
                stop_px = leg["origin"] - d * p["stop_buf_atr"] * atr[i]
                events.append(_ev(i, bars, d, atr, [],
                                  {"leg_origin": leg["origin"], "leg_extreme": leg["extreme"],
                                   "zone": zone, "ladder": ladder, "retr_extreme": setup["retr_extreme"],
                                   "mss_swing": swing},
                                  stop_px=stop_px, tp_px=leg["extreme"], ladder=ladder))
            elif p.get("entry_mode") == "limit786":
                # MSS declanșează setup-ul; intrarea se face DOAR când prețul se întoarce la nivelul 0,786.
                # Stop dincolo de originea piciorului (decizia lui Mihai, 14 decembrie 2026).
                level = leg["extreme"] - d * 0.786 * height
                stop_px = leg["origin"] - d * p["stop_buf_atr"] * atr[i]
                events.append(_ev(i, bars, d, atr, [],
                                  {"leg_origin": leg["origin"], "leg_extreme": leg["extreme"],
                                   "zone": zone, "level786": level, "retr_extreme": setup["retr_extreme"],
                                   "mss_swing": swing},
                                  stop_px=stop_px, tp_px=leg["extreme"], limit_px=level,
                                  limit_bars=p["limit_bars"]))
            else:
                stop_px = setup["retr_extreme"] - d * p["stop_buf_atr"] * atr[i]
                events.append(_ev(i, bars, d, atr, [],
                                  {"leg_origin": leg["origin"], "leg_extreme": leg["extreme"],
                                   "zone": zone, "retr_extreme": setup["retr_extreme"], "mss_swing": swing},
                                  stop_px=stop_px, tp_px=leg["extreme"]))
            setup = None
    return events, None


# -------------------------------------------------------------------------------------------------- lotul 7
# Confluență PB6 × DCA-1H (brief lot 7, 16 decembrie 2026): builder-ul DCA-1H (`mss_retrace`, neschimbat) +
# o poartă pe starea PB6 (`backtests.pb6.signals.detect` / `backtests.pb6.sim.process`, refolosite, nu rescrise).

INF_MS = float("inf")


def _pb6_main():
    """Varianta PB6 principală înghețată (canale 20/10, filtru EMA200) — import leneș (evită ciclul de importuri)."""
    from backtests.pb6.run import VARIANTS
    return VARIANTS["main"]


def pb6_state(bars_ctx):
    """Seria de stare PB6 pe bare 4h închise (cauzală): {"positions": [(dir, entry_ts, exit_ts)], "events": [(dir, close_ts)]}.

    - `positions`: trade-urile PB6 principale (`backtests.pb6.sim.process`, evaluare de la prima bară a seriei,
      poziție goală la start). Interval [entry_ts, exit_ts): entry_ts = open-ul barei de după semnal (= close-ul
      barei de semnal, cunoscut atunci); exit_ts = închiderea barei 4h în care stopul e atins (stopul intrabar e
      cunoscut abia la închiderea barei) sau open-ul barei de după semnalul de canal. O poziție încă deschisă la
      capătul datelor (`period_end` fără semnal de ieșire pe ultima bară) are exit_ts = +inf: la orice T din date
      ea e deschisă — exact ce se vede pe seria completă.
    - `events`: breakout-uri brute `detect` care trec filtrul EMA200 (`ema_ok`), indiferent de poziția PB6;
      close_ts = t + 4h (momentul în care evenimentul e cunoscut).
    Nicio informație după T nu intră în starea la T: fiecare element e cunoscut la timestamp-ul lui (test de
    trunchiere în tests/test_search_lot7.py).
    """
    from backtests.pb6 import signals as pb6s, sim as pb6sim
    v = _pb6_main()
    step = pb6s.H4_MS
    _, trades = pb6sim.process("PB6", bars_ctx, [], v, 0, None)
    positions = []
    for t in trades:
        ex = t["exit_ts"]
        if t["period_end"] and not pb6s.exit_signal(bars_ctx, len(bars_ctx) - 1, t["dir"], v["n_exit"]):
            ex = INF_MS
        positions.append((t["dir"], t["entry_ts"], ex))
    ema, atr = pb6s.indicators(bars_ctx)
    events = [(e["dir"], e["t"] + step) for e in pb6s.detect(bars_ctx, v["n_entry"], ema, atr) if e["ema_ok"]]
    return {"positions": positions, "events": events}


def pb6_gate_ok(state, gate, d, T, window_ms=None):
    """Poarta de confluență la momentul T (close-ul barei 1h de MSS) pentru direcția d.

    "pb6_position" (CF1): o poziție PB6 de direcție d cu entry_ts <= T < exit_ts.
    "pb6_event" (CF2/CF3): un eveniment brut PB6 `ema_ok` de direcție d închis în (T − fereastră, T]
    (24h = 6 bare 4h; 7 zile = 42 bare 4h; bara care se închide exact la T contează).
    """
    if gate == "pb6_position":
        return any(pd == d and en <= T < ex for pd, en, ex in state["positions"])
    if gate == "pb6_event":
        return any(ed == d and T - window_ms < ct <= T for ed, ct in state["events"])
    raise ValueError(f"poartă necunoscută: {gate}")


def mss_retrace_cf(bars, p, ctx):
    """DCA-1H (`mss_retrace`, identic cu lotul 6) + poarta de confluență PB6 pe evenimentele de armare.

    Doar evenimentele de armare (scară, fără `fails`) trec prin poartă; setup-urile moarte rămân ca în lotul 6.
    O armare respinsă primește `gated=True` (motorul o jurnalizează `confluence_gate`; nu înființează scară,
    nu blochează poziția, nu înlocuiește scara vie). Cu `cf_gate` absent/None builder-ul e exact `mss_retrace`.
    """
    events, exit_fn = mss_retrace(bars, p, ctx)
    gate = p.get("cf_gate")
    if not gate:
        return events, exit_fn
    state = pb6_state(ctx["ctx_bars"])
    window_ms = p.get("cf_window_h", 0) * HOUR_MS
    for ev in events:
        if not ev.get("ladder") or ev["fails"]:
            continue
        T = ev["t"] + ctx["step"]
        ok = pb6_gate_ok(state, gate, ev["dir"], T, window_ms)
        ev["info"]["cf_gate"] = gate
        ev["info"]["cf_ok"] = ok
        if not ok:
            ev["gated"] = True
    return events, exit_fn


BUILDERS = {
    "mss_retrace_cf": mss_retrace_cf,
    "donchian": donchian, "ma_cross": ma_cross, "tsmom": tsmom, "squeeze": squeeze,
    "atr_expansion": atr_expansion, "rsi_reversal": rsi_reversal, "bb_reversion": bb_reversion,
    "vwap_reversion": vwap_reversion, "funding_extreme": funding_extreme, "mss_retrace": mss_retrace,
    "funding_momloss": funding_momloss, "london_breakout": london_breakout, "ny_momentum": ny_momentum,
}
