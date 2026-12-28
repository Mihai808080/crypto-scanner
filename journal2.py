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
import json
import logging
import os
import time

import requests

import measure
from backtests.pb6 import signals as pb6_signals
from backtests.search import signals as _search_signals
from backtests.search.engine import entry_fill as _dca_entry_fill

log = logging.getLogger("journal2")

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
        "exitPx": None,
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
        out.update({"exitReason": "INVALID", "exitPx": None, "rPrice": 0.0, "fundingR": 0.0,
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
        "exitReason": exit_reason, "exitPx": exit_px, "exitTs": exit_ts,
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
        out.update({"filled": False, "exitReason": "NOFILL", "exitPx": None, "rPrice": 0.0,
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
        out.update({"exitReason": "INVALID", "exitPx": None, "rPrice": 0.0, "fundingR": 0.0,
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
        "exitReason": exit_reason, "exitPx": exit_px, "exitTs": exit_ts,
        "rPrice": round(r_price, 4), "fundingR": round(funding_r, 4),
        "fundingEst": funding_est,
        "rMultiple": round(r_price + funding_r, 4),
        "mfeR": round(mfe, 4), "maeR": round(mae, 4),
    })
    return out


# ─────────────────────────────────────────────
# PB6 — Donchian 4h: rând de jurnal, resolver, stare de poziție
# ─────────────────────────────────────────────
PB6_H4_MS = pb6_signals.H4_MS
PB6_STOP_ATR_MULT = 2.0
PB6_N_EXIT = 10


def make_pb6_row(signal, suppress, alert_gates, entry_scan):
    """Rând de jurnal PB6: `suppress` = motive de nivel jurnal (ema_filter,
    stop_too_tight, cost_gate, position_open); `alert_gates` = motive ale
    porților de risc (risk.py), păstrate doar informativ în context —
    PB6 e în lane exploratoriu, nu alertează, deci porțile de risc nu
    decid ce se măsoară. Sizing 0, band exploratory.

    Rândurile suprimate primesc exitReason="SUPPRESSED" (filled=False): sunt
    jurnalizate cu motivul, dar nu se rezolvă și nu rămân pentru totdeauna
    „pending”; nu intră în posterior (cere filled=True), ca în backtest.
    """
    ctx = {"alert_gates": list(alert_gates or [])}
    row = make_row(signal, ctx, {"allowed": not suppress, "reasons": list(suppress)}, 0.0,
                   entry_scan, band="exploratory")
    row["slPct"] = (signal.get("context") or {}).get("sl_pct_ref", row["slPct"])
    if suppress:
        row.update({"exitReason": "SUPPRESSED", "filled": False})
    return row


def pb6_exit_bar_ts(row):
    """Open-ul barei în care se încheie poziția, în convenția backtestului.

    STOP: bara stopului (exitTs = închiderea ei → − 4h); CHANNEL: bara m+1
    (exitTs = open-ul ei). Un semnal pe o bară < aceasta e `position_open`.
    """
    if row.get("exitTs") is None:
        return None
    return row["exitTs"] - PB6_H4_MS if row.get("exitReason") == "STOP" else row["exitTs"]


def pb6_position_open(rows, sym, bar_ts, playbook="PB6"):
    """True dacă există o poziție PB6 deschisă pe `sym` la bara de semnal `bar_ts`.

    Doar rândurile tranzacționate (gates.allowed) contează — cele suprimate
    nu deschid poziție. Rând nerezolvat și mai vechi de bară → deschis.
    Rând rezolvat: deschis dacă bara de semnal e înaintea barei de ieșire
    (identic cu `i < open_until` din backtests/pb6/sim.py).
    """
    for r in rows or []:
        if r.get("v") != 2 or r.get("playbook") != playbook or r.get("sym") != sym:
            continue
        if not (r.get("gates") or {}).get("allowed") or r.get("barTs", 0) >= bar_ts:
            continue
        if r.get("exitReason") in (None, "SUPPRESSED") or r.get("exitTs") is None:
            if r.get("exitReason") == "SUPPRESSED":
                continue
            return True
        if bar_ts < pb6_exit_bar_ts(r):
            return True
    return False


def resolve_pb6_row(row, bars, funding_history, fee_per_side=0.0005, slip_pct=0.0002):
    """Rezolvă un rând PB6 pe bare 4h ÎNCHISE (`bars` = istoric complet, ca să
    existe canalul de 10 bare și înaintea intrării).

    Convenții identice cu backtests/pb6/sim.py:
    - entryExec = open-ul barei următoare celei de semnal; stop = entry ∓ 2×ATR
      (ATR-ul barei de semnal, din context); R = 2×ATR;
    - pe fiecare bară m ≥ bara de intrare: 1) stop intrabar (câștigă în fața
      canalului din aceeași bară — worst-case) la prețul stopului, ieșire
      la închiderea barei; 2) altfel close dincolo de canalul invers de 10 bare
      → CHANNEL la open-ul barei m+1 (încă inexistentă → rămâne în desfășurare);
    - fără TP, fără time-stop; rândurile deschise NU se închid forțat;
    - R net = brut − 2·(fee+slip)/slPct + fundingR, fundingR din `_funding_r`.
    Întoarce o copie; fără ieșire încă → doar entryExec completat (sau
    nimic, dacă bara următoare nu există încă).
    """
    out = copy.deepcopy(row)
    if not (row.get("gates") or {}).get("allowed"):
        return out  # suprimat: jurnalizat cu motiv, nu se tranzacționează/rezolvă
    idx = {b["t"]: k for k, b in enumerate(bars)}
    i = idx.get(row["barTs"])
    d = row["dir"]
    atr = (row.get("context") or {}).get("atr")
    if i is None or not atr or i + 1 >= len(bars):
        return out
    e = i + 1
    entry, entry_ts = bars[e]["o"], bars[e]["t"]
    risk_px = PB6_STOP_ATR_MULT * atr
    stop = entry - d * risk_px
    sl_pct = risk_px / entry
    out.update({"entryExec": entry, "filled": True, "slPct": sl_pct, "invalidare": stop})
    reason = px = exit_idx = exit_ts = None
    for m in range(e, len(bars)):
        b = bars[m]
        if (b["l"] <= stop) if d == 1 else (b["h"] >= stop):
            reason, px, exit_idx, exit_ts = "STOP", stop, m, b["t"] + PB6_H4_MS
            break
        if pb6_signals.exit_signal(bars, m, d, PB6_N_EXIT) and m + 1 < len(bars):
            reason, px, exit_idx, exit_ts = "CHANNEL", bars[m + 1]["o"], m + 1, bars[m + 1]["t"]
            break
    if reason is None:
        return out  # încă în desfășurare
    cost_r = 2 * (fee_per_side + slip_pct) / sl_pct
    r_price = d * (px - entry) / risk_px - cost_r
    funding_r, funding_est = _funding_r(row, entry_ts, exit_ts, funding_history, sl_pct)
    span = bars[e:exit_idx + 1]
    hi, lo = max(b["h"] for b in span), min(b["l"] for b in span)
    mfe, mae = ((hi - entry) / risk_px, (lo - entry) / risk_px) if d == 1 \
        else ((entry - lo) / risk_px, (entry - hi) / risk_px)
    out.update({
        "exitReason": reason, "exitPx": px, "exitTs": exit_ts,
        "rPrice": round(r_price, 4), "fundingR": round(funding_r, 4),
        "fundingEst": funding_est, "rMultiple": round(r_price + funding_r, 4),
        "mfeR": round(mfe, 4), "maeR": round(mae, 4),
    })
    return out


# ─────────────────────────────────────────────
# PERSISTENȚĂ — același endpoint Netlify ca jurnalul v1
# ─────────────────────────────────────────────
# Rândurile v2 (v=2) trăiesc în același jurnal cloud ca v1, prin aceleași
# moduri ale endpoint-ului (?mode=append / ?mode=patch / ?pending=1).
# Resolverul v1 sare peste rândurile v=2 (gardă în scanner.py), iar
# fetch_rows de aici filtrează doar v=2 — cele două măsurări nu se ating.
# Livrarea oglindește pattern-ul P1a din scanner.push_signals (retry +
# coadă persistentă + dedupe pe id), cu cod propriu: journal2 nu importă
# scanner (scanner importă sfp/fmt; un import invers ar cupla modulele
# v2 de starea globală v1).

_PUSH_BACKOFF = (2, 4)   # pauze între cele 3 încercări (s)
PENDING_MAX = 5000       # plafon coadă de livrare (rânduri)




# -------------------------------------------------------------------------------------------------- DCA1H
DCA_H1_MS = 3600 * 1000
# Lane-urile cu scară DCA rezolvate de resolve_dca_row (ponderile vin din context.ladder)
DCA_PLAYBOOKS = ("DCA1H", "DCA1HX", "DW3", "DCA1HT", "DCA1HF", "DCA1HM")
DCA_PARAMS = {"retrace": 0.786, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0,
              "stop_buf_atr": 0.1, "expiry_bars": 1000000, "min_idx": 300,
              "entry_mode": "ladder786", "limit_bars": 1000000}
DCA_MAKER_FEE = 0.0002
DCA_FEE = 0.0005
DCA_SLIP = 0.0002
# DCA1HT (varianta A, era 2026-12-26): jumătate la țintă + trailing pe rest.
DCA1HT_TP_FRAC = 0.5
DCA1HT_TRAIL_ATR_MULT = 1.0
# DCA1HF (flip la TP, era 2026-12-26): închidere integrală la țintă +
# deschidere inversă aceeași mărime, stop dincolo de extrem +0,1×ATR.
DCA1HF_FLIP_STOP_ATR_MULT = 0.1


def trailing_exit(d, bars1h, start_idx, tp, origin, trail_dist):
    """Faza post-țintă DCA1HT, exact ca în testul din 2026-12-26.

    `start_idx` = prima bară DUPĂ bara țintei. Extremul favorabil pornește
    de la țintă; pe fiecare bară trailing-ul (extrem ∓ trail_dist, din
    barele anterioare) se verifică ÎNAINTE de actualizarea extremului cu
    bara curentă (conservator); apoi invalidarea (închidere dincolo de
    origine → ieșire la open-ul barei următoare). Urcă doar în favoare.
    Gap dincolo de trailing stop: ieșire la open-ul barei (corecție
    2026-12-27, ca în testul corectat).
    Întoarce dict de ieșire sau None dacă restul e încă deschis la finalul
    barelor disponibile (live: fără PERIOD_END — poziția rămâne deschisă).
    """
    extreme = tp
    for m in range(start_idx, len(bars1h)):
        b = bars1h[m]
        trail = extreme - d * trail_dist
        if (b["l"] <= trail) if d == 1 else (b["h"] >= trail):
            # Gap: bara deschide dincolo de stop -> ieșire la open, ca în
            # testul corectat 2026-12-27 (nu la nivelul stopului).
            gap = (b["o"] < trail) if d == 1 else (b["o"] > trail)
            return {"reason": "TP+TRAIL", "px": b["o"] if gap else trail,
                    "idx": m, "ts": b["t"] + DCA_H1_MS, "kind": "taker"}
        if origin is not None and ((b["c"] < origin) if d == 1 else (b["c"] > origin)):
            if m + 1 < len(bars1h):
                return {"reason": "TP+INVALID", "px": bars1h[m + 1]["o"], "idx": m + 1,
                        "ts": bars1h[m + 1]["t"], "kind": "taker"}
            return None  # fără bara următoare încă: rămâne deschisă
        extreme = max(extreme, b["h"]) if d == 1 else min(extreme, b["l"])
    return None


def flip_exit(d, bars1h, start_idx, tp, origin, atr):
    """Faza flip DCA1HF — lane RETRAS 2026-12-27 (decizia lui Mihai, test
    corectat +0,090R < baza +0,120R); cod păstrat pentru rezolvarea
    rândurilor deja deschise și eventual rollback V2_DCA1HF=1.

    `d` = direcția ORIGINALĂ; flip-ul e invers (-d), deschis la prețul
    țintei `tp`, activ din `start_idx` (prima bară DUPĂ bara țintei).
    Stop flip: dincolo de extrem, tp + d*0,1×ATR14(semnal), ieșire
    taker; țintă flip: originea piciorului, maker. SL-first pe bară.
    Întoarce dict de ieșire sau None dacă flip-ul e încă deschis la
    finalul barelor (live: fără PERIOD_END — rămâne deschis).
    """
    if origin is None or not atr:
        return None
    fd = -d
    flip_stop = tp + d * DCA1HF_FLIP_STOP_ATR_MULT * float(atr)
    for m in range(start_idx, len(bars1h)):
        b = bars1h[m]
        if (b["l"] <= flip_stop) if fd == 1 else (b["h"] >= flip_stop):
            return {"reason": "TP+FLIP_STOP", "px": flip_stop, "idx": m,
                    "ts": b["t"] + DCA_H1_MS, "kind": "taker"}
        if (b["h"] > origin) if fd == 1 else (b["l"] < origin):
            return {"reason": "TP+FLIP_TP", "px": origin, "idx": m,
                    "ts": b["t"] + DCA_H1_MS, "kind": "maker"}
    return None


def make_dca_row(signal, suppress, alert_gates, entry_scan):
    """Rând de jurnal DCA1H (ca PB6): suprimatele primesc exitReason=SUPPRESSED, filled=False."""
    ctx = {"alert_gates": list(alert_gates or [])}
    row = make_row(signal, ctx, {"allowed": not suppress, "reasons": list(suppress)}, 0.0,
                   entry_scan, band="exploratory")
    row["slPct"] = (signal.get("context") or {}).get("sl_pct_ref", row["slPct"])
    if suppress:
        row.update({"exitReason": "SUPPRESSED", "filled": False})
    return row


def dca_replay(row, bars1h, bars4h):
    """Reia determinist scara rândului pe barele date (aceleași reguli ca motorul de backtest).

    Întoarce None dacă evenimentul de semnal nu e în fereastra de bare;
    altfel {"fills": [(bar_ts, px, kind, w, nivel_idx)], "exit": None | {...}}.
    Ieșirea SUPERSEDED cere un eveniment următor al builderului; fără el,
    scara e încă deschisă (exit=None) — spre deosebire de backtest, unde
    seria se termină.
    """
    if not bars1h or not bars4h:
        return None
    events, _ = _search_signals.mss_retrace(
        bars1h, DCA_PARAMS, {"step": DCA_H1_MS, "funding": [], "ctx_bars": bars4h})
    sig_pos = None
    for pos, ev in enumerate(events):
        if ev["t"] == row["barTs"] and ev.get("ladder") and not ev.get("fails"):
            sig_pos = pos
            break
    if sig_pos is None:
        return None
    ev = events[sig_pos]
    d = row["dir"]
    ctx = row.get("context") or {}
    stop, tp, origin = row["invalidare"], row["tp1"], ctx.get("leg_origin")
    levels = [(float(px), int(w)) for px, w in ctx.get("ladder") or ev["ladder"]]
    cap = events[sig_pos + 1]["i"] if sig_pos + 1 < len(events) else None
    last = cap if cap is not None else len(bars1h) - 1
    fills = []
    remaining = list(enumerate(levels))
    exit_info = None
    partial_exit = None
    flip = None
    for m in range(ev["i"] + 1, last + 1):
        b = bars1h[m]
        if fills and ((b["h"] > tp) if d == 1 else (b["l"] < tp)):
            if row.get("playbook") == "DCA1HF":
                # DCA1HF flip la TP: originalul se închide integral la
                # țintă (maker) și se deschide imediat invers, aceeași
                # mărime, activ din bara următoare, fără cap SUPERSEDED
                # după flip (ca în test). Rândul se rezolvă abia când
                # flip-ul se închide; până atunci flip-ul e vizibil în
                # replay (alertă distinctă de deschidere).
                atr = ctx.get("atr") or ev.get("atr")
                flip = {"dir": -d, "entry_px": tp, "entry_ts": b["t"] + DCA_H1_MS,
                        "tp_idx": m,
                        "stop_px": tp + d * DCA1HF_FLIP_STOP_ATR_MULT * float(atr) if atr else None,
                        "target_px": origin,
                        "qty": sum(w for (_, _, _, w, _) in fills)}
                rest = flip_exit(d, bars1h, m + 1, tp, origin, atr)
                if rest is not None:
                    flip["exit"] = rest
                    exit_info = dict(rest, flip=flip,
                                     exits=[{"frac": 1.0, "px": tp, "idx": m,
                                             "ts": b["t"] + DCA_H1_MS, "kind": "maker"}])
                break
            if row.get("playbook") != "DCA1HT":
                exit_info = {"reason": "TP", "px": tp, "idx": m, "ts": b["t"] + DCA_H1_MS, "kind": "maker"}
                break
            # DCA1HT varianta A: jumătate iese la țintă (maker), restul cu
            # trailing 1×ATR14(semnal) de la extremul favorabil, din bara
            # următoare, fără cap SUPERSEDED după țintă (ca în test).
            partial_exit = {"frac": DCA1HT_TP_FRAC, "px": tp, "idx": m,
                            "ts": b["t"] + DCA_H1_MS, "kind": "maker"}
            atr = ctx.get("atr") or ev.get("atr")
            if atr:
                rest = trailing_exit(d, bars1h, m + 1, tp, origin,
                                     DCA1HT_TRAIL_ATR_MULT * float(atr))
                if rest is not None:
                    rest["exits"] = [partial_exit,
                                     {"frac": 1.0 - DCA1HT_TP_FRAC, "px": rest["px"],
                                      "idx": rest["idx"], "ts": rest["ts"], "kind": rest["kind"]}]
                    exit_info = rest
            break
        for item in list(remaining):
            f = _dca_entry_fill(d, b, item[1][0])
            if f is not None:
                fills.append((b["t"], f[0], f[1], item[1][1], item[0]))
                remaining.remove(item)
        if fills and ((b["l"] <= stop) if d == 1 else (b["h"] >= stop)):
            exit_info = {"reason": "STOP", "px": stop, "idx": m, "ts": b["t"] + DCA_H1_MS, "kind": "taker"}
            break
        if origin is not None and ((b["c"] < origin) if d == 1 else (b["c"] > origin)):
            if fills:
                if m + 1 < len(bars1h):
                    exit_info = {"reason": "INVALID", "px": bars1h[m + 1]["o"], "idx": m + 1,
                                 "ts": bars1h[m + 1]["t"], "kind": "taker"}
                # fără bara următoare încă: rămâne deschisă până la următorul ciclu
            else:
                exit_info = {"reason": "NO_FILL", "px": None, "idx": m, "ts": b["t"] + DCA_H1_MS, "kind": "taker"}
            break
    if exit_info is None and cap is not None:
        b = bars1h[last]
        if fills:
            exit_info = {"reason": "SUPERSEDED", "px": b["c"], "idx": last, "ts": b["t"] + DCA_H1_MS, "kind": "taker"}
        else:
            exit_info = {"reason": "NO_FILL", "px": None, "idx": last, "ts": b["t"] + DCA_H1_MS, "kind": "taker"}
    return {"fills": fills, "exit": exit_info, "sig_idx": ev["i"],
            "partial_exit": partial_exit, "flip": flip}


def resolve_dca_row(row, bars1h, bars4h, funding_history):
    """Rezolvă un rând DCA1H dacă scara s-a încheiat; altfel îl întoarce nerezolvat."""
    rep = dca_replay(row, bars1h, bars4h)
    if rep is None or rep["exit"] is None:
        return row
    ex = rep["exit"]
    out = dict(row)
    if ex["reason"] == "NO_FILL" or not rep["fills"]:
        out.update({"filled": False, "exitReason": "NO_FILL", "exitTs": ex["ts"]})
        return out
    d = row["dir"]
    stop = row["invalidare"]
    # Ieșiri: una singură (frac=1) sau fracționate DCA1HT (jumătate la țintă
    # maker + restul trailing taker), combinate ca în testul din 2026-12-26:
    # fiecare fracție cu fee/slippage/funding proprii până la ieșirea ei.
    exits = ex.get("exits") or [{"frac": 1.0, "px": ex["px"], "ts": ex["ts"], "kind": ex["kind"]}]
    num = den = gnum = fnum = 0.0
    funding_est = False
    for (ts, entry_px, kind, w, _lvl) in rep["fills"]:
        risk_i = abs(entry_px - stop)
        sl_pct = risk_i / entry_px
        fee_in, slip_in = (DCA_MAKER_FEE, 0.0) if kind == "maker" else (DCA_FEE, DCA_SLIP)
        gross_i = net_i = f_i = 0.0
        for part in exits:
            fee_out, slip_out = (DCA_MAKER_FEE, 0.0) if part["kind"] == "maker" else (DCA_FEE, DCA_SLIP)
            gross = d * (part["px"] - entry_px) / risk_i
            f_r, est = _funding_r(row, ts, part["ts"], funding_history, sl_pct)
            funding_est = funding_est or est
            gross_i += part["frac"] * gross
            f_i += part["frac"] * f_r
            net_i += part["frac"] * (gross - (fee_in + fee_out) / sl_pct
                                     - (slip_in + slip_out) / sl_pct + f_r)
        num += w * risk_i * net_i
        gnum += w * risk_i * gross_i
        fnum += w * risk_i * f_i
        den += w * risk_i
    avg_entry = sum(w * px for (_, px, _, w, _) in rep["fills"]) / sum(w for (_, _, _, w, _) in rep["fills"])
    risk_px = den / sum(w for (_, _, _, w, _) in rep["fills"])
    first_idx = next(i for i, b in enumerate(bars1h) if b["t"] == rep["fills"][0][0])
    # DCA1HF: contribuția flip-ului, exact ca în test — mărime = suma
    # ponderilor umplute, intrare taker la țintă, ieșire maker la originea
    # piciorului / taker la stop, funding pe direcția inversă; R măsurat
    # în unitatea setup-ului original (P&L / Σ w·risc_i = den).
    flip_ctx = None
    flip_r = flip_gross_r = flip_funding_r = 0.0
    exc_end = ex["idx"]
    if ex.get("flip"):
        fl = ex["flip"]
        qty = sum(w for (_, _, _, w, _) in rep["fills"])
        fd = -d
        fee_out, slip_out = (DCA_MAKER_FEE, 0.0) if ex["kind"] == "maker" else (DCA_FEE, DCA_SLIP)
        gross_cur = qty * fd * (ex["px"] - fl["entry_px"])
        cost_cur = qty * ((DCA_FEE + DCA_SLIP) * fl["entry_px"]
                          + (fee_out + slip_out) * ex["px"])
        # funding pe direcția flip-ului: sl_pct ales ca _funding_r să dea
        # direct contribuția în R original (notional intrare / den).
        flip_row = dict(row, dir=fd)
        f_r, f_est = _funding_r(flip_row, fl["entry_ts"], ex["ts"],
                                funding_history, den / (qty * fl["entry_px"]))
        funding_est = funding_est or f_est
        flip_gross_r = gross_cur / den
        flip_funding_r = f_r
        flip_r = (gross_cur - cost_cur) / den + f_r
        exc_end = fl["tp_idx"]
        flip_ctx = {"dir": fd, "entry_px": fl["entry_px"], "entry_ts": fl["entry_ts"],
                    "stop_px": fl["stop_px"], "target_px": fl["target_px"],
                    "qty": qty, "exit_reason": ex["reason"], "exit_px": ex["px"],
                    "exit_ts": ex["ts"], "flip_r": flip_r}
    mfe, mae = _excursions(d, avg_entry, risk_px, bars1h[first_idx:exc_end + 1])
    out.update({
        "filled": True, "entryExec": avg_entry, "exitReason": ex["reason"], "exitPx": ex["px"],
        "exitTs": ex["ts"], "rPrice": gnum / den + flip_gross_r,
        "fundingR": fnum / den + flip_funding_r, "fundingEst": funding_est,
        "rMultiple": num / den + flip_r, "mfeR": mfe, "maeR": mae,
    })
    out["context"] = dict(row.get("context") or {},
                          fills=[[ts, px, kind, w, lvl] for (ts, px, kind, w, lvl) in rep["fills"]],
                          exits=[[p["frac"], p["px"], p["ts"], p["kind"]] for p in exits])
    if flip_ctx is not None:
        out["context"]["flip"] = flip_ctx
    return out


def dca_exit_bar_ts(row):
    """Open-ul barei de ieșire (convenția backtestului `i < open_until`)."""
    if row.get("exitTs") is None:
        return None
    return row["exitTs"] if row.get("exitReason") == "INVALID" else row["exitTs"] - DCA_H1_MS


def _signals_url():
    return os.environ.get("SIGNALS_URL", "")


def _alerts_key():
    return os.environ.get("ALERTS_KEY", "")


def journal_configured():
    """True dacă endpoint-ul jurnalului e configurat (credențiale prezente)."""
    return bool(_signals_url() and _alerts_key())


def dedupe_by_id(rows):
    """Deduplică pe id, păstrează primul rând (coada veche are prioritate)."""
    seen, out = set(), []
    for r in rows or []:
        rid = r.get("id") if isinstance(r, dict) else None
        if rid is not None:
            if rid in seen:
                continue
            seen.add(rid)
        out.append(r)
    return out


def _queue_pending(state, payload):
    if len(payload) > PENDING_MAX:
        log.warning(f"Coadă jurnal v2 la plafon ({PENDING_MAX} rânduri) — "
                    f"{len(payload) - PENDING_MAX} rânduri noi nu încap în coadă")
        payload = payload[:PENDING_MAX]
    state["pending_rows"] = payload


def push_rows(rows, state, sleep=time.sleep):
    """Livrează rânduri v2 în jurnalul cloud, cu coadă persistentă în `state`.

    Coada veche pleacă întâi, împreună cu rândurile noi, într-un singur
    POST deduplicat pe id (?mode=append). 3 încercări cu backoff 2/4s;
    succesul golește coada. Fără credențiale (rulare uscată) rândurile
    rămân în coada locală din stare — nimic nu se pierde și nimic nu
    pleacă spre exterior; la prima rulare cu credențiale coada se golește.
    Întoarce True doar la livrare confirmată de endpoint.
    """
    payload = dedupe_by_id(list(state.get("pending_rows") or []) + list(rows or []))
    if not payload:
        return False
    if not journal_configured():
        _queue_pending(state, payload)
        log.info(f"Jurnal v2 neconfigurat (uscat): {len(payload)} rânduri în coada locală")
        return False
    url = _signals_url() + "?mode=append"
    headers = {"x-ci-key": _alerts_key(), "Content-Type": "application/json"}
    last_err = None
    for attempt in range(3):
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=20)
            r.raise_for_status()
            state["pending_rows"] = []
            return True
        except Exception as e:
            last_err = e
            if attempt < 2:
                sleep(_PUSH_BACKOFF[attempt])
    log.error(f"Jurnal v2: livrare eșuată după 3 încercări: {last_err}")
    _queue_pending(state, payload)
    log.warning(f"Jurnal v2: {len(state['pending_rows'])} rânduri rămân în coada de livrare")
    return False


def fetch_rows(pending_only=False):
    """Citește jurnalul cloud și întoarce doar rândurile v=2, deduplicate.

    pending_only cere serverului doar nerezolvatele (?pending=1, ca v1);
    filtrul v=2 se aplică local indiferent de răspuns.
    """
    if not journal_configured():
        return []
    try:
        # ?v=2: endpoint-ul ține rândurile v2 într-o listă separată ('log2') și
        # le întoarce doar pe ele — fără cele ~3 MB de jurnal v1 la fiecare
        # buclă de 60s (ar consuma lățimea de bandă gratuită Netlify în ~3
        # săptămâni). Filtrul local v=2 de mai jos rămâne, ca plasă de siguranță.
        url = _signals_url() + "?v=2" + ("&pending=1" if pending_only else "")
        r = requests.get(url, headers={"x-ci-key": _alerts_key()}, timeout=25)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        log.warning(f"Jurnal v2: citire eșuată ({e})")
        return []
    if not isinstance(data, list):
        return []
    return dedupe_by_id([r for r in data if isinstance(r, dict) and r.get("v") == 2])


def make_patch(resolved_row):
    """Patch de rezolvare compatibil cu formatul v1 + câmpurile v2.

    Nucleul v1 ({id, res, exitPx, exitTs, rMultiple}) e identic ca formă
    cu patch-urile resolverului v1; câmpurile suplimentare (entryExec,
    fundingR, mfeR/maeR, exitReason...) poartă măsurarea v2. Dacă
    endpoint-ul ar ignora câmpurile necunoscute, rândul rămâne cu
    rMultiple dar fără exitReason — resolve_pending îl tratează ca
    nerezolvat și re-trimite patch-ul (auto-reparare, fără pierdere).
    """
    return {
        "id": resolved_row["id"],
        "res": resolved_row.get("exitReason"),
        "exitPx": resolved_row.get("exitPx"),
        "exitTs": resolved_row.get("exitTs"),
        "rMultiple": resolved_row.get("rMultiple"),
        "entryExec": resolved_row.get("entryExec"),
        "filled": resolved_row.get("filled"),
        "rPrice": resolved_row.get("rPrice"),
        "fundingR": resolved_row.get("fundingR"),
        "fundingEst": resolved_row.get("fundingEst"),
        "mfeR": resolved_row.get("mfeR"),
        "maeR": resolved_row.get("maeR"),
        "exitReason": resolved_row.get("exitReason"),
    }


def patch_rows(patches, sleep=time.sleep):
    """Trimite patch-uri de rezolvare (?mode=patch), cu retry (idempotent pe id)."""
    if not patches or not journal_configured():
        return False
    url = _signals_url() + "?mode=patch"
    headers = {"x-ci-key": _alerts_key(), "Content-Type": "application/json"}
    last_err = None
    for attempt in range(3):
        try:
            r = requests.post(url, headers=headers, json=patches, timeout=25)
            r.raise_for_status()
            return True
        except Exception as e:
            last_err = e
            if attempt < 2:
                sleep(_PUSH_BACKOFF[attempt])
    log.error(f"Jurnal v2: patch eșuat după 3 încercări: {last_err}")
    return False


def is_resolved(row):
    """Rezolvat complet = exitReason prezent (nu doar rMultiple).

    Un rând cu rMultiple dar fără exitReason înseamnă patch parțial
    aplicat de endpoint — se re-rezolvă și se re-trimite (vezi make_patch).
    """
    return row.get("exitReason") is not None


def resolve_pending(rows, bars_fn, funding_fn, fee_per_side=0.0005, slip_fn=None):
    """Rezolvă rândurile v2 nerezolvate; întoarce (patch-uri, rânduri rezolvate).

    PB1 se rezolvă pe bare M5 (resolve_sfp_row: fill în 30 min, TP1 1R +
    BE, pool TP2, time-stop); celelalte playbook-uri pe bare 4h
    (resolve_row: entryExec = open-ul barei următoare, TP1 1,5R 50%,
    TP2 3R/SL/time-stop 6 bare). bars_fn(sym, interval, limit) întoarce
    bare închise; funding_fn(sym) istoricul de funding (best-effort).
    slip_fn(sym) opțional: slippage estimat per simbol (fracțiune).
    Rândurile încă în desfășurare rămân fără patch.
    """
    patches, resolved = [], []
    by_sym = {}
    for row in rows or []:
        if row.get("v") == 2 and not is_resolved(row):
            by_sym.setdefault(row["sym"], []).append(row)
    for sym, sym_rows in by_sym.items():
        funding = []
        try:
            funding = funding_fn(sym) or []
        except Exception as e:
            log.warning(f"Jurnal v2: funding indisponibil pentru {sym} ({e}) — estimare marcată")
        slip = 0.0
        if slip_fn is not None:
            try:
                slip = float(slip_fn(sym) or 0.0)
            except Exception as e:
                log.warning(f"Jurnal v2: slippage indisponibil pentru {sym} ({e})")
        bars_cache = {}
        for row in sym_rows:
            interval = "5m" if row.get("playbook") == "PB1" else ("1h" if row.get("playbook") in DCA_PLAYBOOKS else "4h")
            if interval not in bars_cache:
                step_ms = 300_000 if interval == "5m" else (3600 * 1000 if interval == "1h" else 4 * 3600 * 1000)
                oldest = min(r["barTs"] for r in sym_rows)
                need = int((max(r["barTs"] for r in sym_rows) - oldest) / step_ms) + 400
                try:
                    bars_cache[interval] = bars_fn(sym, interval, min(1000, max(200, need))) or []
                except Exception as e:
                    log.warning(f"Jurnal v2: bare {interval} indisponibile pentru {sym} ({e})")
                    bars_cache[interval] = []
            bars = bars_cache[interval]
            if not bars:
                continue
            if row.get("playbook") == "PB1":
                out = resolve_sfp_row(row, bars, funding,
                                      fee_per_side=fee_per_side, slip_pct=slip)
            elif row.get("playbook") in ("PB6", "PB6X"):
                out = resolve_pb6_row(row, bars, funding,
                                      fee_per_side=fee_per_side, slip_pct=slip)
            elif row.get("playbook") in DCA_PLAYBOOKS:
                if "4h" not in bars_cache:
                    try:
                        bars_cache["4h"] = bars_fn(sym, "4h", 400) or []
                    except Exception as e:
                        log.warning(f"Jurnal v2: bare 4h (ctx DCA) indisponibile pentru {sym} ({e})")
                        bars_cache["4h"] = []
                out = resolve_dca_row(row, bars, bars_cache["4h"], funding)
            else:
                out = resolve_row(row, bars, funding,
                                  fee_per_side=fee_per_side, slip_pct=slip)
            if is_resolved(out):
                resolved.append(out)
                patches.append(make_patch(out))
    return patches, resolved


def posteriors_from_rows(rows):
    """Posterioare per playbook din rândurile rezolvate cu fill.

    Doar trade-urile umplute (filled=True) intră în posterior: un NOFILL
    nu e un trade, e o rată de fill separată — amestecarea lui ar dilua
    expectancy-ul măsurat. Clustering-ul pe barTs e în measure.
    """
    trades = {}
    for row in rows or []:
        if row.get("v") != 2 or not is_resolved(row):
            continue
        if row.get("filled") is not True or row.get("rMultiple") is None:
            continue
        trades.setdefault(row.get("playbook"), []).append((row["barTs"], float(row["rMultiple"])))
    out = {}
    for playbook, tr in trades.items():
        post = measure.PlaybookPosterior()
        post.update(sorted(tr))
        out[playbook] = post
    return out


# ─────────────────────────────────────────────
# STARE v2 (v2_state.json, cache Actions propriu)
# ─────────────────────────────────────────────

def default_state():
    return {
        "pending_rows": [],        # coada de livrare a jurnalului
        "local_resolved": [],      # rezolvări din rulări uscate (fără cloud)
        "journaled": {},           # id -> barTs (dedupe jurnalizare)
        "alerted": {},             # id -> barTs (dedupe alerte, marcat doar pe trimitere reușită)
        "pending_alerts": {},      # id -> rând aprobat de porți, alertă încă netrimisă
        "news_cache": {},          # cache blackout (risk.news_blackout_active)
        "context": {},             # sym -> snapshot de context la închiderea 4h
        "last_context_bar": None,  # ultima bară 4h cu snapshot
        "pb6_seen": {},            # sym -> open-ul ultimei bare 4h evaluate de PB6
        "pb6_retry": {},           # sym -> ms ultima încercare fără bară nouă
        "pb6_status": {},          # ultimul status al porților forward PB6
        "pb6x_seen": {},           # ca pb6_seen, pentru lane-ul extins PB6X
        "pb6x_retry": {},
        "pb6x_status": {},
        "pb6x_alerted": {},        # dedupe alerte PB6X (chei id:entry / id:exit)
        "pb6x_graduated": {},      # monede PB6X raportate ca absolvente (o dată)
        "dca_seen": {},            # sym -> open-ul ultimei bare 1h evaluate de DCA1H
        "dca_retry": {},           # sym -> ms ultima încercare fără bară nouă
        "dca_status": {},          # ultimul status al porților forward DCA1H
        "dca_alerted": {},         # dedupe alerte DCA (armed/fillN/exit)
        "dcax_seen": {},           # ca dca_seen, pentru lane-ul extins DCA1HX
        "dcax_retry": {},
        "dcax_status": {},
        "dcax_alerted": {},        # dedupe alerte DCA1HX
        "dcax_graduated": {},      # monede DCA1HX raportate ca absolvente (o dată)
        "dw3_seen": {},            # ca dca_seen, pentru lane-ul DW3 (ponderi 1/2/5)
        "dw3_retry": {},
        "dw3_status": {},
        "dw3_alerted": {},         # dedupe alerte DW3
        "dca1ht_seen": {},         # ca dca_seen, pentru lane-ul DCA1HT (trailing)
        "dca1ht_retry": {},
        "dca1ht_status": {},
        "dca1ht_alerted": {},      # dedupe alerte DCA1HT
        "dca1hf_seen": {},         # ca dca_seen, pentru lane-ul DCA1HF (flip la TP)
        "dca1hf_retry": {},
        "dca1hf_status": {},
        "dca1hf_alerted": {},      # dedupe alerte DCA1HF (armed/fill/flip/exit)
        "dca1hm_seen": {},         # ca dca_seen, pentru lane-ul DCA1HM (lună)
        "dca1hm_retry": {},
        "dca1hm_status": {},
        "dca1hm_alerted": {},      # dedupe alerte DCA1HM
    }


def load_state(path):
    """Încarcă starea v2; fișier lipsă/corupt → stare proaspătă (logat)."""
    state = default_state()
    if not path or not os.path.exists(path):
        return state
    try:
        with open(path) as f:
            data = json.load(f)
        if isinstance(data, dict):
            for key in state:
                if key in data:
                    state[key] = data[key]
    except Exception as e:
        log.warning(f"Stare v2 neîncărcabilă din {path} ({e}) — pornesc curat")
    return state


def save_state(path, state):
    """Salvează starea v2 atomic (tmp + replace), ca un kill să nu o corupă."""
    if not path:
        return
    try:
        tmp = f"{path}.tmp"
        with open(tmp, "w") as f:
            json.dump(state, f, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception as e:
        log.error(f"Stare v2 nesalvabilă în {path}: {e}")
