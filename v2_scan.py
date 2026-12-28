"""Entrypoint v2: trecere uscată (RUN_ONCE=1) + buclă de producție PB1.

Două moduri:
- RUN_ONCE=1: o singură trecere uscată de verificare (ca în fundația v2):
  lanțul complet pe date reale, rândurile de jurnal logate ca JSON, nimic
  trimis, nimic persistat în cloud.
- Buclă (implicit): sistemul live v2. PB1 (SFP pe DOGE/SOL) e OPRIT
  implicit din 2026-12-27 (decizia lui Mihai, după PB1X); reactivare
  doar explicită prin V2_PB1=1. Când e reactivat, la fiecare 60s, în
  ferestrele de sesiune, e scanat pe simbolurile validate; fiecare
  semnal se jurnalizează orb în jurnalul cloud (inclusiv
  cele suprimate de porți, cu motivul), resolverul v2 rezolvă rândurile
  deschise la prețuri executabile, iar alertele Telegram pleacă DOAR pentru
  semnale care trec porțile de risc ȘI au sizing > 0 din posteriorul
  bayesian (fără evidență forward, sizing = 0 și nu alertăm — capitalul
  se expune proporțional cu dovezile, masurare-v2 §1.2). La închiderea
  fiecărei bare 4h se salvează un snapshot de context (regim + trăsături)
  per simbol. Starea trăiește în v2_state.json (cache Actions propriu).

Fără credențiale (TG_TOKEN/TG_CHAT_ID/SIGNALS_URL/ALERTS_KEY lipsă) bucla
rămâne uscată: jurnalul se acumulează în coada locală din stare, rezolvările
se țin local pentru posterior, nicio scriere externă, exit 0 la oprire.

Notă de coexistență: alertele SFP v1 (scanner.py) sunt oprite implicit
din 2026-12-14 (SFP_ALERTS=0, PR #19, după PB1X), iar jurnalul PB1 v2
e oprit implicit din 2026-12-27 (V2_PB1, decizia lui Mihai). Rândurile
PB1 deja deschise se rezolvă în continuare în jurnal, silențios.
"""

import json
import logging
import os
import sys
import time

import data2
import features
import journal2
import lane_names
import measure
import playbooks
import regime
import risk
import scanner
import sfp

log = logging.getLogger("v2_scan")

DEFAULT_SYMBOLS = "DOGEUSDT,SOLUSDT,BTCUSDT,ETHUSDT"
# PB1 e validat doar pe DOGE (SOL marginal); BTC exclus (expectancy negativ
# în backtest). ROUND_STEP din sfp conține și BTC/ETH pentru niveluri, dar
# playbook-ul live rulează doar pe simbolurile validate.
DEFAULT_PB1_SYMBOLS = "DOGEUSDT,SOLUSDT"
M5_MS = 300_000
H4_MS = 4 * 3600 * 1000
PRUNE_MS = 3 * 24 * 3600 * 1000  # dedupe-urile mai vechi de 3 zile se curăță


def _env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return int(default)


def _symbols():
    raw = os.environ.get("V2_SYMBOLS", DEFAULT_SYMBOLS)
    return [s.strip().upper() for s in raw.split(",") if s.strip()]


# Jurnalul PB1 (SFP pe DOGE/SOL, sizing 0) OPRIT 2026-12-27 (decizia lui
# Mihai: „Oprește jurnalul PB1"). Motiv: PB1X a respins toate cele 12
# simboluri după costuri (DOGE −0,484R, SOL −0,563R vs +0,29R validarea
# veche); jurnalul forward nu mai poate promova nimic fără ipoteză nouă.
# Alertele SFP erau deja oprite implicit din 2026-12-14 (SFP_ALERTS=0,
# PR #19). Implicit OPRIT: fără detector, fără rânduri noi de jurnal.
# Istoricul rămâne neatins; rândurile PB1 deja deschise se rezolvă în
# continuare în jurnal, silențios. Codul SFP rămâne.
# Reactivare: V2_PB1=1 în mediul workflow-ului — doar la decizia lui Mihai.
def _pb1_enabled():
    return os.environ.get("V2_PB1", "0") == "1"


def _pb1_symbols():
    raw = os.environ.get("V2_PB1_SYMBOLS", DEFAULT_PB1_SYMBOLS)
    return [s.strip().upper() for s in raw.split(",") if s.strip()]


# PB6/PB6X RETRASE 2026-12-25 (decizia lui Mihai: „pierd extrem de mult,
# nu are niciun sens să le păstrăm"). Cifre finale forward: PB6 18 rezolvate
# 1W/17L ΣR −14,644; PB6X 63 rezolvate 9W/54L ΣR −43,309 (în pauză
# pre-angajată). Implicit OPRITE: fără detector, fără alerte Telegram, fără
# rânduri noi de jurnal. Istoricul jurnalului rămâne neatins, iar rândurile
# PB6/PB6X deja deschise se rezolvă în continuare în jurnal (fără alerte).
# Rollback: V2_PB6=1 / V2_PB6X=1 în mediul workflow-ului — doar la decizia
# lui Mihai. Lane-urile DCA1H/DCA1HX/DW3 nu sunt afectate.
def _pb6_enabled():
    return os.environ.get("V2_PB6", "0") == "1"


def _pb6_symbols():
    raw = os.environ.get("V2_PB6_SYMBOLS")
    if raw is None:
        return list(playbooks.PB6_SYMBOLS)
    return [s.strip().upper() for s in raw.split(",") if s.strip()]


def _pb6x_enabled():
    return os.environ.get("V2_PB6X", "0") == "1"


def _pb6x_symbols():
    raw = os.environ.get("V2_PB6X_SYMBOLS")
    if raw is None:
        return list(playbooks.PB6X_SYMBOLS)
    return [s.strip().upper() for s in raw.split(",") if s.strip()]


def _state_path():
    return os.environ.get("V2_STATE_FILE", "v2_state.json")


def _alerts_enabled():
    return os.environ.get("V2_ALERTS", "1") == "1"


# ─────────────────────────────────────────────
# TRECERE USCATĂ (RUN_ONCE=1) — comportamentul fundației v2, neschimbat
# ─────────────────────────────────────────────
def dry_pass():
    symbols = _symbols()
    windows_mode = os.environ.get("V2_WINDOWS", "utc")
    log.info(f"v2_scan uscat: simboluri={symbols}, ferestre PB1={windows_mode}")

    universe = data2.mexc_perp_universe(20)
    if universe is None:
        log.info("Univers MEXC perp indisponibil (403/eșec) — continui cu V2_SYMBOLS")
    else:
        log.info(f"Univers MEXC perp (top {len(universe)}): {', '.join(universe)}")

    posterior = measure.PlaybookPosterior()
    sizing_pct = measure.sizing_fraction(posterior) * 100
    log.info(f"Posterior PB1 proaspăt: prior N(0, {measure.PRIOR_SD}) — "
             f"fără evidență, sizing {sizing_pct:.2f}%")

    n_signals = 0
    for symbol in symbols:
        try:
            bars4h, src4h = data2.get_bars(symbol, "4h", 200)
            bars1h, src1h = data2.get_bars(symbol, "1h", 200)
            bars5m, src5m = data2.get_bars_with_forming(symbol, "5m", 900)
            reg = regime.classify_regime(bars4h)
            funding = data2.funding_history(symbol)
            frate = funding[-1]["r"] if funding else None
            fpct = features.funding_percentile(funding, frate) if frate is not None else None
            log.info(f"{symbol}: src 4h={src4h} 1h={src1h} 5m={src5m}, "
                     f"bare 4h={len(bars4h)} 1h={len(bars1h)} 5m={len(bars5m)}, "
                     f"regim={reg['regime']} (ADX {reg['adx']:.1f}, vol% {reg['vol_pctile']}), "
                     f"funding n={len(funding)} curent={frate} percentilă={fpct}")

            if not _pb1_enabled():
                log.info(f"{symbol}: jurnal PB1 oprit implicit (V2_PB1, decizia 2026-12-27) — fără scanare SFP")
                continue
            if symbol not in sfp.ROUND_STEP:
                log.info(f"{symbol}: în afara ROUND_STEP — PB1 nu rulează")
                continue
            if len(bars5m) < sfp.EQ_LOOKBACK + 10:
                log.info(f"{symbol}: bare M5 insuficiente pentru PB1 ({len(bars5m)})")
                continue

            sig = playbooks.pb1_sfp(symbol, bars5m, funding, windows_mode=windows_mode)
            if not sig:
                log.info(f"{symbol}: fără semnal PB1 pe ultima bară închisă")
                continue

            slip = scanner.estimate_slippage(symbol)
            sl_pct = abs(sig["entry_ref"] - sig["invalidare"]) / sig["entry_ref"]
            cost_r = features.cost_r(2 * slip, scanner.FEE_PER_SIDE, sl_pct)
            ctx = {
                "regime": reg["regime"],
                "adx": reg["adx"],
                "vol_pctile": reg["vol_pctile"],
                "src": src5m,
                "funding_percentile": fpct,
                "cost_r": cost_r,
                "sizing_pct": sizing_pct,
                "now_ms": int(time.time() * 1000),
            }
            gates = risk.evaluate_gates(sig, ctx, [])
            entry_scan = bars5m[-1]["c"]
            row = journal2.make_row(sig, ctx, gates, sizing_pct, entry_scan)
            n_signals += 1
            log.info(f"{symbol}: SEMNAL PB1 dir={sig['dir']} "
                     f"porți allowed={gates['allowed']} motive={gates['reasons']}")
            log.info(f"JURNAL_V2 {json.dumps(row, ensure_ascii=False)}")
        except Exception as e:
            log.warning(f"{symbol}: eșec la scanare ({e}) — continui cu următorul simbol")

    log.info(f"v2_scan încheiat: {n_signals} semnal(e) PB1 jurnalizate (uscat, nimic trimis)")
    if _pb6_enabled():
        _dry_pb6()
    return 0


