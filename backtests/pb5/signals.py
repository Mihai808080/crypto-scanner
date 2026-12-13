"""Detector PB5 (crowding fade: funding extrem + sweep/reclaim pe pivoturi 4h) — cauzal.

Regulile sunt cele din docs/briefs/PB5-backtest.md §3. Interpretările alese
acolo unde brief-ul lasă loc (scrise înainte de rezultate):

- Percentila de funding la settle-ul j = fracția ratelor <= rata j în ultimele
  540 de settle-uri reale (inclusiv j); definită doar de la al 540-lea settle.
  Cunoscută după settle: se aplică barelor M15 cu `t >= settleTime`.
- Episod de aglomerare: începe la primul settle cu percentila >= prag de intrare
  (95% long / 5% short; 90%/10% în varianta (b)); se termină la al 3-lea settle
  consecutiv în afara benzii (<90% long, >10% short — pragurile de ieșire nu
  se schimbă în varianta (b)). Intervalul activ al episodului e
  [settle_start, settle_end): barele cu t >= settle_end nu mai fac parte din el.
  Dacă la settle-ul care închide un episod percentila e deja extremă în
  direcția opusă, începe imediat un episod nou.
- Swing de referință = ultimul pivot 4h (k=3) CONFIRMAT, cunoscut după închiderea
  barei 4h de confirmare (ca în PB3: `h4_index` = ultima bară 4h închisă
  înainte de deschiderea barei M15).
- Sweep/reclaim ca în PB3: sweep = high > swing_high×1,0005 (mirror pentru
  low); fereastra = bara de sweep + următoarele 2; în fereastră close >
  nivel×1,0005 ⇒ `breakout` (episodul rămâne activ, trigger-ul curent invalidat,
  loghat); close < nivel ⇒ `reclaim` (semnal); a 3-a bară fără niciuna ⇒
  `no_reclaim`. Nivelul se îngheață la bara de sweep.
- Sweep proaspăt: o latură e „armată” doar dacă o bară anterioară a închis
  în interior (close < nivel pentru high, > pentru low); o bară care închide
  dincolo de nivel×(1±0,05%) dezarmează latura (continuare, nu sweep nou),
  la fel breakout/no_reclaim. Armarea se urmărește pe TOATE barele, nu doar în
  episod — altfel prima bară din episod ar număra continuarea unui breakout
  mai vechi drept sweep. (Strângere față de PB3, declarată.)
- Trigger doar dacă episodul de aglomerare corespunzător e activ la bara de
  sweep ȘI la bara de reclaim (altfel `episode_ended`, loghat).
- Un `reclaim` consumă episodul (un singur trade per episod), indiferent dacă
  trade-ul e apoi suprimat de porți (jurnal orb, ca armarea din PB4);
  `breakout`/`no_reclaim`/`episode_ended` NU consumă episodul.
- Extremul sweep-ului = max(high)/min(low) de la prima bară de sweep până la
  reclaim inclusiv.

Toată starea merge doar înainte: evenimentele poartă indicele barei la care
devin cunoscute (`i`), deci seria trunchiată (bare ȘI settle-uri <= T) dă
aceleași evenimente pentru i <= T-1 (verificat în teste).
"""

from collections import defaultdict

import features

PCT_WINDOW = 540
ENTER_HI, ENTER_LO = 0.95, 0.05
EXIT_HI, EXIT_LO = 0.90, 0.10
EXIT_N = 3
K_PIVOT = 3
SWEEP_PCT = 0.0005
RECLAIM_WIN = 2
H4_MS = 4 * 3600 * 1000
SETTLE_MS = 8 * 3600 * 1000


def h4_index(bars15, bars4h):
    """Indicele ultimei bare 4h închise înainte de fiecare bară M15 (−1 dacă nu există)."""
    out, k = [], -1
    for b in bars15:
        while k + 1 < len(bars4h) and bars4h[k + 1]["t"] + H4_MS <= b["t"]:
            k += 1
        out.append(k)
    return out


def funding_percentiles(rates, window=PCT_WINDOW):
    """out[j] = #{m în (j-window, j]: rate[m] <= rate[j]} / window; None înainte de j = window-1.

    Rang cauzal: depinde doar de rates[:j+1].
    """
    out = [None] * len(rates)
    for j in range(window - 1, len(rates)):
        cur = rates[j]
        out[j] = sum(1 for x in rates[j - window + 1:j + 1] if x <= cur) / window
    return out


def tie_count(rates, j, window=PCT_WINDOW):
    """Câte rate din fereastra (j-window, j] sunt IDENTICE cu rata j (inclusiv ea). Diagnostic descriptiv:
    cu rang ≤, o rată aflată pe un mod saturat (ex. baza 0,0001) primește percentilă mare fără a fi un extrem."""
    return sum(1 for x in rates[max(0, j - window + 1):j + 1] if x == rates[j])


