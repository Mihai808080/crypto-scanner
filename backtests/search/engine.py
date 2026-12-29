"""Motor generic SEARCH: porți, intrare executabilă (open-ul barei următoare / limit cu simulare de fill),
stop, ieșire, o poziție per simbol, jurnal orb complet.

Convenții (identice cu PB2–PB6 unde există; restul scrise în registru înainte de OOS):

- Decizia se ia la închiderea barei i; intrare taker la open-ul barei i+1 (+ slippage). R = distanța la stop
  = stop_mult × ATR(14) de la bara de semnal; stop = entry ∓ R.
- Pe fiecare bară m >= e (inclusiv bara de intrare), în ordine, cu SL-first (worst case):
  1) stop intrabar (low <= stop long / high >= stop short) → ieșire la stop;
  2) țintă TP (dacă evenimentul are `tp_px`): atinsă (taker: high >= tp) sau trecută STRICT (maker: high > tp)
     → ieșire la tp (fără îmbunătățire de preț);
  3) `exit_fn(m, d)` (semnal de ieșire pe bara închisă m) sau time-stop (`max_bars` bare deținute, bara de intrare
     inclusă) → ieșire la open-ul barei m+1 (taker). Fără bara m+1 → PERIOD_END la close-ul barei m.
- Model maker (doar când ipoteza îl declară): intrare cu ordin limit la `limit_px`, valabil DOAR pe bara i+1.
  Dacă open-ul barei e deja de partea marketabilă a limitei → fill la open ca TAKER (selecție adversă declarată);
  altfel fill la limită DOAR dacă prețul o trece strict (low < limit pentru long); altfel `no_fill` (loghat).
  Pe bara de fill se evaluează doar stopul (worst case), nu și ținta. TP maker: fee maker, fără slippage;
  stop/semnal/time: taker + slippage.
- Costuri: taker FEE=0,05%/leg + SLIP=0,02%/leg; maker MAKER_FEE=0,02%/leg (ipoteză neverificată pe contul real).
  R net = brut − fee_r − slip_r + funding_r (funding real MEXC unde există, altfel estimare marcată).
- Scară DCA (`resolve_ladder`), de la 29 dec. 2026: toate câmpurile R sunt în BANI pe riscul TOTAL alocat al
  scării (Σ pe TOATE nivelurile w·|nivel − stop|; `backtests/money.py`), nu pe partea umplută. R-ul vechi, pe
  partea umplută, rămâne în `r_net_filled` / `r_gross_filled` doar pentru comparație.
- Porți (toate se acumulează în jurnal): filtrele evenimentului (`filter:<nume>`), `no_entry_bar`,
  `stop_too_tight` (< 0,15%), `cost` (cost_R de poartă > 0,25), `bad_geometry` (țintă de partea greșită),
  `position_open`, `no_fill`.
- Poarta de confluență (lotul 7): un eveniment de armare cu `gated=True` primește motivul `confluence_gate`
  ÎNAINTE de logica de poziție — nu se verifică `position_open` pentru el, nu înființează scară/limit și nu
  contează ca „setup următor” pentru înlocuirea (SUPERSEDED) unei scări vii. Fără evenimente `gated`
  comportamentul e identic cu loturile 1–6.
- `reenter_at_exit_open`: dacă True, un semnal poate intra la același open la care iese poziția anterioară
  (stop-and-reverse); dacă False (ca PB6), semnalul de pe o bară < exit_idx e `position_open`.
"""

import features
from backtests import money
from backtests.pb3 import sim as s3

from . import signals

FEE, SLIP = s3.FEE, s3.SLIP
MAKER_FEE = 0.0002
COST_GATE_R = s3.COST_GATE_R
MIN_STOP_PCT = s3.MIN_STOP_PCT

REASONS = ("filter", "no_entry_bar", "stop_too_tight", "cost", "bad_geometry", "position_open", "no_fill",
           "confluence_gate")


def gate_cost_r(model, sl_pct):
    """cost_R de poartă (convenția PB3–PB6 pentru taker; analog pentru maker)."""
    if model == "maker":
        return (MAKER_FEE + FEE + SLIP) / sl_pct
    return features.cost_r(2 * SLIP, FEE, sl_pct)


def true_cost_r(model, sl_pct):
    """Cost rotund complet în R, scenariul pesimist de ieșire (taker + slippage pe leg-ul de ieșire)."""
    leg_in = MAKER_FEE if model == "maker" else (FEE + SLIP)
    return (leg_in + FEE + SLIP) / sl_pct


