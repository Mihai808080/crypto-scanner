"""Simulare PB3: porți, rezolvare trade (TP1 la mijloc, TP2 la granița opusă −10%), jurnal orb.

Convenții (aceleași ca PB2 pentru comparabilitate): intrare full + ieșiri pe
fracțiuni ⇒ 2 leg-uri de fee; slippage 0,02%/leg fix; funding = −dir·Σrate/slPct.
Interpretări scrise înainte de rezultate:

- R = distanța entry→stop inițial. R brut = 0,5·R(TP1) + rest·R(ieșire).
- Ordinea pe bară: SL (curent) câștigă la atingere dublă; TP1 doar dacă bara
  nu atinge SL. SL mutat la entry după TP1 se aplică de la bara URMĂTOARE
  (ca în PB2 / journal2.resolve_row) — pe bara de intrare low/high atinge
  oricum open-ul, deci aplicarea imediată ar anula orice TP1 de pe bara 1.
- Time-stop: la închiderea celei de-a 48-a bare M15 (inclusiv bara de intrare).
- Dacă entry-ul e deja la/dincolo de mijlocul range-ului în direcția
  profitului, TP1 nu mai e un nivel de profit executabil ⇒ semnal suprimat
  (`tp1_behind_entry`); brief-ul nu definește cazul.
- Funding: real doar dacă entry ≥ primul settle din istoricul MEXC; înainte
  se folosește estimarea `journal2._funding_r` cu rata mediană a simbolului
  (marcată funding_est=True și numărată în raport).
"""

from statistics import median

import features
import journal2

from . import signals

FEE = 0.0005
SLIP = 0.0002
COST_GATE_R = 0.25
MIN_STOP_PCT = 0.0015
STOP_BUF_ATR = 0.1
TIME_STOP_BARS = 48
TP2_BACK = 0.10
M15_MS = 15 * 60 * 1000

REASONS = ("range_invalid", "no_reclaim", "breakout", "cvd_missing", "cvd_contra", "stop_too_tight",
           "cost", "open_trade", "invalid_risk", "tp1_behind_entry", "no_entry_bar", "unresolved_end")


def funding_r(d, entry_ts, exit_ts, funding, sl_pct):
    """(funding_R, estimat?). Real dacă istoricul acoperă intrarea, altfel estimare declarată."""
    if funding and entry_ts >= funding[0]["settleTime"]:
        return journal2._funding_r({"dir": d}, entry_ts, exit_ts, funding, sl_pct)
    rate = median(f["fundingRate"] for f in funding) if funding else None
    return journal2._funding_r({"dir": d, "context": {"funding_rate": rate}}, entry_ts, exit_ts, [], sl_pct)


def resolve_trade(d, bars, e, sl, tp1, tp2, funding, fee=FEE, slip=SLIP, time_stop=TIME_STOP_BARS):
    """Rezolvă un trade intrat la open-ul barei e; None dacă datele se termină înainte."""
    entry = bars[e]["o"]
    risk_px = abs(entry - sl)
    sl_pct = risk_px / entry
    cur_sl, tp1hit, banked, rem = sl, False, 0.0, 1.0
    reason = px = exit_idx = None
    for n_b, m in enumerate(range(e, len(bars)), start=1):
        b = bars[m]
        hit_sl = b["l"] <= cur_sl if d == 1 else b["h"] >= cur_sl
        hit_tp1 = b["h"] >= tp1 if d == 1 else b["l"] <= tp1
        hit_tp2 = b["h"] >= tp2 if d == 1 else b["l"] <= tp2
        if not tp1hit and hit_tp1 and not hit_sl:
            tp1hit, banked, rem = True, 0.5 * d * (tp1 - entry) / risk_px, 0.5
        if hit_sl:
            reason, px = ("BE" if tp1hit and cur_sl == entry else "SL"), cur_sl
        elif hit_tp2:
            reason, px = "TP2", tp2
        elif n_b >= time_stop:
            reason, px = "TIME", b["c"]
        if reason:
            exit_idx = m
            break
        if tp1hit:
            cur_sl = entry
    if reason is None:
        return None
    r_gross = banked + rem * d * (px - entry) / risk_px
    fee_r, slip_r = 2 * fee / sl_pct, 2 * slip / sl_pct
    entry_ts, exit_ts = bars[e]["t"], bars[exit_idx]["t"] + M15_MS
    f_r, f_est = funding_r(d, entry_ts, exit_ts, funding, sl_pct)
    mfe, mae = journal2._excursions(d, entry, risk_px, bars[e:exit_idx + 1])
    return {"entry": entry, "entry_ts": entry_ts, "exit_idx": exit_idx, "exit_ts": exit_ts,
            "exit_reason": reason, "exit_px": px, "tp1_hit": tp1hit, "sl_pct": sl_pct,
            "r_gross": r_gross, "fee_r": fee_r, "slip_r": slip_r, "funding_r": f_r,
            "funding_est": f_est, "r_net": r_gross - fee_r - slip_r + f_r, "mfe_r": mfe, "mae_r": mae}