def pb6_replay(sym, bars, start_ms, src="replay"):
    """Reluare uscată a logicii LIVE PB6 bară cu bară pe `bars` (de la `start_ms`).

    Aceleași funcții ca în producție (playbooks.pb6_donchian pe serie
    trunchiată, journal2.pb6_position_open, journal2.resolve_pb6_row) —
    nimic din backtests/sim. Fără rețea, fără alerte. Întoarce rândurile
    de jurnal (cu rezolvările în memorie pe seria completă).
    """
    rows = []
    for j in range(len(bars)):
        if bars[j]["t"] < start_ms:
            continue
        row = _pb6_apply_bar(sym, bars[:j + 1], rows, src=src, gates_fn=lambda sg: [],
                             entry_scan=bars[j]["c"])
        if row is not None:
            rows.append(row)
    return [journal2.resolve_pb6_row(r, bars, []) if r["gates"]["allowed"] else r for r in rows]


def pb6_dry_summary(per_symbol_rows, days):
    """Agregă rândurile replay-ului: rata semnalelor, motive de suprimare, sizing."""
    rows = [r for rs in per_symbol_rows.values() for r in rs]
    traded = [r for r in rows if r["gates"]["allowed"]]
    reasons = {}
    for r in rows:
        for why in r["gates"]["reasons"]:
            reasons[why] = reasons.get(why, 0) + 1
    return {"days": days, "symbols": len(per_symbol_rows), "breakouts": len(rows),
            "traded": len(traded), "suppressed": len(rows) - len(traded),
            "resolved": sum(1 for r in traded if journal2.is_resolved(r)),
            "open": sum(1 for r in traded if not journal2.is_resolved(r)),
            "reasons": reasons, "max_sizing_pct": max([r["sizingPct"] for r in rows] or [0.0]),
            "traded_per_month": len(traded) * 30.0 / days if days else None,
            "breakouts_per_month": len(rows) * 30.0 / days if days else None}


