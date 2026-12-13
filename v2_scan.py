"""Entrypoint v2: trecere uscată (RUN_ONCE=1) + buclă de producție PB1.

Două moduri:
- RUN_ONCE=1: o singură trecere uscată de verificare (ca în fundația v2):
  lanțul complet pe date reale, rândurile de jurnal logate ca JSON, nimic
  trimis, nimic persistat în cloud.
- Buclă (implicit): sistemul live v2. La fiecare 60s, în ferestrele de
  sesiune, PB1 (SFP validat, parametri înghețați) e scanat pe simbolurile
  validate; fiecare semnal se jurnalizează orb în jurnalul cloud (inclusiv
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

Notă de coexistență: v1 (scanner.py) alertează SFP separat. Cât timp
posteriorul PB1 nu are evidență forward, sizing-ul v2 e 0 și v2 nu
alertează deloc — deci alertele duble v1+v2 nu pot apărea în faza de
acumulare a evidenței. Când sizing-ul devine > 0, Mihai decide retragerea
alertelor SFP v1 (V2_ALERTS=0 oprește alertele v2 oricând, jurnalul merge).
"""

import json
import logging
import os
import sys
import time

import data2
import features
import journal2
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


def _pb1_symbols():
    raw = os.environ.get("V2_PB1_SYMBOLS", DEFAULT_PB1_SYMBOLS)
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
    return 0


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
    return journal2.posteriors_from_rows(_journal_rows(state))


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


def loop_iteration(state, now_ms, windows_mode="utc"):
    """O iterație de buclă: context 4h → rezolvare → scanare PB1 → salvare stare."""
    _prune(state, now_ms)
    _context_snapshot(state, _symbols(), now_ms)
    posteriors = _resolve_cycle(state)
    n_new = _scan_pb1(state, now_ms, posteriors, windows_mode)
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
    log.info(f"v2_scan buclă: PB1={_pb1_symbols()} context={_symbols()} "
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
