"""Verificări obligatorii ÎNAINTE de etapa MDE a lotului 7 (brief lot 7, „Plan de execuție” pasul 2).

  python3 -m backtests.search.lot7_checks [--end-ms 1797206400000] [--out docs/search/lot7-checks.json]

(a) Regresie: cu poarta dezactivată, builder-ul lotului 7 (`mss_retrace_cf`) reproduce jurnalul DCA-1H al lotului 6 pe
    blocul de antrenare (fereastra lotului 6): aceleași rânduri de jurnal, aceleași trade-uri, același n_train și
    n_signals ca în `SEARCH-mde.json` (lot6, DCA-1H). σ se raportează, dar NU e criteriu (decizia Muse/Mihai,
    16 dec 2026): API-ul de funding MEXC păstrează doar ultimele ~1.620 de settle-uri, deci mediana funding-ului
    estimat (antrenarea e integral înainte de istoricul real) se mișcă de la o descărcare la alta. Se raportează și n/σ de antrenare pentru CF1–CF3 (DOAR
    cantitățile etapei MDE, nicio cifră de performanță) — verificare încrucișată cu preview-ul din brief.
(b) Paritate: starea PB6 a builder-ului (poziții + evenimente `ema_ok`) vs logica LIVE (`v2_scan.pb6_replay` =
    playbooks.pb6_donchian + journal2.pb6_position_open + journal2.resolve_pb6_row) pe ultimele 30 de zile, pe același
    set de bare 4h; comparate la fiecare close 1h T, pentru ambele direcții și cele trei porți.
(c) Trunchiere pe date reale: starea PB6 calculată pe seria 4h tăiată = starea pe seria completă la orice T <= tăiere,
    cu o singură excepție documentată (decizia Muse/Mihai, 16 dec 2026: regula PB6 rămâne neschimbată): dacă ultima bară
    4h a seriei tăiate are un semnal PB6 fără bară de intrare (`no_entry_bar`), poziția lui se decide cu porțile
    înghețate PB6 (cost / stop minim) pe open-ul barei următoare = prețul la T; seria tăiată nu are acel open, deci
    pentru T >= close-ul ultimei bare comparația CF1 se raportează separat (excepție), nu ca eșec. Orice altă
    diferență = eșec.

Fără credențiale; rețea doar pentru date (mirror Binance spot + funding MEXC), din cache dacă există.
Nicio cifră OOS și nicio medie de performanță nu se calculează aici.
"""

import argparse
import bisect
import json
import os
import sys

import journal2  # noqa: F401 — ordinea importurilor (journal2 înaintea backtests.search) evită ciclul
from backtests.pb2 import stats

from . import data, hypotheses as H, run, signals

LOT6_END_MS = 1797206400000
PARITY_DAYS = 30
REPLAY_DAYS = 120          # replay-ul live pornește mai devreme, ca starea de poziție să conveargă
PARITY_BARS = 1400         # același set de bare 4h pentru ambele părți (ca la PB6-live: „set identic de bare”)
GATES = (("CF1", "pb6_position", None), ("CF2", "pb6_event", 24), ("CF3", "pb6_event", 168))


def no_gate(h):
    p = dict(h["params"])
    p.pop("cf_gate", None)
    p.pop("cf_window_h", None)
    return dict(h, params=p)


def _strip(rows):
    return [{k: v for k, v in r.items() if k != "hyp"} for r in rows]


