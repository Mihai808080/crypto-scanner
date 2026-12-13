"""Jurnal v2 + resolveri: contabilitate la prețuri executabile, în R net.

Schema (masurare-v2 §4): fiecare semnal se loghează la momentul semnalului,
inclusiv cele suprimate de porți (cu motivul). Rezolvarea taxează fees +
slippage pe fiecare leg și funding-ul pe deținere — un edge care există
doar la close-ul barei de semnal nu există.

Conveții R (aceleași ca resolverul v1, ca cifrele să fie comparabile):
- cost pe leg = fee_per_side + slip_pct (fracțiune din preț);
- intrarea se taxează full, ieșirile pe fracțiunea închisă;
- worst-case: o bară care atinge și SL, și TP iese pe SL;
- MFE/MAE includ bara de ieșire (extremele ei întregi — worst-case
  documentat: intrabar nu știm ordinea atingerilor).
"""

import copy

SETTLE_MS = 8 * 3600 * 1000  # funding settle la fiecare 8h (granițe UTC)


def make_row(signal, context, gates, sizing_pct, entry_scan, band="confirmatory"):
    """Rând de jurnal v2 din semnal + context + porți + sizing propus.

    entrySignal = close-ul barei de semnal (referință, NU preț executabil);
    entryScan = prețul la momentul scanului; entryExec îl completează
    resolverul. sizing_pct e în procente (0.5 = 0,5% risc).
    """
    entry_ref = signal["entry_ref"]
    ctx = dict(signal.get("context") or {})
    ctx.update(context or {})
    return {
        "id": f"{signal['playbook']}-{signal['symbol']}-{signal['bar_ts']}",
        "v": 2,
        "playbook": signal["playbook"],
        "sym": signal["symbol"],
        "barTs": signal["bar_ts"],
        "dir": signal["dir"],
        "entrySignal": signal.get("entry_signal"),
        "entryScan": entry_scan,
        "entryRef": entry_ref,
        "entryExec": None,
        "invalidare": signal["invalidare"],
        "tp1": signal["tp1"],
        "tp2": signal["tp2"],
        "slPct": abs(entry_ref - signal["invalidare"]) / entry_ref,
        "context": ctx,
        "gates": {"allowed": bool(gates.get("allowed")),
                  "reasons": list(gates.get("reasons") or [])},
        "sizingPct": sizing_pct,
        "band": band,
        "filled": None,
        "exitReason": None,
        "exitTs": None,
        "rPrice": None,
        "fundingR": None,
        "fundingEst": None,
        "rMultiple": None,
        "mfeR": None,
        "maeR": None,
    }


def _funding_parts(f):
    """(settle_ms, rate) din formatele cunoscute: sfp {t,r} sau brut MEXC/Binance."""
    t = f.get("t", f.get("settleTime", f.get("fundingTime")))
    r = f.get("r", f.get("fundingRate", f.get("rate")))
    return (int(t), float(r)) if t is not None and r is not None else (None, None)


def _funding_r(row, entry_ts, exit_ts, funding_history, sl_pct):
    """Funding în R: -dir * Σ rate(settle ∈ (entryTs, exitTs]) / slPct.

    Long plătește funding pozitiv, short îl primește — de aici semnul.
    Fără istoric: estimare fundingAtEntry × nr. settle-uri de 8h în
    fereastră, marcată fundingEst=True (o estimare declarată, nu o cifră
    cosmetizată). Fără rată cunoscută: 0 cu fundingEst=True.
    """
    d = row["dir"]
    if funding_history:
        total = 0.0
        for f in funding_history:
            t, r = _funding_parts(f)
            if t is not None and entry_ts < t <= exit_ts:
                total += r
        return -d * total / sl_pct, False
    rate = (row.get("context") or {}).get("funding_rate")
    if rate is None:
        return 0.0, True
    n_settle = exit_ts // SETTLE_MS - entry_ts // SETTLE_MS
    return -d * rate * n_settle / sl_pct, True


