"""Simulare PB2: porți, rezolvare trade, jurnal orb complet.

Rezolvarea e adaptarea `journal2.resolve_row` (neatins) la TP2 = pool de
lichiditate: aceeași ordine de evenimente pe bară (SL câștigă la atingere
dublă; TP1 doar dacă bara nu atinge și SL), aceeași convenție de costuri
(intrare full + ieșiri pe fracțiuni => 2 leg-uri totale). Diferențe, toate
deliberate: (1) TP2 = pool/3R, nu 3R fix; (2) time-stop 24 bare, nu 6;
(3) slippage separat de fee în descompunere; (4) funding ancorat la
închiderea barei de ieșire (nu la deschiderea ei).
"""

import features
import journal2
import sfp

from . import signals

FEE = 0.0005          # per leg (CLAUDE.md / scanner.FEE_PER_SIDE)
SLIP = 0.0002         # per leg, fix documentat (spread istoric indisponibil)
COST_GATE_R = 0.25
TP1_R = 1.5
TP2_FALLBACK_R = 3.0
TIME_STOP_BARS = 24
LIQ_WINDOW = 400      # bare M15 date nivelurilor de lichiditate (cauzal, determinist)
M15_MS = 15 * 60 * 1000

REASONS = ("regime", "cvd_missing", "cvd_contra", "cost", "open_trade",
           "invalid_risk", "no_entry_bar", "unresolved_end")


def pick_tp2(bars, e, d, entry, risk_px, round_step):
    """(tp2, sursa): cel mai apropiat pool opus dincolo de entry, altfel 3R.

    Nivelurile vin din liquidity_levels pe o fereastră de LIQ_WINDOW bare
    ce se termină la bara semnalului (barele < e). Pool mai aproape de
    1,5R => 3R (brief §3).
    """
    lo = max(0, e - LIQ_WINDOW)
    levels = features.liquidity_levels(bars[lo:e + 1], e - lo, round_step)
    if d == 1:
        cands = [lv["p"] for lv in levels if lv["side"] == "high" and lv["p"] > entry]
        pool = min(cands) if cands else None
    else:
        cands = [lv["p"] for lv in levels if lv["side"] == "low" and lv["p"] < entry]
        pool = max(cands) if cands else None
    fallback = entry + d * TP2_FALLBACK_R * risk_px
    if pool is None or abs(pool - entry) < TP1_R * risk_px:
        return fallback, "3R"
    return pool, "pool"


def resolve_trade(d, bars, e, sl, tp2, funding, fee=FEE, slip=SLIP,
                  time_stop=TIME_STOP_BARS, funding_fn=None):
    """Rezolvă un trade intrat la open-ul barei e. None dacă datele se termină.

    Întoarce dict cu R brut, costuri (fee/slip/funding în R) și R net.
    `funding_fn(d, entry_ts, exit_ts, funding, sl_pct) -> (R, estimat?)` e opțional
    (PB2b: convenția PB3–PB6, estimare marcată înainte de primul settle);
    implicit rămâne `journal2._funding_r`, deci PB2 e neschimbat.
    """
    entry = bars[e]["o"]
    risk_px = abs(entry - sl)
    sl_pct = risk_px / entry
    tp1 = entry + d * TP1_R * risk_px
    tp1hit, banked, rem = False, 0.0, 1.0
    reason = px = exit_idx = None
    for n_b, m in enumerate(range(e, len(bars)), start=1):
        b = bars[m]
        hit_sl = b["l"] <= sl if d == 1 else b["h"] >= sl
        hit_tp1 = b["h"] >= tp1 if d == 1 else b["l"] <= tp1
        hit_tp2 = b["h"] >= tp2 if d == 1 else b["l"] <= tp2
        if not tp1hit and hit_tp1 and not hit_sl:
            tp1hit, banked, rem = True, 0.5 * TP1_R, 0.5
        if hit_sl:
            reason, px = "SL", sl
        elif hit_tp2:
            reason, px = "TP2", tp2
        elif n_b >= time_stop:
            reason, px = "TIME", b["c"]
        if reason:
            exit_idx = m
            break
    if reason is None:
        return None
    r_gross = banked + rem * d * (px - entry) / risk_px
    fee_r = 2 * fee / sl_pct
    slip_r = 2 * slip / sl_pct
    entry_ts = bars[e]["t"]
    exit_ts = bars[exit_idx]["t"] + M15_MS
    if funding_fn is not None:
        f_r, f_est = funding_fn(d, entry_ts, exit_ts, funding, sl_pct)
    else:
        f_r, f_est = journal2._funding_r({"dir": d, "context": {}}, entry_ts, exit_ts,
                                         funding, sl_pct)
    mfe, mae = journal2._excursions(d, entry, risk_px, bars[e:exit_idx + 1])
    return {"entry": entry, "entry_ts": entry_ts, "exit_idx": exit_idx,
            "exit_ts": exit_ts, "exit_reason": reason, "exit_px": px,
            "tp1": tp1, "tp1_hit": tp1hit, "sl_pct": sl_pct,
            "r_gross": r_gross, "fee_r": fee_r, "slip_r": slip_r,
            "funding_r": f_r, "funding_est": f_est,
            "r_net": r_gross - fee_r - slip_r + f_r, "mfe_r": mfe, "mae_r": mae}