def check_regression(ds, fund, end_ms):
    """(a) poarta dezactivată = DCA-1H lotul 6 pe blocul de antrenare."""
    ref = H.BY_ID_LOT6["DCA-1H"]
    st, b = run.hyp_window(ref, end_ms)
    bars = {s: data.to_bars(d["rows"]) for s, d in ds["1h"].items()}
    ctx = {s: data.to_bars(d["rows"]) for s, d in ds["4h"].items()}
    lg_ref, tr_ref = run.run_hyp(ref, bars, fund, st, end_ms, cut_ms=b[1], ctx_by_sym=ctx)
    out = {"window": {"start_ms": st, "end_ms": end_ms, "bounds": b}}
    m6 = run.read_json(os.path.join(run.DOCS, "SEARCH-mde.json"))["lot6"]["hypotheses"]["DCA-1H"]
    m_ref = run.mde_entry(ref, lg_ref, tr_ref, b, st)
    out["dca1h_lot6_recomputed"] = {k: m_ref[k] for k in ("n_train", "n_signals_train", "sd", "n_req")}
    out["dca1h_lot6_committed"] = {k: m6[k] for k in ("n_train", "n_signals_train", "sd", "n_req")}
    out["dca1h_matches_committed"] = out["dca1h_lot6_recomputed"] == out["dca1h_lot6_committed"]
    per = {}
    for hid, _, _ in GATES:
        h = no_gate(H.BY_ID_LOT7[hid])
        lg, tr = run.run_hyp(h, bars, fund, st, end_ms, cut_ms=b[1], ctx_by_sym=ctx)
        m = run.mde_entry(h, lg, tr, b, st)
        per[hid] = {"log_identical": _strip(lg) == _strip(lg_ref), "trades_identical": tr == tr_ref,
                    "n_train": m["n_train"], "n_signals_train": m["n_signals_train"], "sd": m["sd"]}
    out["gate_disabled"] = per
    rec, com = out["dca1h_lot6_recomputed"], out["dca1h_lot6_committed"]
    out["sd_note"] = (f"σ recalculat {rec['sd']:.7f} vs comis {com['sd']:.7f} (Δ={rec['sd'] - com['sd']:+.2e}): funding MEXC "
                      "rolling (~1.620 settle-uri), mediana estimării s-a mișcat; trade-urile și jurnalul sunt identice. "
                      "Acceptat cu notă (nu e criteriu).")
    out["pass"] = (rec["n_train"] == com["n_train"] and rec["n_signals_train"] == com["n_signals_train"] and all(
        v["log_identical"] and v["trades_identical"] and v["n_train"] == m6["n_train"]
        and v["n_signals_train"] == m6["n_signals_train"] and v["sd"] == rec["sd"] for v in per.values()))
    # cantitățile etapei MDE pentru CF1–CF3 (n, σ, proiecție) — fără nicio medie de performanță
    pre = {}
    for h in H.HYPOTHESES_LOT7:
        lg, tr = run.run_hyp(h, bars, fund, st, end_ms, cut_ms=b[1], ctx_by_sym=ctx)
        m = run.mde_entry(h, lg, tr, b, st)
        pre[h["id"]] = {k: m[k] for k in ("n_train", "sd", "sd_source", "n_needed_for_verdict", "projected_oos_n",
                                          "projection_ratio", "consume_oos", "n_signals_train")}
        pre[h["id"]]["confluence_gate_train"] = m["suppressed_train"].get("confluence_gate", 0)
    out["lot6_window_mde_quantities"] = pre
    return out


def _trim(state, lo, hi):
    """Doar elementele care pot decide poarta pentru T în [lo, hi] (accelerare; nu schimbă rezultatul)."""
    return {"positions": [p for p in state["positions"] if p[2] > lo and p[1] <= hi],
            "events": [e for e in state["events"] if lo - 8 * stats.DAY_MS < e[1] <= hi]}


def _live_state(rows, end_ms):
    """Starea PB6 din rândurile jurnalului LIVE: poziții (dir, entry_ts, exit_ts) și evenimente ema_ok (dir, close_ts)."""
    step = signals.HOUR_MS * 4
    pos, ev = [], []
    for r in rows:
        if (r.get("context") or {}).get("ema_ok"):
            ev.append((r["dir"], r["barTs"] + step))
        if not (r.get("gates") or {}).get("allowed"):
            continue
        ex = r.get("exitTs")
        if ex is None or r.get("exitReason") in (None, "SUPPRESSED"):
            ex = signals.INF_MS
        pos.append((r["dir"], r["barTs"] + step, ex))
    return {"positions": pos, "events": ev}