def funding_episodes(settles, pcts, enter_hi=ENTER_HI, enter_lo=ENTER_LO, exit_hi=EXIT_HI,
                     exit_lo=EXIT_LO, exit_n=EXIT_N):
    """Episoade de aglomerare: [{crowd (+1 long / −1 short), j_start, t_start, t_end (None = deschis),
    pct_start, fired, setups}]. `settles` = timpii settle-urilor; `pcts` din `funding_percentiles`."""
    eps, cur, out_run = [], None, 0
    for j, p in enumerate(pcts):
        if p is None:
            continue
        if cur is not None:
            out_band = p < exit_hi if cur["crowd"] == 1 else p > exit_lo
            out_run = out_run + 1 if out_band else 0
            if out_run >= exit_n:
                cur["t_end"] = settles[j]
                cur, out_run = None, 0
        if cur is None:
            crowd = 1 if p >= enter_hi else (-1 if p <= enter_lo else 0)
            if crowd:
                cur = {"crowd": crowd, "j_start": j, "t_start": settles[j], "t_end": None,
                       "pct_start": p, "fired": False, "setups": 0}
                eps.append(cur)
                out_run = 0
    return eps


def pivot_context(bars4h, k=K_PIVOT):
    """Per bară 4h: {hi, lo} = ultimul pivot confirmat (preț), cunoscut după închiderea ei."""
    by_conf = defaultdict(list)
    for p in features.confirmed_pivots(bars4h, k):
        by_conf[p["confirm_index"]].append(p)
    hi = lo = None
    out = []
    for i in range(len(bars4h)):
        for p in by_conf.get(i, ()):
            if p["kind"] == "high":
                hi = p["price"]
            else:
                lo = p["price"]
        out.append({"hi": hi, "lo": lo})
    return out


def detect(bars, k15, ctx, atr15, funding, enter_hi=ENTER_HI, enter_lo=ENTER_LO, window=PCT_WINDOW):
    """Evenimente brute PB5 + episoade (indiferent de porți). Întoarce (events, episodes).

    Event: {i, t, i_sweep, side, dir, outcome, level, ext, atr15, pct, rate, crowd, ep_t_start}; outcome ∈
    {reclaim, breakout, no_reclaim, episode_ended}; `t` = bara la care devine cunoscut. Doar `reclaim`
    e tranzacționabil (entry la open-ul barei i+1). `funding` = [{settleTime, fundingRate}] sortat.
    """
    ts = [f["settleTime"] for f in funding]
    rates = [f["fundingRate"] for f in funding]
    pcts = funding_percentiles(rates, window)
    eps = funding_episodes(ts, pcts, enter_hi, enter_lo)
    events = []
    active = {"upper": None, "lower": None}
    armed = {"upper": True, "lower": True}
    j = -1        # ultimul settle cu settleTime <= t
    e_ix = 0      # pointer în episoade (non-suprapuse, ordonate)

    def ep_at(t):
        nonlocal e_ix
        while e_ix < len(eps) and eps[e_ix]["t_end"] is not None and eps[e_ix]["t_end"] <= t:
            e_ix += 1
        if e_ix < len(eps) and eps[e_ix]["t_start"] <= t:
            return eps[e_ix]
        return None

    for i, b in enumerate(bars):
        while j + 1 < len(ts) and ts[j + 1] <= b["t"]:
            j += 1
        k = k15[i]
        if k < 0:
            continue
        ep = ep_at(b["t"])
        for side in ("upper", "lower"):
            up = side == "upper"
            st = active[side]
            lvl = ctx[k]["hi"] if up else ctx[k]["lo"]
            if st is None:
                if lvl is None:
                    continue
                swept = b["h"] > lvl * (1 + SWEEP_PCT) if up else b["l"] < lvl * (1 - SWEEP_PCT)
                crowd_ok = ep is not None and not ep["fired"] and ep["crowd"] == (1 if up else -1)
                if not (swept and armed[side] and crowd_ok):
                    if (b["c"] < lvl) if up else (b["c"] > lvl):
                        armed[side] = True
                    elif (b["c"] > lvl * (1 + SWEEP_PCT)) if up else (b["c"] < lvl * (1 - SWEEP_PCT)):
                        armed[side] = False
                    continue
                ep["setups"] += 1
                st = {"i_sweep": i, "side": side, "dir": -1 if up else 1, "level": lvl,
                      "ext": b["h"] if up else b["l"], "ep": ep}
                active[side] = st
            else:
                st["ext"] = max(st["ext"], b["h"]) if up else min(st["ext"], b["l"])
            lvl = st["level"]
            beyond = b["c"] > lvl * (1 + SWEEP_PCT) if up else b["c"] < lvl * (1 - SWEEP_PCT)
            inside = b["c"] < lvl if up else b["c"] > lvl
            ev = None
            if ep is not st["ep"]:
                ev = "episode_ended"
            elif beyond:
                ev = "breakout"
            elif inside:
                ev = "reclaim"
            elif i - st["i_sweep"] >= RECLAIM_WIN:
                ev = "no_reclaim"
            if ev:
                active[side] = None
                armed[side] = ev == "reclaim" or (ev == "episode_ended" and inside)
                if ev == "reclaim":
                    st["ep"]["fired"] = True
                events.append({"i": i, "t": b["t"], "i_sweep": st["i_sweep"], "side": side, "dir": st["dir"],
                               "outcome": ev, "level": lvl, "ext": st["ext"], "atr15": atr15[i],
                               "pct": pcts[j] if j >= 0 else None, "rate": rates[j] if j >= 0 else None,
                               "ties": tie_count(rates, j, window) if j >= 0 else None,
                               "crowd": st["ep"]["crowd"], "ep_t_start": st["ep"]["t_start"]})
    events.sort(key=lambda e: (e["i"], e["dir"]))
    return events, eps