def _excursions(d, entry, risk_px, bars):
    """MFE (>=0) și MAE (<=0) în R, din extremele barelor date."""
    mfe, mae = 0.0, 0.0
    for b in bars:
        fav = (b["h"] - entry) / risk_px if d == 1 else (entry - b["l"]) / risk_px
        adv = (b["l"] - entry) / risk_px if d == 1 else (entry - b["h"]) / risk_px
        mfe = max(mfe, fav)
        mae = min(mae, adv)
    return mfe, mae


def resolve_row(row, bars_after, funding_history, time_stop_bars=6,
                fee_per_side=0.0005, slip_pct=0.0):
    """Rezolvă un rând generic (entry market la open-ul barei următoare).

    Management de la bara de intrare: TP1 la 1,5R închide 50%, restul la
    TP2 3R / SL / time-stop. TP-urile se recalculează din entryExec și
    distanța până la invalidare (politica măsurată v1), nu din tp1/tp2 ale
    rândului (ținte de playbook, păstrate ca referință). Întoarce o copie
    rezolvată; fără ieșire în barele date, rândul rămâne pending
    (exitReason None), cu entryExec completat.
    """
    out = copy.deepcopy(row)
    after = sorted([b for b in bars_after if b["t"] > row["barTs"]],
                   key=lambda b: b["t"])
    if not after:
        return out
    d = row["dir"]
    entry = after[0]["o"]
    entry_ts = after[0]["t"]
    sl = row["invalidare"]
    risk_px = abs(entry - sl)
    out["entryExec"] = entry
    out["filled"] = True
    if risk_px <= 0:
        out.update({"exitReason": "INVALID", "rPrice": 0.0, "fundingR": 0.0,
                    "fundingEst": False, "rMultiple": 0.0, "mfeR": 0.0, "maeR": 0.0})
        return out
    sl_pct = risk_px / entry
    cost_r_leg = (fee_per_side + slip_pct) / sl_pct
    tp1 = entry + d * 1.5 * risk_px
    tp2 = entry + d * 3.0 * risk_px

    tp1hit, banked, rem = False, 0.0, 1.0
    exit_reason = exit_px = exit_ts = None
    exit_idx = None
    for i, bar in enumerate(after, start=1):
        hit_sl = bar["l"] <= sl if d == 1 else bar["h"] >= sl
        hit_tp1 = bar["h"] >= tp1 if d == 1 else bar["l"] <= tp1
        hit_tp2 = bar["h"] >= tp2 if d == 1 else bar["l"] <= tp2
        if not tp1hit and hit_tp1 and not hit_sl:
            tp1hit = True
            banked = 0.5 * (1.5 - cost_r_leg)
            rem = 0.5
        if hit_sl:
            exit_reason, exit_px, exit_ts = "SL", sl, bar["t"]
        elif hit_tp2:
            exit_reason, exit_px, exit_ts = "TP2", tp2, bar["t"]
        elif i >= time_stop_bars:
            exit_reason, exit_px, exit_ts = "TIME", bar["c"], bar["t"]
        if exit_reason:
            exit_idx = i - 1
            break
    if not exit_reason:
        return out  # încă în desfășurare

    move_r = d * (exit_px - entry) / risk_px
    r_price = banked + rem * move_r - cost_r_leg - rem * cost_r_leg
    funding_r, funding_est = _funding_r(row, entry_ts, exit_ts, funding_history, sl_pct)
    mfe, mae = _excursions(d, entry, risk_px, after[:exit_idx + 1])
    out.update({
        "exitReason": exit_reason, "exitTs": exit_ts,
        "rPrice": round(r_price, 4), "fundingR": round(funding_r, 4),
        "fundingEst": funding_est,
        "rMultiple": round(r_price + funding_r, 4),
        "mfeR": round(mfe, 4), "maeR": round(mae, 4),
    })
    return out