def check_live_parity(ds, end_ms):
    """(b) starea builder-ului vs logica live pe ultimele 30 de zile (același set de bare 4h)."""
    import v2_scan
    t_lo = end_ms - PARITY_DAYS * stats.DAY_MS
    out, total_mis, total_cmp = {}, 0, 0
    tot_ev_b = tot_ev_l = tot_pos_b = tot_pos_l = 0
    for sym, d in ds["4h"].items():
        bars = data.to_bars(d["rows"])[-PARITY_BARS:]
        st = signals.pb6_state(bars)
        rows = v2_scan.pb6_replay(sym, bars, end_ms - REPLAY_DAYS * stats.DAY_MS)
        lv = _live_state(rows, end_ms)
        ev_b = sorted(e for e in st["events"] if e[1] > t_lo)
        ev_l = sorted(e for e in lv["events"] if e[1] > t_lo)
        pos_b = sorted(p for p in st["positions"] if p[2] > t_lo and p[1] <= end_ms)
        pos_l = sorted(p for p in lv["positions"] if p[2] > t_lo and p[1] <= end_ms)
        mis = 0
        n_cmp = 0
        T = (t_lo // signals.HOUR_MS + 1) * signals.HOUR_MS
        st, lv = _trim(st, T, end_ms), _trim(lv, T, end_ms)
        while T <= end_ms:
            for dd in (1, -1):
                for _, gate, wh in GATES:
                    a = signals.pb6_gate_ok(st, gate, dd, T, (wh or 0) * signals.HOUR_MS)
                    b = signals.pb6_gate_ok(lv, gate, dd, T, (wh or 0) * signals.HOUR_MS)
                    n_cmp += 1
                    mis += a != b
            T += signals.HOUR_MS
        out[sym] = {"events_builder": len(ev_b), "events_live": len(ev_l), "events_identical": ev_b == ev_l,
                    "positions_builder": len(pos_b), "positions_live": len(pos_l), "positions_identical": pos_b == pos_l,
                    "state_comparisons": n_cmp, "state_mismatches": mis}
        total_mis += mis
        total_cmp += n_cmp
        tot_ev_b += len(ev_b)
        tot_ev_l += len(ev_l)
        tot_pos_b += len(pos_b)
        tot_pos_l += len(pos_l)
    return {"days": PARITY_DAYS, "bars_per_symbol": PARITY_BARS, "replay_days": REPLAY_DAYS,
            "events_ema_ok": f"{tot_ev_b} = {tot_ev_l}" if tot_ev_b == tot_ev_l else f"{tot_ev_b} != {tot_ev_l}",
            "positions": f"{tot_pos_b} = {tot_pos_l}" if tot_pos_b == tot_pos_l else f"{tot_pos_b} != {tot_pos_l}",
            "state_comparisons": total_cmp, "state_mismatches": total_mis,
            "pass": total_mis == 0 and all(v["events_identical"] and v["positions_identical"] for v in out.values()),
            "per_symbol": out}


def check_truncation(ds, end_ms, span_days=60):
    """(c) starea PB6 pe seria 4h tăiată = starea pe seria completă, la fiecare close 1h T <= tăiere (ultimele 60 zile)."""
    ref = H.BY_ID_LOT6["DCA-1H"]
    _, b = run.hyp_window(ref, end_ms)
    cuts = list(b[1:-1]) + [end_ms - 7 * stats.DAY_MS]
    from backtests.pb6 import sim as pb6sim
    mis = n_cmp = exc_cmp = exc_mis = 0
    exceptions = []
    for sym, d in ds["4h"].items():
        full = data.to_bars(d["rows"])
        s_full = signals.pb6_state(full)
        for cut in cuts:
            cb = [x for x in full if x["t"] + 4 * signals.HOUR_MS <= cut]
            last_close = cb[-1]["t"] + 4 * signals.HOUR_MS
            lg, _ = pb6sim.process(sym, cb, [], signals._pb6_main(), 0, None)
            pending = any(r["t"] == cb[-1]["t"] and "no_entry_bar" in r["reasons"] for r in lg)
            lo = (cut - span_days * stats.DAY_MS) // signals.HOUR_MS * signals.HOUR_MS
            s_cut = _trim(signals.pb6_state(cb), lo, cut)
            s_ful = _trim(s_full, lo, cut)
            T = lo
            while T <= cut:
                for dd in (1, -1):
                    for _, gate, wh in GATES:
                        diff = (signals.pb6_gate_ok(s_ful, gate, dd, T, (wh or 0) * signals.HOUR_MS)
                                != signals.pb6_gate_ok(s_cut, gate, dd, T, (wh or 0) * signals.HOUR_MS))
                        if pending and gate == "pb6_position" and T >= last_close:
                            exc_cmp += 1
                            exc_mis += diff
                            if diff:
                                exceptions.append([sym, cut, T, dd])
                        else:
                            n_cmp += 1
                            mis += diff
                T += signals.HOUR_MS
    return {"cuts_ms": cuts, "span_days": span_days, "comparisons": n_cmp, "mismatches": mis,
            "documented_exception": {"rule": "CF1, T >= close-ul ultimei bare 4h tăiate, care are semnal PB6 no_entry_bar",
                                     "comparisons": exc_cmp, "mismatches": exc_mis, "cases": exceptions},
            "pass": mis == 0}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--end-ms", type=int, default=LOT6_END_MS)
    ap.add_argument("--cache", default=run.CACHE)
    ap.add_argument("--out", default=os.path.join(run.DOCS, "lot7-checks.json"))
    a = ap.parse_args(argv)
    ds = {tf: data.load_tf(tf, a.end_ms, a.cache) for tf in ("1h", "4h")}
    fund = data.load_funding(a.end_ms, a.cache)
    fp_ok = {tf: json.loads(json.dumps(data.fingerprint(ds[tf]))) ==
             run.read_json(os.path.join(run.DOCS, "SEARCH-mde.json"))["lot6"]["fingerprint"][tf] for tf in ds}
    print(f"Amprente date = lotul 6: {fp_ok}", flush=True)
    res = {"end_ms": a.end_ms, "data_fingerprint_equals_lot6": fp_ok}
    print("(a) regresie poarta dezactivată vs DCA-1H lotul 6...", flush=True)
    res["a_regression"] = check_regression(ds, fund, a.end_ms)
    print(json.dumps({k: v for k, v in res["a_regression"].items() if k != "window"}, indent=1), flush=True)
    print("(b) paritate stare PB6 vs logica live (30 zile)...", flush=True)
    res["b_live_parity"] = check_live_parity(ds, a.end_ms)
    print(json.dumps({k: v for k, v in res["b_live_parity"].items() if k != "per_symbol"}, indent=1), flush=True)
    print("(c) trunchiere stare PB6 pe date reale...", flush=True)
    res["c_truncation"] = check_truncation(ds, a.end_ms)
    print(json.dumps(res["c_truncation"], indent=1), flush=True)
    res["pass"] = all(fp_ok.values()) and all(res[k]["pass"] for k in ("a_regression", "b_live_parity", "c_truncation"))
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    print(f"TOATE VERIFICĂRILE: {'TRECUTE' if res['pass'] else 'EȘUATE'} → {a.out}")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