def build_events(bars, bars4h, reg4, variant):
    """Evenimentele detectorului pentru o variantă (granițe 1 sau ≥2 atingeri)."""
    ctx = signals.range_context(bars4h, reg4, two_touch=variant["two_touch"])
    k15 = signals.h4_index(bars, bars4h)
    atr15 = features.atr(bars, 14)
    return signals.detect(bars, k15, ctx, atr15, cvd_window=variant["cvd_window"])


def process_events(symbol, bars, events, funding, variant, eval_start_ms, eval_end_ms=None):
    """Porți + simulare peste evenimente: (jurnal complet, trade-uri). Evenimentele
    dinainte de eval_start sunt doar încălzire; cele de după eval_end nu se evaluează."""
    log, trades, open_until = [], [], -1
    for ev in events:
        if ev["t"] < eval_start_ms or (eval_end_ms is not None and ev["t"] >= eval_end_ms):
            continue
        d, i = ev["dir"], ev["i"]
        reasons = [] if ev["outcome"] == "reclaim" else [ev["outcome"]]
        row = {"sym": symbol, "t": ev["t"], "dir": d, "side": ev["side"], "outcome": ev["outcome"],
               "upper": ev["upper"], "lower": ev["lower"], "atr4": ev["atr4"],
               "cvd_delta": ev["cvd_delta"], "entry": None, "stop": None, "sl_pct": None,
               "cost_r": None, "reasons": reasons, "traded": False}
        log.append(row)
        if ev["outcome"] != "reclaim":
            continue
        if variant["cvd"]:
            if ev["cvd_delta"] is None:
                reasons.append("cvd_missing")
            elif ev["cvd_delta"] * d <= 0:
                reasons.append("cvd_contra")
        e = i + 1
        stop = (ev["ext"] + STOP_BUF_ATR * ev["atr15"]) if d == -1 else (ev["ext"] - STOP_BUF_ATR * ev["atr15"])
        row["stop"] = stop
        mid = (ev["upper"] + ev["lower"]) / 2
        height = ev["upper"] - ev["lower"]
        tp2 = (ev["lower"] + TP2_BACK * height) if d == -1 else (ev["upper"] - TP2_BACK * height)
        if e >= len(bars):
            reasons.append("no_entry_bar")
        else:
            entry = bars[e]["o"]
            row["entry"] = entry
            risk = (entry - stop) * d
            if risk <= 0:
                reasons.append("invalid_risk")
            else:
                row["sl_pct"] = risk / entry
                row["cost_r"] = features.cost_r(2 * SLIP, FEE, row["sl_pct"])
                if row["sl_pct"] < MIN_STOP_PCT:
                    reasons.append("stop_too_tight")
                if row["cost_r"] > COST_GATE_R:
                    reasons.append("cost")
                if d * (mid - entry) <= 0:
                    reasons.append("tp1_behind_entry")
        if i < open_until:
            reasons.append("open_trade")
        if reasons:
            continue
        res = resolve_trade(d, bars, e, stop, mid, tp2, funding)
        if res is None:
            reasons.append("unresolved_end")
            continue
        open_until = res["exit_idx"]
        row["traded"] = True
        trades.append(dict(res, sym=symbol, dir=d, side=ev["side"], sig_ts=ev["t"], tp1=mid, tp2=tp2,
                           cvd_delta=ev["cvd_delta"]))
    return log, trades