def entry_fill(d, b, limit_px):
    """Simulare fill pentru ordin limit pe bara b: (preț, tip) sau None. Tip: 'maker' | 'marketable'."""
    if d == 1:
        if b["o"] <= limit_px:
            return b["o"], "marketable"
        return (limit_px, "maker") if b["l"] < limit_px else None
    if b["o"] >= limit_px:
        return b["o"], "marketable"
    return (limit_px, "maker") if b["h"] > limit_px else None


def resolve(d, bars, e, risk_px, entry_px, entry_kind, hyp, tp_px, exit_fn, funding):
    step = hyp["step"]
    maker_model = hyp["cost_model"] == "maker"
    max_bars = hyp.get("max_bars")
    stop = entry_px - d * risk_px
    sl_pct = risk_px / entry_px
    reason = px = exit_idx = exit_ts = None
    exit_kind, period_end = "taker", False
    limit_filled = entry_kind == "maker"
    for m in range(e, len(bars)):
        b = bars[m]
        if (b["l"] <= stop) if d == 1 else (b["h"] >= stop):
            reason, px, exit_idx, exit_ts = "STOP", stop, m, b["t"] + step
            break
        if tp_px is not None and not (limit_filled and m == e):
            if d == 1:
                hit = (b["h"] > tp_px) if maker_model else (b["h"] >= tp_px)
            else:
                hit = (b["l"] < tp_px) if maker_model else (b["l"] <= tp_px)
            if hit:
                reason, px, exit_idx, exit_ts = "TP", tp_px, m, b["t"] + step
                exit_kind = "maker" if maker_model else "taker"
                break
        sig = exit_fn is not None and exit_fn(m, d)
        timed = bool(max_bars) and (m - e + 1) >= max_bars
        if sig or timed:
            if m + 1 < len(bars):
                reason = "SIGNAL" if sig else "TIME"
                px, exit_idx, exit_ts = bars[m + 1]["o"], m + 1, bars[m + 1]["t"]
            else:
                reason, px, exit_idx, exit_ts, period_end = "PERIOD_END", b["c"], m, b["t"] + step, True
            break
    if reason is None:
        m = len(bars) - 1
        reason, px, exit_idx, exit_ts, period_end = "PERIOD_END", bars[m]["c"], m, bars[m]["t"] + step, True
    fee_in, slip_in = (MAKER_FEE, 0.0) if entry_kind == "maker" else (FEE, SLIP)
    fee_out, slip_out = (MAKER_FEE, 0.0) if exit_kind == "maker" else (FEE, SLIP)
    r_gross = d * (px - entry_px) / risk_px
    fee_r, slip_r = (fee_in + fee_out) / sl_pct, (slip_in + slip_out) / sl_pct
    entry_ts = bars[e]["t"]
    f_r, f_est = s3.funding_r(d, entry_ts, exit_ts, funding, sl_pct)
    return {"entry": entry_px, "stop": stop, "entry_ts": entry_ts, "exit_idx": exit_idx, "exit_ts": exit_ts,
            "exit_reason": reason, "exit_px": px, "period_end": period_end, "sl_pct": sl_pct,
            "entry_kind": entry_kind, "r_gross": r_gross, "fee_r": fee_r, "slip_r": slip_r,
            "funding_r": f_r, "funding_est": f_est, "r_net": r_gross - fee_r - slip_r + f_r,
            "hold_ms": exit_ts - entry_ts}