def _dry_pb6():
    """Trecere uscată PB6: ultima bară (comportamentul live) + replay pe V2_PB6_REPLAY_DAYS zile.

    Replay-ul rulează funcțiile LIVE bară cu bară (rata reală de semnal pe
    date reale). Nimic trimis, nimic persistat; PB6 nu alertează niciodată.
    """
    days = _env_int("V2_PB6_REPLAY_DAYS", 30)
    now_ms = int(time.time() * 1000)
    start_ms = (now_ms // H4_MS) * H4_MS - days * 24 * 3600 * 1000
    limit = min(960, playbooks.PB6_HISTORY_BARS + days * 6 + 20)
    per_symbol = {}
    log.info(f"PB6 uscat: {len(_pb6_symbols())} simboluri, replay {days} zile, bare cerute={limit}")
    for sym in symbols:
        try:
            bars, src = data2.get_bars(sym, "4h", limit)
            sig = playbooks.pb6_donchian(sym, bars)
            rows = pb6_replay(sym, bars, start_ms, src=src)
            per_symbol[sym] = rows
            log.info(f"{sym}: PB6 src={src} bare={len(bars)} ultima bară "
                     f"{'SEMNAL dir=' + str(sig['dir']) + ' suprimări=' + str(sig['context']['suppress']) if sig else 'fără semnal'}; "
                     f"replay: {len(rows)} breakout-uri, {sum(1 for r in rows if r['gates']['allowed'])} tranzacționate")
        except Exception as e:
            log.warning(f"{sym}: PB6 uscat eșuat ({e})")
    summ = pb6_dry_summary(per_symbol, days)
    log.info(f"PB6_DRY_SUMMARY {json.dumps(summ, ensure_ascii=False)}")
    log.info("PB6: sizing 0%, alerte: 0 în trecerea uscată (în producție: informative, V2_PB6_ALERTS)")


# ─────────────────────────────────────────────
# BUCLA DE PRODUCȚIE
# ─────────────────────────────────────────────
def _last_closed_5m_ts(now_ms):
    """Timestamp-ul (open) al ultimei bare M5 închise la momentul now_ms."""
    return (now_ms // M5_MS) * M5_MS - M5_MS


def _in_pb1_window(bar_ts, windows_mode):
    if windows_mode == "local":
        return playbooks._in_local_window(bar_ts)
    return sfp.in_window(bar_ts)


def _prune(state, now_ms):
    for key in ("journaled", "alerted"):
        state[key] = {k: v for k, v in (state.get(key) or {}).items()
                      if now_ms - int(v) <= PRUNE_MS}


def _context_snapshot(state, symbols, now_ms):
    """Snapshot de context la închiderea barei 4h (regim + trăsături).

    Regimul folosit de semnalele PB1 e cel al ultimei bare 4h închise —
    snapshot-ul se ia o singură dată per bară 4h, fără look-ahead.
    """
    bar4h = now_ms // H4_MS
    if state.get("last_context_bar") == bar4h:
        return
    for symbol in symbols:
        try:
            bars4h, src4h = data2.get_bars(symbol, "4h", 200)
            reg = regime.classify_regime(bars4h)
            funding = data2.funding_history(symbol)
            frate = funding[-1]["r"] if funding else None
            fpct = features.funding_percentile(funding, frate) if frate is not None else None
            state.setdefault("context", {})[symbol] = {
                "bar_ts": bars4h[-1]["t"] if bars4h else None,
                "regime": reg["regime"],
                "adx": reg["adx"],
                "vol_pctile": reg["vol_pctile"],
                "src": src4h,
                "funding_rate": frate,
                "funding_percentile": fpct,
            }
            log.info(f"Context 4h {symbol}: regim={reg['regime']} ADX {reg['adx']:.1f} "
                     f"vol% {reg['vol_pctile']} src={src4h} funding% {fpct}")
        except Exception as e:
            log.warning(f"Context 4h {symbol}: eșec ({e}) — păstrez snapshot-ul vechi")
    state["last_context_bar"] = bar4h


def _journal_rows(state):
    """Rândurile v2 cunoscute: cloud (dacă e configurat) + coada locală + rezolvări locale."""
    rows = []
    if journal2.journal_configured():
        rows = journal2.fetch_rows()
    rows = journal2.dedupe_by_id(rows + list(state.get("local_resolved") or [])
                                 + list(state.get("pending_rows") or []))
    return rows


def _resolve_cycle(state):
    """Rezolvă rândurile deschise și actualizează posterioarele.

    Cu credențiale: patch-uri spre cloud. Uscat: rezolvările se mută din
    coada pending în local_resolved (posterioarele rămân continue local;
    la prima rulare cu credențiale rândurile pending urcă în cloud și
    rezolvarea reală se face acolo — rândurile locale rezolvate uscat nu
    se trimit, ca să nu amestecăm măsurări din medii diferite).
    """
    if journal2.journal_configured():
        pending = journal2.fetch_rows(pending_only=True)
        # Rândurile încă nelivrate (coada locală) se rezolvă și ele local
        # după livrare; aici tratăm doar ce e deja în cloud.
        patches, resolved = journal2.resolve_pending(
            pending,
            bars_fn=lambda s, iv, lim: data2.get_bars(s, iv, lim)[0],
            funding_fn=data2.funding_history,
            fee_per_side=scanner.FEE_PER_SIDE,
            slip_fn=scanner.estimate_slippage,
        )
        if patches:
            ok = journal2.patch_rows(patches)
            log.info(f"Resolver v2: {len(resolved)} rânduri rezolvate, patch {'ok' if ok else 'EȘUAT (se reîncearcă)'}")
    else:
        pending = [r for r in (state.get("pending_rows") or []) if not journal2.is_resolved(r)]
        patches, resolved = journal2.resolve_pending(
            pending,
            bars_fn=lambda s, iv, lim: data2.get_bars(s, iv, lim)[0],
            funding_fn=data2.funding_history,
            fee_per_side=scanner.FEE_PER_SIDE,
            slip_fn=scanner.estimate_slippage,
        )
        if resolved:
            done_ids = {r["id"] for r in resolved}
            state["pending_rows"] = [r for r in state.get("pending_rows") or []
                                     if r.get("id") not in done_ids]
            state.setdefault("local_resolved", []).extend(resolved)
            log.info(f"Resolver v2 (uscat): {len(resolved)} rânduri rezolvate local")
    posteriors = journal2.posteriors_from_rows(_journal_rows(state))
    # Alerte de ieșire PB6/PB6X doar dacă lane-ul e reactivat explicit
    # (retragere 2026-12-25); rezolvarea în jurnal continuă oricum, mai sus.
    for lane, prefix, enabled in (("PB6", "pb6", _pb6_enabled()),
                                  ("PB6X", "pb6x", _pb6x_enabled())):
        if not enabled:
            continue
        post = posteriors.get(lane) or measure.PlaybookPosterior()
        _pb6_send_exit_alerts(state, resolved, post, measure.promotion_status(post),
                              lane=lane, prefix=prefix)
    # Alerte de ieșire DCA1HF / DCA1HM doar dacă lane-ul e reactivat explicit
    # (retragere 2026-12-27 / 2026-12-28); rezolvarea în jurnal continuă oricum, mai sus.
    for lane, prefix, enabled in (("DCA1H", "dca", True), ("DCA1HX", "dcax", True),
                                  ("DW3", "dw3", True), ("DCA1HT", "dca1ht", True),
                                  ("DCA1HM", "dca1hm", _dca1hm_enabled()),
                                  ("DCA1HF", "dca1hf", _dca1hf_enabled())):
        if not enabled:
            continue
        dca_post = posteriors.get(lane) or measure.PlaybookPosterior()
        _dca_send_exit_alerts(state, resolved, dca_post, measure.promotion_status(dca_post),
                              playbook=lane, prefix=prefix)
    return posteriors


def build_pb1_message(row, posterior):
    """Mesaj Telegram PB1 v2: niveluri + sizing din posterior + context."""
    from fmt import fmt_price

    d = row["dir"]
    ctx = row.get("context") or {}
    arrow = "🟢 LONG" if d == 1 else "🔴 SHORT"
    sizing = row.get("sizingPct") or 0.0
    lines = [
        f"🎯 <b>PB1 v2 — SFP Sweep &amp; Reclaim</b> · {row['sym']} {arrow}",
        f"Limit (nivel recuperat): <b>{fmt_price(row['entryRef'])}</b> · valabil 30 min",
        f"SL: {fmt_price(row['invalidare'])} ({row['slPct'] * 100:.2f}%)",
        f"TP1: {fmt_price(row['tp1'])} (1R, închide 50%, SL → BE)",
        f"TP2: {fmt_price(row['tp2'])} (pool opus)",
        f"Risc propus: <b>{sizing:.2f}%</b> din cont (posterior PB1: "
        f"P(edge&gt;0)={posterior.p_edge:.2f}, n={posterior.n}, "
        f"expectancy {posterior.post_mean:+.2f}R)",
        f"Regim 4h: {ctx.get('regime')} · funding grad {ctx.get('funding_grade')} · "
        f"cost {ctx.get('cost_r') if ctx.get('cost_r') is None else round(ctx['cost_r'], 3)}R",
        "Execuție discreționară — verifică graficul înainte de intrare.",
    ]
    return "\n".join(lines)


def _retry_pending_alerts(state, now_ms, posterior):
    """Reîncearcă alertele aprobate dar netrimise (eșec Telegram/blackout).

    Limit-ul PB1 e valabil 30 min de la barTs: alertele expirate se aruncă
    (setup-ul nu mai e acționabil; rândul rămâne în jurnal pentru măsurare).
    În blackout nu trimitem, dar păstrăm alerta pentru după fereastră.
    """
    pending = state.setdefault("pending_alerts", {})
    for row_id, row in list(pending.items()):
        if now_ms > row["barTs"] + playbooks.LIMIT_VALID_MS:
            del pending[row_id]
            log.info(f"{row['sym']}: alertă PB1 v2 expirată (30 min) — aruncată, rândul rămâne în jurnal")
            continue
        if risk.news_blackout_active(now_ms, state.setdefault("news_cache", {})):
            continue
        if scanner.send_telegram(build_pb1_message(row, posterior)):
            state.setdefault("alerted", {})[row_id] = row["barTs"]
            del pending[row_id]
            log.info(f"{row['sym']}: alertă PB1 v2 trimisă (retry)")
        else:
            log.warning(f"{row['sym']}: alertă PB1 v2 încă NETRIMISĂ — reîncerc la iterația următoare")


def _scan_pb1(state, now_ms, posteriors, windows_mode):
    """O trecere PB1: detectează, jurnalizează orb, alertează doar prin porți."""
    posterior = posteriors.get("PB1") or measure.PlaybookPosterior()
    if _alerts_enabled():
        _retry_pending_alerts(state, now_ms, posterior)
    bar_ts = _last_closed_5m_ts(now_ms)
    if not _in_pb1_window(bar_ts, windows_mode):
        return 0
    sizing_pct = measure.sizing_fraction(posterior) * 100
    open_positions = [
        {"sym": r["sym"], "dir": r["dir"], "sizingPct": r.get("sizingPct") or 0.0}
        for r in _journal_rows(state)
        if r.get("filled") is True and not journal2.is_resolved(r)
    ]
    n_new = 0
    for symbol in _pb1_symbols():
        try:
            bars5m, src5m = data2.get_bars_with_forming(symbol, "5m", 900)
            if len(bars5m) < sfp.EQ_LOOKBACK + 10:
                continue
            funding = data2.funding_history(symbol)
            sig = playbooks.pb1_sfp(symbol, bars5m, funding,
                                    windows_mode=windows_mode, now_ms=now_ms)
            if not sig:
                continue
            row_id = f"PB1-{symbol}-{sig['bar_ts']}"
            if row_id in (state.get("journaled") or {}):
                continue  # deja jurnalizat pe bara asta (dedupe între iterații)
            slip = scanner.estimate_slippage(symbol)
            sl_pct = abs(sig["entry_ref"] - sig["invalidare"]) / sig["entry_ref"]
            # Cost rotund în R, aceeași contabilitate ca resolverul:
            # 2 legi × (fee + slip) / sl_pct.
            cost_r = 2 * (scanner.FEE_PER_SIDE + slip) / sl_pct if sl_pct > 0 else None
            snap = (state.get("context") or {}).get(symbol) or {}
            ctx = {
                "regime": snap.get("regime"),
                "adx": snap.get("adx"),
                "vol_pctile": snap.get("vol_pctile"),
                "src": src5m,
                "funding_percentile": snap.get("funding_percentile"),
                "cost_r": cost_r,
                "sizing_pct": sizing_pct,
                "now_ms": now_ms,
                "news_cache": state.setdefault("news_cache", {}),
                "session_bar_ts": sig["bar_ts"],
            }
            gates = risk.evaluate_gates(sig, ctx, open_positions)
            # Porțile de măsurare: fără evidență forward nu expunem capital.
            if measure.paused(posterior):
                gates["reasons"].append("playbook_pauzat")
            elif sizing_pct <= 0:
                gates["reasons"].append("sizing_zero_fara_evidenta")
            gates["allowed"] = not gates["reasons"]

            entry_scan = bars5m[-1]["c"]
            row = journal2.make_row(sig, ctx, gates, sizing_pct, entry_scan,
                                    band=os.environ.get("V2_BAND", "confirmatory"))
            journal2.push_rows([row], state)
            state.setdefault("journaled", {})[row_id] = sig["bar_ts"]
            n_new += 1
            log.info(f"{symbol}: SEMNAL PB1 dir={sig['dir']} bar={sig['bar_ts']} "
                     f"porți allowed={gates['allowed']} motive={gates['reasons']} "
                     f"sizing={sizing_pct:.2f}%")

            if not gates["allowed"] or not _alerts_enabled():
                continue
            if row_id in (state.get("alerted") or {}):
                continue
            if scanner.send_telegram(build_pb1_message(row, posterior)):
                state.setdefault("alerted", {})[row_id] = sig["bar_ts"]
                open_positions.append({"sym": symbol, "dir": sig["dir"],
                                       "sizingPct": sizing_pct})
                log.info(f"{symbol}: alertă PB1 v2 trimisă")
            else:
                # Marcarea se face doar pe trimitere reușită; rândul aprobat
                # intră în coada de retry (expiră la 30 min de la barTs).
                state.setdefault("pending_alerts", {})[row_id] = row
                log.warning(f"{symbol}: alertă PB1 v2 NETRIMISĂ — intră în coada de retry")
        except Exception as e:
            log.warning(f"{symbol}: eșec PB1 ({e}) — continui")
    return n_new



# ─────────────────────────────────────────────
# PB6 — Donchian 4h, lane exploratoriu: jurnal orb, sizing 0.
# Alerte Telegram INFORMATIVE din 14 decembrie 2026 (decizia lui Mihai):
# etichetate exploratoriu/nevalidat, cu statistica forward în mesaj,
# fără sugestie de risc. Jurnalizarea și măsurarea nu se schimbă.
# ─────────────────────────────────────────────
PB6_CATCHUP_MAX = 12           # bare 4h recuperate după o pauză a buclei (2 zile)
PB6_RETRY_MS = 5 * 60 * 1000   # fără bară nouă la sursă: reîncerc la 5 min
PB6_ALERT_MAX_AGE_MS = 8 * 60 * 60 * 1000  # alerte de intrare doar proaspete (2 bare 4h)


def _pb6_alerts_enabled():
    return _alerts_enabled() and os.environ.get("V2_PB6_ALERTS", "1") == "1"


def _pb6_charts_enabled():
    return os.environ.get("V2_PB6_CHARTS", "1") == "1"


def _pb6_send_with_chart(row, text, kind, bars=None):
    """Trimite alerta PB6 cu grafic PNG (caption = textul alertei).

    Graficul eșuează grațios: fără PNG, alerta pleacă doar text.
    Returnează True doar dacă Telegram confirmă livrarea.
    """
    if _pb6_charts_enabled():
        if bars is None:
            try:
                bars, _src = data2.get_bars(row["sym"], "4h", 400)
            except Exception as e:
                log.warning(f"{row['sym']}: bare pentru grafic indisponibile ({e})")
                bars = None
        if bars:
            import chart as chart_mod
            png = chart_mod.render_pb6_chart(bars, row, kind)
            if png:
                return scanner.send_telegram_photo(png, text)
    return scanner.send_telegram(text)


def _pb6_stats_line(posterior, status, lane="PB6"):
    return (f"Forward {lane}: n={posterior.n}, expectancy {posterior.mean_r:+.3f}R, "
            f"P(edge&gt;0)={posterior.p_edge:.2f} · status: {status}")


def build_pb6_entry_message(row, posterior, status, lane="PB6"):
    """Alertă informativă PB6 la intrare: prețuri concrete, etichetată
    exploratoriu, fără risc propus. PB6 nu are TP fix (ieșirea e pe
    canalul invers de 10 bare); reperele +1R/+2R/+3R sunt niveluri de
    referință pentru management discreționar, nu ieșiri ale strategiei."""
    from fmt import fmt_price

    d = row["dir"]
    arrow = "🟢 LONG" if d == 1 else "🔴 SHORT"
    ctx = row.get("context") or {}
    cost_r = ctx.get("cost_r")
    entry = row["entryRef"]
    risk_px = abs(entry - row["invalidare"])
    r1 = entry + d * risk_px
    r2 = entry + d * 2 * risk_px
    r3 = entry + d * 3 * risk_px
    exit_ch = ctx.get("exit_ch")
    exit_line = "Ieșire strategie: canal invers 10 bare 4h"
    if exit_ch is not None:
        sens = "sub" if d == 1 else "peste"
        exit_line += f" — declanșator curent: close 4h {sens} {fmt_price(exit_ch)} (nivelul se mișcă la fiecare bară)"
    lines = [
        f"📋 <b>{lane} EXPLORATORIU — Donchian 4h</b> · " + f"{row['sym']} {arrow}",
        "⚠️ Strategie NEVALIDATĂ, pe hârtie (sizing 0) — semnal informativ, fără sugestie de risc.",
        f"Entry ≈ <b>{fmt_price(entry)}</b> (open-ul barei 4h următoare; referință: close-ul barei de semnal)",
        f"SL: <b>{fmt_price(row['invalidare'])}</b> ({row['slPct'] * 100:.2f}%, 2×ATR)",
        f"Repere: +1R {fmt_price(r1)} · +2R {fmt_price(r2)} · +3R {fmt_price(r3)}",
        exit_line + (f" · cost {cost_r:.3f}R" if cost_r is not None else ""),
        _pb6_stats_line(posterior, status, lane),
        "Dacă tranzacționezi discreționar, verifică graficul — dovada forward e cea de mai sus.",
    ]
    return "\n".join(lines)


def build_pb6_exit_message(row, posterior, status, lane="PB6"):
    """Alertă informativă PB6 la ieșire: rezultat pe hârtie + statistica actualizată."""
    from fmt import fmt_price

    arrow = "🟢 LONG" if row["dir"] == 1 else "🔴 SHORT"
    r = row.get("rMultiple") or 0.0
    icon = "✅" if r > 0 else "❌"
    lines = [
        f"📋 <b>{lane} EXPLORATORIU — ieșire</b> · {row['sym']} {arrow} {icon}",
        f"Rezultat pe hârtie: <b>{r:+.3f}R</b> · motiv: {row.get('exitReason')}",
        f"Entry {fmt_price(row.get('entryExec') or row['entryRef'])} → ieșire {fmt_price(row.get('exitPx'))}",
        _pb6_stats_line(posterior, status, lane),
    ]
    return "\n".join(lines)


def build_pb6_status_message(status, posterior, lane="PB6"):
    """Alertă la tranziția de status PB6 (pauză / candidat la promovare)."""
    if status == "pause":
        head = f"⏸️ <b>{lane} — PAUZĂ</b>: dovada forward e slabă"
    else:
        head = f"🎓 <b>{lane} — CANDIDAT la promovare</b>: dovada forward e tare"
    return "\n".join([
        head,
        _pb6_stats_line(posterior, status, lane),
        "Sizing rămâne 0 — promovarea la bani reali cere decizia lui Mihai.",
    ])


def _pb6_send_entry_alert(state, row, posterior, status, now_ms, bars=None, lane="PB6", prefix="pb6"):
    """Trimite alerta de intrare PB6 o singură dată; marchează doar după succes.

    În blackout de știri amână (reîncearcă la iterația următoare cât timp
    semnalul e proaspăt). Semnalele mai vechi de PB6_ALERT_MAX_AGE_MS se
    marchează „skipped" — fără spam de backlog după pauze/catch-up.
    """
    if not _pb6_alerts_enabled() or not (row.get("gates") or {}).get("allowed"):
        return False
    alerted = state.setdefault(f"{prefix}_alerted", {})
    key = f"{row['id']}:entry"
    if key in alerted:
        return False
    if now_ms - int(row["barTs"]) > PB6_ALERT_MAX_AGE_MS:
        alerted[key] = "skipped_stale"
        return False
    reasons = (row.get("context") or {}).get("alert_gates") or []
    if "blackout_stiri" in reasons and risk.news_blackout_active(
            now_ms, state.setdefault("news_cache", {})):
        log.info(f"{row['sym']}: alertă PB6 amânată (blackout știri), reîncerc la următoarea iterație")
        return False
    if _pb6_send_with_chart(row, build_pb6_entry_message(row, posterior, status, lane), "entry", bars):
        alerted[key] = row["barTs"]
        return True
    return False


def _pb6_retry_entry_alerts(state, now_ms, posterior, status, lane="PB6", prefix="pb6"):
    """Reîncearcă alertele de intrare PB6 neexpediate (eșec trimitere/blackout)."""
    if not _pb6_alerts_enabled():
        return 0
    n = 0
    for row in _journal_rows(state):
        if row.get("playbook") != lane or journal2.is_resolved(row):
            continue
        if _pb6_send_entry_alert(state, row, posterior, status, now_ms, lane=lane, prefix=prefix):
            n += 1
    return n


def _pb6_send_exit_alerts(state, resolved_rows, posterior, status, lane="PB6", prefix="pb6"):
    """Alerte de ieșire PB6 pentru rândurile rezolvate în acest ciclu (o singură dată)."""
    if not _pb6_alerts_enabled() or not journal2.journal_configured():
        return 0
    alerted = state.setdefault(f"{prefix}_alerted", {})
    n = 0
    for row in resolved_rows or []:
        if row.get("playbook") != lane or not (row.get("gates") or {}).get("allowed"):
            continue
        key = f"{row['id']}:exit"
        if key in alerted:
            continue
        if _pb6_send_with_chart(row, build_pb6_exit_message(row, posterior, status, lane), "exit"):
            alerted[key] = row.get("exitTs")
            n += 1
    return n


def _pb6_apply_bar(sym, sub, rows_sym, *, src, gates_fn, entry_scan, playbook="PB6"):
    """Evaluează ultima bară din `sub` (seria trunchiată la ea) și întoarce rândul PB6 sau None.

    `rows_sym` = rândurile PB6 ale simbolului; cele nerezolvate se rezolvă în
    memorie pe `sub` (cauzal) ca starea de poziție să fie cea de la bara de
    semnal. Nu trimite nimic: jurnalizarea o face apelantul.
    """
    sig = playbooks.pb6_donchian(sym, sub)
    if not sig:
        return None
    sig["playbook"] = playbook
    local = [r if (journal2.is_resolved(r) or not (r.get("gates") or {}).get("allowed"))
             else journal2.resolve_pb6_row(r, sub, []) for r in rows_sym]
    suppress = list(sig["context"]["suppress"])
    if journal2.pb6_position_open(local, sym, sig["bar_ts"], playbook):
        suppress.append("position_open")
    reg = regime.classify_regime(sub)
    last10 = sub[-10:]
    exit_ch = (min(b["l"] for b in last10) if sig["dir"] == 1
               else max(b["h"] for b in last10))
    sig["context"].update({"regime": reg["regime"], "adx": reg["adx"],
                           "vol_pctile": reg["vol_pctile"], "src": src,
                           "exit_ch": exit_ch})
    alert_gates = gates_fn(sig)
    row = journal2.make_pb6_row(sig, suppress, alert_gates, entry_scan)
    return row


def _pb6_alert_gates(sig, now_ms, news_cache, open_positions):
    """Porțile de risc la nivel de ALERTĂ (informativ): PB6 nu alertează oricum."""
    ctx = {"cost_r": sig["context"].get("cost_r"), "sizing_pct": playbooks.PB6_SIZING_PCT,
           "now_ms": now_ms, "news_cache": news_cache}
    return risk.evaluate_gates(sig, ctx, open_positions)["reasons"]


def _scan_pb6_lane(state, now_ms, posteriors, playbook, symbols, prefix):
    """O trecere PB6: la fiecare bară 4h nouă închisă, per simbol.

    Jurnalizează orb (inclusiv suprimatele, cu motiv). Lane exploratoriu,
    sizing 0 (playbooks.PB6_SIZING_PCT); alertele Telegram sunt informative
    (V2_PB6_ALERTS, decizia lui Mihai 2026-12-14) și nu schimbă măsurarea.
    Era începe la deploy: prima vedere a unui simbol doar înregistrează bara
    curentă (fără backfill). După o pauză a buclei se recuperează bare
    (maxim PB6_CATCHUP_MAX), în ordine, cu starea de poziție recalculată.
    """
    posterior = posteriors.get(playbook) or measure.PlaybookPosterior()
    status = measure.promotion_status(posterior)
    prev = (state.get(f"{prefix}_status") or {}).get("status")
    state[f"{prefix}_status"] = {"status": status, "n": posterior.n, "p_edge": posterior.p_edge,
                           "mean_r": posterior.mean_r, "sizing_pct": playbooks.PB6_SIZING_PCT}
    if status != prev and status in ("pause", "candidate"):
        log.warning(f"{playbook} status → {status.upper()} (n={posterior.n}, P(edge>0)={posterior.p_edge:.2f}, "
                    f"expectancy {posterior.mean_r:+.3f}R): de RAPORTAT lui Mihai; sizing rămâne 0 "
                    f"(decizia îi aparține)")
        if _pb6_alerts_enabled() and journal2.journal_configured():
            scanner.send_telegram(build_pb6_status_message(status, posterior, playbook))
    _pb6_retry_entry_alerts(state, now_ms, posterior, status, lane=playbook, prefix=prefix)
    expected_last = (now_ms // H4_MS) * H4_MS - H4_MS  # open-ul ultimei bare care ar trebui să fie închisă
    seen = state.setdefault(f"{prefix}_seen", {})
    retry = state.setdefault(f"{prefix}_retry", {})
    all_rows = None
    n_new = 0
    for sym in symbols:
        last_seen = seen.get(sym)
        if last_seen is not None and last_seen >= expected_last:
            continue
        if now_ms - int(retry.get(sym) or 0) < PB6_RETRY_MS:
            continue
        try:
            bars, src = data2.get_bars(sym, "4h", playbooks.PB6_HISTORY_BARS)
            bars = [b for b in bars if b["t"] + H4_MS <= now_ms]  # defensiv: doar bare închise
            if len(bars) < playbooks.PB6_MIN_BARS + 1:
                log.warning(f"{sym}: {playbook} — doar {len(bars)} bare 4h (< {playbooks.PB6_MIN_BARS + 1}), sar")
                retry[sym] = now_ms
                continue
            if last_seen is None:
                seen[sym] = bars[-1]["t"]
                log.info(f"{sym}: {playbook} — era începe la deploy (bară de pornire {bars[-1]['t']}), fără backfill")
                continue
            todo = [j for j in range(len(bars)) if bars[j]["t"] > last_seen][-PB6_CATCHUP_MAX:]
            if not todo:
                retry[sym] = now_ms  # sursa nu are încă bara nouă
                continue
            if bars[todo[0]]["t"] - last_seen > H4_MS:
                log.warning(f"{sym}: {playbook} — gol în date între {last_seen} și {bars[todo[0]]['t']} "
                            f"(mai mult de {PB6_CATCHUP_MAX} bare sau lipsă la sursă)")
            if all_rows is None:
                all_rows = [r for r in _journal_rows(state) if r.get("playbook") == playbook]
            rows_sym = [r for r in all_rows if r.get("sym") == sym]
            open_positions = [{"sym": r["sym"], "dir": r["dir"], "sizingPct": 0.0}
                              for r in all_rows if r.get("filled") is True and not journal2.is_resolved(r)]
            for j in todo:
                sub = bars[:j + 1]
                row = _pb6_apply_bar(
                    sym, sub, rows_sym, src=src,
                    gates_fn=lambda sg: _pb6_alert_gates(sg, now_ms, state.setdefault("news_cache", {}),
                                                         open_positions),
                    entry_scan=sub[-1]["c"], playbook=playbook)
                if row is None or row["id"] in (state.get("journaled") or {}):
                    continue
                row["context"]["paused"] = status == "pause"
                journal2.push_rows([row], state)
                state.setdefault("journaled", {})[row["id"]] = row["barTs"]
                rows_sym.append(row)
                all_rows.append(row)
                n_new += 1
                log.info(f"{sym}: SEMNAL {playbook} dir={row['dir']} bar={row['barTs']} "
                         f"{'TRANZACȚIONAT (sizing 0)' if row['gates']['allowed'] else 'SUPRIMAT'} "
                         f"motive={row['gates']['reasons']} alert_gates={row['context']['alert_gates']}")
                _pb6_send_entry_alert(state, row, posterior, status, now_ms, bars=bars,
                                      lane=playbook, prefix=prefix)
            seen[sym] = bars[todo[-1]]["t"]
            retry.pop(sym, None)
        except Exception as e:
            log.warning(f"{sym}: eșec {playbook} ({e}) — continui")
    return n_new


def _scan_pb6(state, now_ms, posteriors):
    return _scan_pb6_lane(state, now_ms, posteriors, "PB6", _pb6_symbols(), "pb6")


def _pb6x_graduation_check(state):
    """Absolvire per monedă PB6X: n≥30 și P(edge>0)≥0,90 → raport unic.

    Absolvirea nu schimbă sizing-ul (rămâne 0): e semnalul că moneda
    merită o decizie de promovare a lui Mihai, cu dovada ei proprie.
    """
    if not _pb6_alerts_enabled() or not journal2.journal_configured():
        return 0
    graduated = state.setdefault("pb6x_graduated", {})
    by_sym = {}
    for row in _journal_rows(state):
        if row.get("playbook") != "PB6X" or not journal2.is_resolved(row):
            continue
        if row.get("filled") is not True or row.get("rMultiple") is None:
            continue
        by_sym.setdefault(row["sym"], []).append((row["barTs"], float(row["rMultiple"])))
    n = 0
    for sym, trades in by_sym.items():
        if sym in graduated:
            continue
        post = measure.PlaybookPosterior().update(trades)
        if post.n >= 30 and post.p_edge >= 0.90 and post.mean_r > 0:
            msg = "\n".join([
                f"🎓 <b>PB6X — monedă absolventă: {sym}</b>",
                _pb6_stats_line(post, "candidate", f"PB6X/{sym}"),
                "Dovada forward per monedă e tare. Sizing rămâne 0 — "
                "promovarea monedei cere decizia lui Mihai.",
            ])
            if scanner.send_telegram(msg):
                graduated[sym] = post.n
                n += 1
    return n


def _scan_pb6x(state, now_ms, posteriors):
    n = _scan_pb6_lane(state, now_ms, posteriors, "PB6X", _pb6x_symbols(), "pb6x")
    _pb6x_graduation_check(state)
    return n




# -------------------------------------------------------------------------------------------------- DCA1H
# Scara DCA Fibonacci pe 1h — câștigătorul SEARCH lotului 6. Lane exploratoriu: jurnal orb, sizing 0,
# alerte informative (armat/umplere/ieșire/status) cu grafice. Reguli înghețate: docs/briefs/DCA-live-integration.md.
DCA_CATCHUP_MAX = 48           # bare 1h recuperate după o pauză a buclei (2 zile)
DCA_RETRY_MS = 5 * 60 * 1000
DCA_ALERT_MAX_AGE_MS = 8 * 60 * 60 * 1000  # alerte de armare doar proaspete


def _dca_enabled():
    return os.environ.get("V2_DCA", "1") == "1"


def _dca_symbols():
    raw = os.environ.get("V2_DCA_SYMBOLS")
    if not raw:
        return list(playbooks.DCA_SYMBOLS)
    return [s.strip() for s in raw.split(",") if s.strip()]


def _dca_alerts_enabled():
    return _alerts_enabled() and os.environ.get("V2_DCA_ALERTS", "1") == "1"


def _dca_charts_enabled():
    return os.environ.get("V2_DCA_CHARTS", "1") == "1"


def _dcax_enabled():
    return os.environ.get("V2_DCAX", "1") == "1"


def _dcax_symbols():
    raw = os.environ.get("V2_DCAX_SYMBOLS")
    if raw:
        return [s.strip().upper() for s in raw.split(",") if s.strip()]
    return list(playbooks.DCA1HX_SYMBOLS)


def _dcax_alerts_enabled():
    return _alerts_enabled() and os.environ.get("V2_DCAX_ALERTS", "1") == "1"


def _dcax_charts_enabled():
    return os.environ.get("V2_DCAX_CHARTS", "1") == "1"


# Lane DW3: aceeași scară ca DCA1H pe aceleași 12 monede, ponderi 1/2/5
# (câștigătorul lotului 8 pe date suprapuse) — exploratoriu, pe hârtie.
def _dw3_enabled():
    return os.environ.get("V2_DW3", "1") == "1"


def _dw3_symbols():
    raw = os.environ.get("V2_DW3_SYMBOLS")
    if raw:
        return [s.strip().upper() for s in raw.split(",") if s.strip()]
    return list(playbooks.DW3_SYMBOLS)


def _dw3_alerts_enabled():
    return _alerts_enabled() and os.environ.get("V2_DW3_ALERTS", "1") == "1"


def _dw3_charts_enabled():
    return os.environ.get("V2_DW3_CHARTS", "1") == "1"


# Lane DCA1HT: aceeași scară ca DCA1H pe aceleași 12 monede, ieșire varianta A
# (jumătate la țintă + trailing 1×ATR pe rest; test 2026-12-26 corectat
# 2026-12-27: +0,130R, 4,53 R/lună vs baza +0,120R / 4,19; inițial
# +0,141R/4,92, greșit) — exploratoriu, pe hârtie, era 2026-12-26.
def _dca1ht_enabled():
    return os.environ.get("V2_DCA1HT", "1") == "1"


def _dca1ht_symbols():
    raw = os.environ.get("V2_DCA1HT_SYMBOLS")
    if raw:
        return [s.strip().upper() for s in raw.split(",") if s.strip()]
    return list(playbooks.DCA1HT_SYMBOLS)


def _dca1ht_alerts_enabled():
    return _alerts_enabled() and os.environ.get("V2_DCA1HT_ALERTS", "1") == "1"


def _dca1ht_charts_enabled():
    return os.environ.get("V2_DCA1HT_CHARTS", "1") == "1"


# Lane DCA1HF RETRAS 2026-12-27 (decizia lui Mihai: „Oprește lane-ul flip
# DCA1HF"). Aceeași scară ca DCA1H pe aceleași 12 monede, ieșire flip la TP
# (închidere integrală la țintă + deschidere inversă aceeași mărime, stop
# dincolo de extrem +0,1×ATR, țintă originea piciorului). Testul inițial
# 2026-12-26 (+0,154R) era greșit: stopul flip era verificat abia din bara
# următoare intrării la țintă. Corectat 2026-12-27: +0,090R, 5/333 flip-uri
# câștigătoare — pierde față de baza DCA1H (+0,120R). Implicit OPRIT: fără
# detector, fără alerte Telegram, fără rânduri noi de jurnal. Istoricul
# jurnalului rămâne neatins, iar rândurile DCA1HF deja deschise se rezolvă
# în continuare în jurnal (fără alerte). Codul flip (flip_exit/dca_replay
# din journal2.py) rămâne, marcat retras. Rollback: V2_DCA1HF=1 în mediul
# workflow-ului — doar la decizia lui Mihai. DCA1H/DCA1HX/DW3/DCA1HT
# neafectate. Era lane-ului: 2026-12-26 → 2026-12-27.
def _dca1hf_enabled():
    return os.environ.get("V2_DCA1HF", "0") == "1"


def _dca1hf_symbols():
    raw = os.environ.get("V2_DCA1HF_SYMBOLS")
    if raw:
        return [s.strip().upper() for s in raw.split(",") if s.strip()]
    return list(playbooks.DCA1HF_SYMBOLS)


def _dca1hf_alerts_enabled():
    return _alerts_enabled() and os.environ.get("V2_DCA1HF_ALERTS", "1") == "1"


def _dca1hf_charts_enabled():
    return os.environ.get("V2_DCA1HF_CHARTS", "1") == "1"


# Lane DCA1HM „DCA lună": aceeași scară ca DCA1H pe aceleași 12 monede,
# filtru de calendar V2 (test 2026-12-28 pre-înregistrat, contor 84):
# setup acceptat doar dacă declanșatorul MSS e în ±3 zile de lună plină
# (long) / lună nouă (short). Backtest n=201, +0,445R, 3,10 R/lună,
# p=0,000087, trece Holm cumulat m=84, dar R/lună sub bază — exploratoriu,
# pe hârtie, era 2026-12-28, decizia lui Mihai.
# RETRAS 2026-12-28 (decizia lui Mihai): pe istoricul nevăzut 2020–2023
# filtrul nu se replică (lot lunar P1: diferență +0,009R, p=0,92; P2 pe preț:
# semn opus). Implicit OPRIT: fără detector, alerte sau rânduri noi; istoricul
# rămâne, rândurile deschise se rezolvă silențios. Rollback: V2_DCA1HM=1,
# doar la decizia lui Mihai.
def _dca1hm_enabled():
    return os.environ.get("V2_DCA1HM", "0") == "1"


def _dca1hm_symbols():
    raw = os.environ.get("V2_DCA1HM_SYMBOLS")
    if raw:
        return [s.strip().upper() for s in raw.split(",") if s.strip()]
    return list(playbooks.DCA1HM_SYMBOLS)


def _dca1hm_alerts_enabled():
    return _alerts_enabled() and os.environ.get("V2_DCA1HM_ALERTS", "1") == "1"


def _dca1hm_charts_enabled():
    return os.environ.get("V2_DCA1HM_CHARTS", "1") == "1"


def _dca_lane_alerts_enabled(playbook):
    if playbook == "DCA1HF":
        return _dca1hf_alerts_enabled()
    if playbook == "DCA1HM":
        return _dca1hm_alerts_enabled()
    if playbook == "DCA1HT":
        return _dca1ht_alerts_enabled()
    if playbook == "DW3":
        return _dw3_alerts_enabled()
    return _dcax_alerts_enabled() if playbook == "DCA1HX" else _dca_alerts_enabled()


def _dca_lane_charts_enabled(playbook):
    if playbook == "DCA1HF":
        return _dca1hf_charts_enabled()
    if playbook == "DCA1HM":
        return _dca1hm_charts_enabled()
    if playbook == "DCA1HT":
        return _dca1ht_charts_enabled()
    if playbook == "DW3":
        return _dw3_charts_enabled()
    return _dcax_charts_enabled() if playbook == "DCA1HX" else _dca_charts_enabled()


DW3_LABEL = ("DCA ponderi mari (DW3) EXPLORATORIU — ponderi 1/2/5, câștigător lot 8 pe date suprapuse, "
             "neconfirmat forward; sizing 0")
DCA1HT_LABEL = ("DCA trailing (DCA1HT) EXPLORATORIU — jumătate la țintă + trailing 1×ATR pe rest, "
                "test 2026-12-26 corectat +0,130R pe date deja văzute, neconfirmat forward; sizing 0")
DCA1HM_LABEL = ("DCA lună (DCA1HM) EXPLORATORIU — doar ±3 zile de lună plină (long) / lună nouă "
                "(short), test calendar 2026-12-28 +0,445R (n=201) dar R/lună sub bază, "
                "neconfirmat forward; sizing 0")
DCA1HF_LABEL = ("DCA1HF EXPLORATORIU — flip la TP (închidere la țintă + invers aceeași "
                "mărime), test 2026-12-26 +0,154R pe date deja văzute, profil loterie "
                "31/333 flip-uri câștigătoare, neconfirmat forward; sizing 0")


def _dca_stats_line(posterior, status, playbook="DCA1H"):
    return (f"Forward {lane_names.lane_display_name(playbook)}: n={posterior.n}, expectancy {posterior.mean_r:+.3f}R, "
            f"P(edge&gt;0)={posterior.p_edge:.2f} · status: {status}")


def build_dca_armed_message(row, posterior, status, playbook="DCA1H"):
    """Alertă DCA la armare (MSS 1h): nivelurile scării cu prețuri concrete."""
    from fmt import fmt_price

    arrow = "🟢 LONG" if row["dir"] == 1 else "🔴 SHORT"
    ctx = row.get("context") or {}
    ladder = ctx.get("ladder") or []
    from chart import dca_level_names
    names = dca_level_names(ladder)
    if playbook == "DCA1HF":
        head = f"📋 <b>DCA1HF EXPLORATORIU — scară Fibonacci 1h + flip la TP</b> · {row['sym']} {arrow}"
        warn = f"⚠️ {DCA1HF_LABEL} — pe hârtie, fără sugestie de risc."
    elif playbook == "DCA1HT":
        head = f"📋 <b>DCA trailing (DCA1HT) EXPLORATORIU — scară Fibonacci 1h + trailing</b> · {row['sym']} {arrow}"
        warn = f"⚠️ {DCA1HT_LABEL} — pe hârtie, fără sugestie de risc."
    elif playbook == "DCA1HM":
        head = f"📋 <b>DCA lună (DCA1HM) EXPLORATORIU — scară Fibonacci 1h + filtru lună</b> · {row['sym']} {arrow}"
        warn = f"⚠️ {DCA1HM_LABEL} — pe hârtie, fără sugestie de risc."
    elif playbook == "DW3":
        head = f"📋 <b>DCA ponderi mari (DW3) EXPLORATORIU — scară Fibonacci 1h, ponderi 1/2/5</b> · {row['sym']} {arrow}"
        warn = f"⚠️ {DW3_LABEL} — pe hârtie, fără sugestie de risc."
    elif playbook == "DCA1HX":
        head = f"📋 <b>DCA 38 monede (DCA1HX) EXPLORATORIU — scară Fibonacci 1h (univers extins)</b> · {row['sym']} {arrow}"
        warn = ("⚠️ Regulă câștigătoare pe cele 12 monede de bază, NETESTATĂ pe acest univers — "
                "pe hârtie (sizing 0), fără sugestie de risc.")
    else:
        head = f"📋 <b>DCA bază (DCA1H) EXPLORATORIU — scară Fibonacci 1h</b> · {row['sym']} {arrow}"
        warn = "⚠️ Câștigător în backtest (+0,120R), NEconfirmat forward — pe hârtie (sizing 0), fără sugestie de risc."
    lines = [
        head,
        warn,
    ]
    desc = lane_names.lane_description(playbook)
    if desc:
        lines.append(lane_names.lane_desc_line(playbook))
    lines += [
        "MSS 1h confirmat — scara e armată, intrările se umplu la întoarcerea prețului:",
    ]
    for n, (px, w) in enumerate(ladder):
        lines.append(f"• {names[n]}: <b>{fmt_price(px)}</b>")
    if playbook == "DCA1HT":
        tp_txt = (f"TP: <b>{fmt_price(row['tp1'])}</b> (extremul piciorului 4h; jumătate iese aici, "
                  f"restul trailing 1×ATR)")
    elif playbook == "DCA1HF":
        tp_txt = (f"TP: <b>{fmt_price(row['tp1'])}</b> (extremul piciorului 4h; aici se închide "
                  f"tot și se deschide flip invers, aceeași mărime)")
    else:
        tp_txt = f"TP: <b>{fmt_price(row['tp1'])}</b> (extremul piciorului 4h)"
    lines += [
        f"SL: <b>{fmt_price(row['invalidare'])}</b> (dincolo de originea piciorului) · {tp_txt}",
        _dca_stats_line(posterior, status, playbook),
        "Dacă tranzacționezi discreționar, verifică graficul — dovada forward e cea de mai sus.",
    ]
    return "\n".join(lines)


def build_dca_fill_message(row, fill, fills_so_far, posterior, status, playbook="DCA1H"):
    """Alertă DCA la umplerea unui nivel al scării."""
    from fmt import fmt_price

    arrow = "🟢 LONG" if row["dir"] == 1 else "🔴 SHORT"
    _ts, px, _kind, w, lvl = fill
    units = sum(x[3] for x in fills_so_far)
    avg = sum(x[3] * x[1] for x in fills_so_far) / units
    return "\n".join(x for x in [
        f"📋 <b>{lane_names.lane_display_name(playbook)} EXPLORATORIU — umplere E{lvl + 1}</b> · {row['sym']} {arrow}",
        lane_names.lane_desc_line(playbook),
        f"E{lvl + 1} umplut la <b>{fmt_price(px)}</b> ({w}u) · total {units}u · preț mediu <b>{fmt_price(avg)}</b>",
        f"SL: <b>{fmt_price(row['invalidare'])}</b> · TP: <b>{fmt_price(row['tp1'])}</b>",
        _dca_stats_line(posterior, status, playbook),
    ] if x)


def build_dca_exit_message(row, posterior, status, playbook="DCA1H"):
    """Alertă DCA la ieșire: rezultat pe hârtie + statistica actualizată."""
    from fmt import fmt_price

    arrow = "🟢 LONG" if row["dir"] == 1 else "🔴 SHORT"
    r = row.get("rMultiple") or 0.0
    icon = "✅" if r > 0 else "❌"
    ctx = row.get("context") or {}
    fills = ctx.get("fills") or []
    units = sum(x[3] for x in fills)
    total = sum(int(w) for _px, w in (ctx.get("ladder") or [])) or 6
    lines = [
        f"📋 <b>{lane_names.lane_display_name(playbook)} EXPLORATORIU — ieșire</b> · {row['sym']} {arrow} {icon}",
        lane_names.lane_desc_line(playbook),
        f"Rezultat pe hârtie: <b>{r:+.3f}R</b> · motiv: {row.get('exitReason')} · {units}u umplute din {total}u",
        f"Preț mediu {fmt_price(row.get('entryExec') or row['entryRef'])} → ieșire {fmt_price(row.get('exitPx'))}",
    ]
    flip = ctx.get("flip")
    if flip:
        farrow = "🟢 LONG" if flip.get("dir") == 1 else "🔴 SHORT"
        lines.append(
            f"🔄 Flip {farrow} {flip.get('qty')}u: intrare {fmt_price(flip.get('entry_px'))} → "
            f"ieșire {fmt_price(flip.get('exit_px'))} · contribuție flip "
            f"<b>{(flip.get('flip_r') or 0.0):+.3f}R</b> (unitatea setup-ului original)")
    lines.append(_dca_stats_line(posterior, status, playbook))
    return "\n".join(x for x in lines if x)


def build_dca1hf_flip_message(row, flip, posterior, status):
    """Alertă distinctă la deschiderea flip-ului DCA1HF (ținta atinsă)."""
    from fmt import fmt_price

    farrow = "🟢 LONG" if flip.get("dir") == 1 else "🔴 SHORT"
    return "\n".join([
        f"🔄 <b>DCA1HF EXPLORATORIU — flip deschis</b> · {row['sym']} {farrow}",
        f"Ținta atinsă: originalul închis integral la <b>{fmt_price(flip.get('entry_px'))}</b>; "
        f"flip invers {flip.get('qty')}u deschis la același preț",
        f"Stop flip: <b>{fmt_price(flip.get('stop_px'))}</b> (dincolo de extrem +0,1×ATR) · "
        f"țintă flip: <b>{fmt_price(flip.get('target_px'))}</b> (originea piciorului)",
        f"⚠️ {DCA1HF_LABEL} — pe hârtie, fără sugestie de risc.",
        _dca_stats_line(posterior, status, "DCA1HF"),
    ])


def _dca1hf_send_flip_alert(state, row, flip, posterior, status, bars=None, prefix="dca1hf"):
    """Alerta de deschidere a flip-ului, o singură dată per rând."""
    if not flip or not _dca1hf_alerts_enabled():
        return False
    if not (row.get("gates") or {}).get("allowed"):
        return False
    alerted = state.setdefault(f"{prefix}_alerted", {})
    key = f"{row['id']}:flip"
    if key in alerted:
        return False
    if _dca_send_with_chart(row, build_dca1hf_flip_message(row, flip, posterior, status),
                            "fill", bars):
        alerted[key] = flip.get("entry_ts")
        return True
    return False


def build_dca_status_message(status, posterior, playbook="DCA1H"):
    if status == "pause":
        head = f"⏸️ <b>{lane_names.lane_display_name(playbook)} — PAUZĂ</b>: dovada forward e slabă"
    else:
        head = f"🎓 <b>{lane_names.lane_display_name(playbook)} — CANDIDAT la promovare</b>: dovada forward e tare"
    return "\n".join(x for x in [
        head,
        lane_names.lane_desc_line(playbook),
        _dca_stats_line(posterior, status, playbook),
        "Sizing rămâne 0 — promovarea la bani reali cere decizia lui Mihai.",
    ] if x)


def _dca_send_with_chart(row, text, kind, bars=None, fills=None):
    """Trimite alerta DCA cu grafic PNG; fără PNG pleacă doar text. True doar la livrare confirmată."""
    if _dca_lane_charts_enabled(row.get("playbook") or "DCA1H"):
        if bars is None:
            try:
                bars, _src = data2.get_bars(row["sym"], "1h", 400)
            except Exception as e:
                log.warning(f"{row['sym']}: bare 1h pentru grafic DCA indisponibile ({e})")
                bars = None
        if bars:
            import chart as chart_mod
            png = chart_mod.render_dca_chart(bars, row, kind, fills=fills)
            if png:
                return scanner.send_telegram_photo(png, text)
    return scanner.send_telegram(text)


def _dca_send_armed_alert(state, row, posterior, status, now_ms, bars=None, prefix="dca"):
    """Alerta de armare DCA, o singură dată; amânată în blackout; sărită dacă e veche."""
    playbook = row.get("playbook") or "DCA1H"
    if not _dca_lane_alerts_enabled(playbook) or not (row.get("gates") or {}).get("allowed"):
        return False
    alerted = state.setdefault(f"{prefix}_alerted", {})
    key = f"{row['id']}:armed"
    if key in alerted:
        return False
    if now_ms - int(row["barTs"]) > DCA_ALERT_MAX_AGE_MS:
        alerted[key] = "skipped_stale"
        return False
    reasons = (row.get("context") or {}).get("alert_gates") or []
    if "blackout_stiri" in reasons and risk.news_blackout_active(
            now_ms, state.setdefault("news_cache", {})):
        log.info(f"{row['sym']}: alertă DCA amânată (blackout știri)")
        return False
    if _dca_send_with_chart(row, build_dca_armed_message(row, posterior, status, playbook), "armed", bars):
        alerted[key] = row["barTs"]
        return True
    return False


def _dca_send_fill_alerts(state, row, fills, posterior, status, bars=None, prefix="dca"):
    """Alerte pentru umplerile noi ale unei scări deschise (o singură dată per nivel)."""
    playbook = row.get("playbook") or "DCA1H"
    if not _dca_lane_alerts_enabled(playbook) or not (row.get("gates") or {}).get("allowed"):
        return 0
    alerted = state.setdefault(f"{prefix}_alerted", {})
    n = 0
    for k, fill in enumerate(fills):
        key = f"{row['id']}:fill{fill[4]}"
        if key in alerted:
            continue
        if _dca_send_with_chart(row, build_dca_fill_message(row, fill, fills[:k + 1], posterior, status, playbook),
                                "fill", bars, fills=fills[:k + 1]):
            alerted[key] = fill[0]
            n += 1
    return n


def _dca_send_exit_alerts(state, resolved_rows, posterior, status, playbook="DCA1H", prefix="dca"):
    if not _dca_lane_alerts_enabled(playbook) or not journal2.journal_configured():
        return 0
    alerted = state.setdefault(f"{prefix}_alerted", {})
    n = 0
    for row in resolved_rows or []:
        if row.get("playbook") != playbook or not (row.get("gates") or {}).get("allowed"):
            continue
        if not row.get("filled"):
            continue
        key = f"{row['id']}:exit"
        if key in alerted:
            continue
        fills = (row.get("context") or {}).get("fills") or []
        fills = [(x[0], x[1], x[2], x[3], x[4]) for x in fills]
        if _dca_send_with_chart(row, build_dca_exit_message(row, posterior, status, playbook), "exit", fills=fills):
            alerted[key] = row.get("exitTs")
            n += 1
    return n


def _dca_status_alert(state, posterior, playbook="DCA1H", prefix="dca"):
    """Alertă la tranziția de status DCA (pauză/candidat), o dată per tranziție."""
    if not _dca_lane_alerts_enabled(playbook):
        return
    status = measure.promotion_status(posterior)
    prev = state.get(f"{prefix}_status", {}).get("status")
    if status != prev:
        state.setdefault(f"{prefix}_status", {})["status"] = status
        if status in ("pause", "candidate") and prev is not None:
            scanner.send_telegram(build_dca_status_message(status, posterior, playbook))


def _dcax_graduation_check(state):
    """Absolvire per monedă DCA1HX: n≥30 și P(edge>0)≥0,90 → raport unic.

    Ca la PB6X: absolvirea nu schimbă sizing-ul (rămâne 0); e semnalul că
    moneda merită o decizie de promovare a lui Mihai, cu dovada ei proprie.
    """
    if not _dcax_alerts_enabled() or not journal2.journal_configured():
        return 0
    graduated = state.setdefault("dcax_graduated", {})
    by_sym = {}
    for row in _journal_rows(state):
        if row.get("playbook") != "DCA1HX" or not journal2.is_resolved(row):
            continue
        if row.get("filled") is not True or row.get("rMultiple") is None:
            continue
        by_sym.setdefault(row["sym"], []).append((row["barTs"], float(row["rMultiple"])))
    n = 0
    for sym, trades in by_sym.items():
        if sym in graduated:
            continue
        post = measure.PlaybookPosterior().update(trades)
        if post.n >= 30 and post.p_edge >= 0.90 and post.mean_r > 0:
            msg = "\n".join([
                f"🎓 <b>DCA 38 monede (DCA1HX) — monedă absolventă: {sym}</b>",
                _dca_stats_line(post, "candidate", f"DCA1HX/{sym}"),
                "Dovada forward per monedă e tare. Sizing rămâne 0 — "
                "promovarea monedei cere decizia lui Mihai.",
            ])
            if scanner.send_telegram(msg):
                graduated[sym] = post.n
                n += 1
    return n


def _dca_open_until_ts(rows_sym, bars1h, bars4h):
    """Cel mai târziu `open_until` (ts al barei de ieșire) dintre scările DCA cu umpleri.

    Convenția backtestului: semnal nou suprimat dacă bara lui < bara de
    ieșire a poziției deschise (`i < open_until`); înlocuirea (SUPERSEDED
    la bara noului eveniment) nu suprimă. Scările fără umpleri nu blochează.
    """
    until = None
    for r in rows_sym:
        if not (r.get("gates") or {}).get("allowed"):
            continue
        if journal2.is_resolved(r):
            if r.get("filled"):
                ts = journal2.dca_exit_bar_ts(r)
                if ts is not None:
                    until = ts if until is None else max(until, ts)
            continue
        rep = journal2.dca_replay(r, bars1h, bars4h)
        if rep and rep["fills"]:
            if rep["exit"] is not None:
                ts = rep["exit"]["ts"] if rep["exit"]["reason"] == "INVALID" else rep["exit"]["ts"] - journal2.DCA_H1_MS
                until = ts if until is None else max(until, ts)
            else:
                return float("inf")  # poziție deschisă, fără ieșire încă
    return until


def _scan_dca_lane(state, now_ms, posteriors, playbook, symbols, prefix, weights=None):
    """Scanează barele 1h noi pentru un lane DCA: jurnalizează scările, trimite alerte.

    `weights`: ponderile scării (None = cele ale builderului, 1/2/3); DW3
    trece (1, 2, 5) — armările sunt identice cu DCA1H, diferă doar R-ul.
    """
    post = posteriors.get(playbook) or measure.PlaybookPosterior()
    status = measure.promotion_status(post)
    _dca_status_alert(state, post, playbook=playbook, prefix=prefix)
    seen = state.setdefault(f"{prefix}_seen", {})
    retry = state.setdefault(f"{prefix}_retry", {})
    rows_all = _journal_rows(state)
    n_new = 0
    n_scanned = 0
    for sym in symbols:
        last_seen = seen.get(sym)
        if last_seen is not None and now_ms - retry.get(sym, 0) < DCA_RETRY_MS and retry.get(sym):
            continue
        try:
            bars1h, src = data2.get_bars(sym, "1h", 1000)
            bars4h, _src4 = data2.get_bars(sym, "4h", 400)
        except Exception as e:
            log.warning(f"{sym}: bare DCA indisponibile ({e})")
            retry[sym] = now_ms
            continue
        if not bars1h or not bars4h:
            retry[sym] = now_ms
            continue
        last_ts = bars1h[-1]["t"]
        if last_seen is None:
            seen[sym] = last_ts  # era începe la deploy: fără backfill
            continue
        if last_ts <= last_seen:
            retry[sym] = now_ms
            continue
        retry.pop(sym, None)
        rows_sym = [r for r in rows_all if r.get("playbook") == playbook and r.get("sym") == sym]
        # alerte de umplere pentru scările deschise (replay pe barele curente)
        for r in rows_sym:
            if journal2.is_resolved(r) or not (r.get("gates") or {}).get("allowed"):
                continue
            rep = journal2.dca_replay(r, bars1h, bars4h)
            if rep and rep["fills"]:
                _dca_send_fill_alerts(state, r, rep["fills"], post, status, bars=bars1h, prefix=prefix)
                if playbook == "DCA1HF" and rep.get("flip"):
                    _dca1hf_send_flip_alert(state, r, rep["flip"], post, status,
                                            bars=bars1h, prefix=prefix)
        events = playbooks.dca_events(bars1h, bars4h)
        idx_by_ts = {b["t"]: i for i, b in enumerate(bars1h)}
        new_idxs = [i for i, b in enumerate(bars1h) if b["t"] > last_seen][-DCA_CATCHUP_MAX:]
        if new_idxs:
            n_scanned += 1
        for i in new_idxs:
            ev = next((e for e in events if e["i"] == i and e.get("ladder") and not e.get("fails")), None)
            if ev is None:
                continue
            sig = playbooks.dca_signal_from_event(sym, ev, playbook=playbook, weights=weights)
            if sig is None:
                continue
            suppress = list(sig["context"]["suppress"])
            if playbook == "DCA1HM" and not playbooks.dca1hm_moon_ok(sig["dir"], sig["bar_ts"]):
                # Filtru calendar V2: în afara ferestrei lunii setup-ul se
                # jurnalizează SUPPRESSED (transparență), fără alertă/posterior.
                suppress.append("moon_window")
            until = _dca_open_until_ts(rows_sym, bars1h, bars4h)
            if until is not None and sig["bar_ts"] < until:
                suppress.append("position_open")
            reg = regime.classify_regime(bars4h)
            sig["context"].update({"regime": reg["regime"], "adx": reg["adx"],
                                   "vol_pctile": reg["vol_pctile"], "src": src})
            alert_gates = _pb6_alert_gates(sig, now_ms, state.setdefault("news_cache", {}), [])
            row = journal2.make_dca_row(sig, suppress, alert_gates, bars1h[i]["c"])
            if journal2.push_rows([row], state):
                rows_sym.append(row)
                rows_all.append(row)
                n_new += 1
                log.info(f"{sym}: {playbook} {'suprimat ' + ','.join(suppress) if suppress else 'scară armată'} "
                         f"la {sig['bar_ts']} (dir={sig['dir']})")
                if not suppress:
                    _dca_send_armed_alert(state, row, post, status, now_ms, bars=bars1h, prefix=prefix)
        seen[sym] = last_ts
    if n_scanned:
        # urmă explicită a scanării orare (observabilitate: execuția DCA se
        # vede în log la fiecare închidere 1h, nu doar când există semnal)
        log.info(f"{playbook} scan orar: {n_scanned} monede cu bară nouă, "
                 f"{n_new} scări jurnalizate")
    if playbook == "DCA1HX":
        _dcax_graduation_check(state)
    return n_new


def _scan_dca(state, now_ms, posteriors):
    return _scan_dca_lane(state, now_ms, posteriors, "DCA1H", _dca_symbols(), "dca")


def _scan_dcax(state, now_ms, posteriors):
    return _scan_dca_lane(state, now_ms, posteriors, "DCA1HX", _dcax_symbols(), "dcax")


def _scan_dw3(state, now_ms, posteriors):
    return _scan_dca_lane(state, now_ms, posteriors, "DW3", _dw3_symbols(), "dw3",
                          weights=playbooks.DW3_WEIGHTS)


def _scan_dca1ht(state, now_ms, posteriors):
    return _scan_dca_lane(state, now_ms, posteriors, "DCA1HT", _dca1ht_symbols(), "dca1ht")


def _scan_dca1hf(state, now_ms, posteriors):
    return _scan_dca_lane(state, now_ms, posteriors, "DCA1HF", _dca1hf_symbols(), "dca1hf")


def _scan_dca1hm(state, now_ms, posteriors):
    return _scan_dca_lane(state, now_ms, posteriors, "DCA1HM", _dca1hm_symbols(), "dca1hm")


def loop_iteration(state, now_ms, windows_mode="utc"):
    """O iterație de buclă: context 4h → rezolvare → scanare PB1 → salvare stare."""
    _prune(state, now_ms)
    _context_snapshot(state, _symbols(), now_ms)
    posteriors = _resolve_cycle(state)
    n_new = _scan_pb1(state, now_ms, posteriors, windows_mode) if _pb1_enabled() else 0
    if _pb6_enabled():
        n_new += _scan_pb6(state, now_ms, posteriors)
    if _pb6x_enabled():
        n_new += _scan_pb6x(state, now_ms, posteriors)
    if _dca_enabled():
        n_new += _scan_dca(state, now_ms, posteriors)
    if _dcax_enabled():
        n_new += _scan_dcax(state, now_ms, posteriors)
    if _dw3_enabled():
        n_new += _scan_dw3(state, now_ms, posteriors)
    if _dca1ht_enabled():
        n_new += _scan_dca1ht(state, now_ms, posteriors)
    if _dca1hm_enabled():
        n_new += _scan_dca1hm(state, now_ms, posteriors)
    if _dca1hf_enabled():
        n_new += _scan_dca1hf(state, now_ms, posteriors)
    # Golire coadă chiar și fără semnale noi (livrări rămase din iterații trecute).
    if state.get("pending_rows"):
        journal2.push_rows([], state)
    journal2.save_state(_state_path(), state)
    return n_new


def run_loop(now_fn=None, sleep_fn=None, max_iters=None):
    """Bucla de producție: iterații la V2_LOOP_INTERVAL_SEC, oprire curată.

    Oprire: V2_MAX_RUNTIME_SEC (implicit 20700 = 5h45, ca jobul v1) sau
    V2_LOOP_MAX_ITERS (pentru rulări scurte de test). now_fn/sleep_fn sunt
    injectabile pentru teste cu ceas fals.
    """
    now_fn = now_fn or (lambda: int(time.time() * 1000))
    sleep_fn = sleep_fn or time.sleep
    interval = _env_int("V2_LOOP_INTERVAL_SEC", 60)
    max_runtime = _env_int("V2_MAX_RUNTIME_SEC", 20700)
    if max_iters is None:
        max_iters = _env_int("V2_LOOP_MAX_ITERS", 0)
    windows_mode = os.environ.get("V2_WINDOWS", "utc")
    state = journal2.load_state(_state_path())
    log.info(f"v2_scan buclă: PB1={_pb1_symbols() if _pb1_enabled() else 'oprit'} DCA1H={len(_dca_symbols()) if _dca_enabled() else 'oprit'} DCA1HX={len(_dcax_symbols()) if _dcax_enabled() else 'oprit'} DW3={len(_dw3_symbols()) if _dw3_enabled() else 'oprit'} DCA1HT={len(_dca1ht_symbols()) if _dca1ht_enabled() else 'oprit'} DCA1HM={len(_dca1hm_symbols()) if _dca1hm_enabled() else 'oprit'} DCA1HF={len(_dca1hf_symbols()) if _dca1hf_enabled() else 'oprit'} PB6={_pb6_symbols() if _pb6_enabled() else 'oprit'} "
             f"PB6X={len(_pb6x_symbols()) if _pb6x_enabled() else 'oprit'} context={_symbols()} "
             f"interval={interval}s ferestre={windows_mode} "
             f"jurnal={'cloud' if journal2.journal_configured() else 'uscat (local)'} "
             f"alerte={'pornite' if _alerts_enabled() else 'oprite'}")
    started_ms = now_fn()
    iters = 0
    while True:
        iter_start = now_fn()
        try:
            loop_iteration(state, iter_start, windows_mode)
        except Exception as e:
            log.error(f"Iterație v2 eșuată ({e}) — continui la următoarea")
        iters += 1
        if max_iters and iters >= max_iters:
            log.info(f"V2_LOOP_MAX_ITERS atins ({max_iters}) — ies curat.")
            return 0
        elapsed = (now_fn() - started_ms) / 1000
        if max_runtime and elapsed + interval > max_runtime:
            log.info(f"Am atins V2_MAX_RUNTIME_SEC ({max_runtime}s) — ies curat.")
            return 0
        spent = (now_fn() - iter_start) / 1000
        sleep_fn(max(1.0, interval - spent))


def main():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if os.environ.get("V2_TEST_PING", "").lower() in ("1", "true"):
        ok = scanner.send_telegram(
            "✅ <b>Test v2-scan</b>\nBucla v2 (PB1 + jurnal v2) e conectată pe GitHub Actions.")
        log.info(f"Mesaj de test v2 trimis: {ok}")
        return 0
    if os.environ.get("RUN_ONCE", "") == "1":
        return dry_pass()
    return run_loop()


if __name__ == "__main__":
    sys.exit(main())