def resolve_sfp_row(row, bars5m_after, funding_history, fee_per_side=0.0005,
                    slip_pct=0.0):
    """Rezolvă un rând PB1 (entry limit la nivelul recuperat).

    Fill dacă o bară M5 atinge limitul în primele 6 bare (30 min) de la
    barTs; altfel NOFILL cu rMultiple 0. După fill: TP1 1R închide 50% și
    mută SL la break-even; TP2 e pool-ul din rând; time-stop: la a 3-a bară
    după bara de fill, dacă +0,5R n-a fost atins niciodată, ieșire la close
    (dacă +0,5R a fost atins, time-stop-ul se anulează — poziția merge spre
    TP2/BE/SL). Worst-case pe bara de fill: SL bate TP (ordinea intrabar
    e necunoscută). Ieșirea pe break-even are exitReason "BE".
    """
    out = copy.deepcopy(row)
    d = row["dir"]
    limit = row["entryRef"]
    after = sorted([b for b in bars5m_after if b["t"] > row["barTs"]],
                   key=lambda b: b["t"])
    fill_idx = None
    for idx, bar in enumerate(after[:6]):
        if (d == 1 and bar["l"] <= limit) or (d == -1 and bar["h"] >= limit):
            fill_idx = idx
            break
    if fill_idx is None:
        out.update({"filled": False, "exitReason": "NOFILL", "rPrice": 0.0,
                    "fundingR": 0.0, "fundingEst": False, "rMultiple": 0.0,
                    "mfeR": 0.0, "maeR": 0.0})
        return out

    entry = limit
    entry_ts = after[fill_idx]["t"]
    sl = row["invalidare"]
    risk_px = abs(entry - sl)
    out["entryExec"] = entry
    out["filled"] = True
    if risk_px <= 0:
        out.update({"exitReason": "INVALID", "rPrice": 0.0, "fundingR": 0.0,
                    "fundingEst": False, "rMultiple": 0.0, "mfeR": 0.0, "maeR": 0.0})
        return out
    sl_pct = risk_px / entry
    cost_r_leg = (fee_per_side + slip_pct) / sl_pct
    tp1, tp2 = row["tp1"], row["tp2"]

    tp1hit, banked, rem = False, 0.0, 1.0
    cur_sl = sl
    exit_reason = exit_px = exit_ts = None
    exit_idx = None
    mfe_so_far = 0.0
    for idx in range(fill_idx, len(after)):
        bar = after[idx]
        fav = (bar["h"] - entry) / risk_px if d == 1 else (entry - bar["l"]) / risk_px
        mfe_so_far = max(mfe_so_far, fav)
        hit_sl = bar["l"] <= cur_sl if d == 1 else bar["h"] >= cur_sl
        hit_tp1 = bar["h"] >= tp1 if d == 1 else bar["l"] <= tp1
        hit_tp2 = bar["h"] >= tp2 if d == 1 else bar["l"] <= tp2
        if hit_sl:
            exit_reason = "BE" if tp1hit else "SL"
            exit_px, exit_ts = cur_sl, bar["t"]
        elif not tp1hit and hit_tp1:
            tp1hit = True
            banked = 0.5 * (1.0 - cost_r_leg)
            rem = 0.5
            cur_sl = entry  # SL la break-even după TP1
            if hit_tp2:
                exit_reason, exit_px, exit_ts = "TP2", tp2, bar["t"]
        elif hit_tp2:
            exit_reason, exit_px, exit_ts = "TP2", tp2, bar["t"]
        elif idx - fill_idx >= 3 and mfe_so_far < 0.5:
            exit_reason, exit_px, exit_ts = "TIME", bar["c"], bar["t"]
        if exit_reason:
            exit_idx = idx
            break
    if not exit_reason:
        return out  # încă în desfășurare

    move_r = d * (exit_px - entry) / risk_px
    r_price = banked + rem * move_r - cost_r_leg - rem * cost_r_leg
    funding_r, funding_est = _funding_r(row, entry_ts, exit_ts, funding_history, sl_pct)
    mfe, mae = _excursions(d, entry, risk_px, after[fill_idx:exit_idx + 1])
    out.update({
        "exitReason": exit_reason, "exitTs": exit_ts,
        "rPrice": round(r_price, 4), "fundingR": round(funding_r, 4),
        "fundingEst": funding_est,
        "rMultiple": round(r_price + funding_r, 4),
        "mfeR": round(mfe, 4), "maeR": round(mae, 4),
    })
    return out