def resolve_ladder(d, bars, e, cap, ev, hyp, funding):
    """Scară DCA: umpleri treptate la niveluri, ieșire comună la TP/stop/invalidare.

    Ordine conservatoare pe bară: TP iese întâi (fără umpleri noi pe bara TP); umplerile barei se iau
    înaintea stopului (umple apoi stop = cel mai rău caz). R = medie ponderată pe risc (Σ w·risc·R / Σ w·risc).
    """
    step = hyp["step"]
    stop, tp = ev["stop_px"], ev["tp_px"]
    levels = list(ev["ladder"])
    fills = []  # (bar_idx, px, kind, w)
    reason = px = exit_idx = exit_ts = None
    exit_kind = "taker"
    last = min(cap, len(bars) - 1)
    for m in range(e, last + 1):
        b = bars[m]
        if fills and ((b["h"] > tp) if d == 1 else (b["l"] < tp)):
            reason, px, exit_idx, exit_ts, exit_kind = "TP", tp, m, b["t"] + step, "maker"
            break
        for lv in list(levels):
            f = entry_fill(d, b, lv[0])
            if f is not None:
                fills.append((m, f[0], f[1], lv[1]))
                levels.remove(lv)
        if fills and ((b["l"] <= stop) if d == 1 else (b["h"] >= stop)):
            reason, px, exit_idx, exit_ts = "STOP", stop, m, b["t"] + step
            break
        if (b["c"] < ev["info"]["leg_origin"]) if d == 1 else (b["c"] > ev["info"]["leg_origin"]):
            if fills:
                if m + 1 < len(bars):
                    reason, px, exit_idx, exit_ts = "INVALID", bars[m + 1]["o"], m + 1, bars[m + 1]["t"]
                else:
                    reason, px, exit_idx, exit_ts = "PERIOD_END", b["c"], m, b["t"] + step
            break
    if not fills:
        return None
    if reason is None:
        m = last
        if cap < len(bars) - 1:
            # setup înlocuit de următorul eveniment: poziția se închide la close-ul barei-cap (ieșire de strategie)
            reason, px, exit_idx, exit_ts = "SUPERSEDED", bars[m]["c"], m, bars[m]["t"] + step
        else:
            reason, px, exit_idx, exit_ts = "PERIOD_END", bars[m]["c"], m, bars[m]["t"] + step
    num = den = gnum = fnum = feenum = slipnum = 0.0
    fee_out, slip_out = (MAKER_FEE, 0.0) if exit_kind == "maker" else (FEE, SLIP)
    for (m, entry_px, kind, w) in fills:
        risk_i = abs(entry_px - stop)
        sl_pct = risk_i / entry_px
        fee_in, slip_in = (MAKER_FEE, 0.0) if kind == "maker" else (FEE, SLIP)
        gross_i = d * (px - entry_px) / risk_i
        fee_r = (fee_in + fee_out) / sl_pct
        slip_r = (slip_in + slip_out) / sl_pct
        f_r, _ = s3.funding_r(d, bars[m]["t"], exit_ts, funding, sl_pct)
        net_i = gross_i - fee_r - slip_r + f_r
        num += w * risk_i * net_i
        gnum += w * risk_i * gross_i
        fnum += w * risk_i * f_r
        feenum += w * risk_i * fee_r
        slipnum += w * risk_i * slip_r
        den += w * risk_i
    avg_entry = sum(w * p for (_, p, _, w) in fills) / sum(w for (_, _, _, w) in fills)
    # Unitatea raportată (de la 29 dec. 2026, lotul AX): BANI pe riscul TOTAL alocat al scării (toate nivelurile,
    # umplute sau nu), nu R pe partea umplută. Vechea unitate rămâne în câmpurile *_filled, doar pentru comparație.
    alloc = money.allocated_risk([(lv[0], lv[1]) for lv in ev["ladder"]], stop)
    return {"entry": avg_entry, "stop": stop, "entry_ts": bars[fills[0][0]]["t"], "exit_idx": exit_idx,
            "exit_ts": exit_ts, "exit_reason": reason, "exit_px": px, "period_end": reason == "PERIOD_END",
            "sl_pct": (den / sum(w for (_, _, _, w) in fills)) / avg_entry, "entry_kind": "ladder",
            "r_gross": gnum / alloc, "fee_r": feenum / alloc, "slip_r": slipnum / alloc, "funding_r": fnum / alloc,
            "funding_est": True, "r_net": num / alloc, "hold_ms": exit_ts - bars[fills[0][0]]["t"],
            "n_fills": len(fills), "risk_filled_share": den / alloc,
            "r_net_filled": num / den, "r_gross_filled": gnum / den}