def run_symbol(symbol, bars, bars4h, funding, variant, eval_start_ms, reg4=None,
               funding_fn=None):
    """Rulează PB2 pe un simbol: întoarce (jurnal_semnale, trade-uri).

    Jurnalul conține FIECARE semnal de după eval_start (cele dinainte sunt
    doar încălzire), cu lista completă de motive de suprimare.
    """
    regimes = signals.regime_series(bars, bars4h, reg4)
    sigs = signals.detect_signals(bars, regimes, cvd_window=variant["cvd_window"],
                                  allow_choch=variant["choch"])
    step = sfp.ROUND_STEP.get(symbol, 1.0)
    log, trades = [], []
    open_until = -1
    for s in sigs:
        if s["t"] < eval_start_ms:
            continue
        d, i = s["dir"], s["i"]
        reasons = []
        want = "trend_up" if d == 1 else "trend_down"
        if s["regime"] != want:
            reasons.append("regime")
        if s["cvd_delta"] is None:
            reasons.append("cvd_missing")
        elif s["cvd_delta"] * d <= 0:
            reasons.append("cvd_contra")
        e = i + 1
        entry = sl_pct = cost = None
        if e >= len(bars):
            reasons.append("no_entry_bar")
        else:
            entry = bars[e]["o"]
            risk = (entry - s["inval"]) * d
            if risk <= 0:
                reasons.append("invalid_risk")
            else:
                sl_pct = risk / entry
                cost = features.cost_r(2 * SLIP, FEE, sl_pct)
                if cost > COST_GATE_R:
                    reasons.append("cost")
        if i < open_until:
            reasons.append("open_trade")
        row = {"sym": symbol, "t": s["t"], "dir": d, "kind": s["kind"],
               "regime": s["regime"], "cvd_delta": s["cvd_delta"],
               "depth": s["depth"], "entry": entry, "inval": s["inval"],
               "sl_pct": sl_pct, "cost_r": cost, "reasons": list(reasons),
               "traded": False}
        if not reasons:
            tp2, src = pick_tp2(bars, e, d, entry, abs(entry - s["inval"]), step)
            res = resolve_trade(d, bars, e, s["inval"], tp2, funding, funding_fn=funding_fn)
            if res is None:
                row["reasons"].append("unresolved_end")
            else:
                open_until = res["exit_idx"]
                row["traded"] = True
                trades.append(dict(res, sym=symbol, dir=d, kind=s["kind"],
                                   sig_ts=s["t"], tp2=tp2, tp2_src=src,
                                   cvd_delta=s["cvd_delta"], regime=s["regime"]))
        log.append(row)
    return log, trades