def process(symbol, bars, funding, hyp, eval_start_ms, eval_end_ms=None, ctx_bars=None):
    """(jurnal complet de semnale, trade-uri) pentru un simbol și o ipoteză.

    Semnalele cu t < eval_start sunt încălzire; cele cu t >= eval_end nu se evaluează. Starea de poziție pornește
    goală la începutul ferestrei evaluate."""
    step = hyp["step"]
    ctx = {"step": step, "funding": funding, "ctx_bars": ctx_bars}
    events, exit_fn = signals.BUILDERS[hyp["signal"]](bars, hyp["params"], ctx)
    model = hyp["cost_model"]
    limit_entry = model == "maker"
    log, trades, open_until = [], [], -1
    # următorul eveniment care poate înlocui un setup viu: armările respinse de poarta de confluență nu contează
    nxt, next_live = [None] * len(events), None
    for k in range(len(events) - 1, -1, -1):
        nxt[k] = next_live
        if not events[k].get("gated"):
            next_live = events[k]["i"]

    def cap_of(ev_pos):
        return nxt[ev_pos] if nxt[ev_pos] is not None else len(bars) - 1

    for ev_pos, ev in enumerate(events):
        if ev["t"] < eval_start_ms or (eval_end_ms is not None and ev["t"] >= eval_end_ms):
            continue
        d, i = ev["dir"], ev["i"]
        reasons = [f"filter:{f}" for f in ev["fails"]]
        row = {"sym": symbol, "t": ev["t"], "dir": d, "close": ev["close"], "atr": ev["atr"], "info": ev["info"],
               "entry": None, "stop": None, "sl_pct": None, "cost_r": None, "cost_r_true": None,
               "reasons": reasons, "traded": False, "exit_reason": None, "r_net": None}
        log.append(row)
        e = i + 1
        risk_px = hyp["stop_mult"] * ev["atr"]
        fill = None
        if e >= len(bars):
            reasons.append("no_entry_bar")
        else:
            if ev.get("ladder"):
                entry_est = sum(w * p for p, w in ev["ladder"]) / sum(w for _, w in ev["ladder"])
            else:
                entry_est = ev.get("limit_px") if limit_entry else bars[e]["o"]
            if entry_est is None:
                entry_est = bars[e]["o"]
            if ev.get("stop_px") is not None:  # stop structural declarat de semnal (lotul 2)
                if not ((ev["stop_px"] < entry_est) if d == 1 else (ev["stop_px"] > entry_est)):
                    reasons.append("bad_geometry")
                risk_px = abs(entry_est - ev["stop_px"])
            row["entry"], row["stop"] = entry_est, entry_est - d * risk_px
            if risk_px <= 0:  # eveniment fără stop structural (ex. setup mort) — fără geometrie de risc
                reasons.append("bad_geometry")
            else:
                row["sl_pct"] = risk_px / entry_est
                row["cost_r"] = gate_cost_r(model, row["sl_pct"])
                row["cost_r_true"] = true_cost_r(model, row["sl_pct"])
                if row["sl_pct"] < MIN_STOP_PCT:
                    reasons.append("stop_too_tight")
                if row["cost_r"] > COST_GATE_R:
                    reasons.append("cost")
            tp = ev.get("tp_px")
            if tp is not None and not ((tp > entry_est) if d == 1 else (tp < entry_est)):
                reasons.append("bad_geometry")
        if ev.get("gated"):
            reasons.append("confluence_gate")  # poarta precede logica de poziție
            continue
        reentry = hyp.get("reenter_at_exit_open", False)
        if (i + 1 < open_until) if reentry else (i < open_until):
            reasons.append("position_open")
        if not reasons and ev.get("ladder"):
            cap = cap_of(ev_pos)
            res = resolve_ladder(d, bars, e, cap, ev, hyp, funding)
            if res is None:
                reasons.append("no_fill")
            else:
                open_until = res["exit_idx"]
                row["traded"], row["exit_reason"], row["r_net"] = True, res["exit_reason"], res["r_net"]
                row["entry"] = res["entry"]
                trades.append(dict(res, sym=symbol, dir=d, sig_ts=ev["t"], sig_idx=i))
            continue
        fill_bar = e
        if not reasons and limit_entry:
            # limit valabil până la fill, invalidare/înlocuire (următorul eveniment) sau limita declarată
            cap = cap_of(ev_pos)
            last = min(len(bars) - 1, e + ev.get("limit_bars", 1) - 1, cap)
            for fb in range(e, last + 1):
                fill = entry_fill(d, bars[fb], ev["limit_px"])
                if fill is not None:
                    fill_bar = fb
                    break
            if fill is None:
                reasons.append("no_fill")
            elif fill_bar <= open_until:
                reasons.append("position_open")
            elif ev.get("stop_px") is not None and not ((ev["stop_px"] < fill[0]) if d == 1 else (ev["stop_px"] > fill[0])):
                reasons.append("no_fill")  # gap dincolo de stop: ordinul nu se mai umple
        if reasons:
            continue
        if limit_entry:
            entry_px, kind = fill
            e = fill_bar
            if ev.get("stop_px") is not None:
                risk_px = abs(entry_px - ev["stop_px"])
        else:
            entry_px, kind = bars[e]["o"], "taker"
        res = resolve(d, bars, e, risk_px, entry_px, kind, hyp, ev.get("tp_px"), exit_fn, funding)
        open_until = res["exit_idx"]
        row["traded"], row["exit_reason"], row["r_net"] = True, res["exit_reason"], res["r_net"]
        trades.append(dict(res, sym=symbol, dir=d, sig_ts=ev["t"], sig_idx=i))
    return log, trades
