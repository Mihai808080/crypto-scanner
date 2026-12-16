"""Entrypoint SEARCH lot 1: registru → date → etapa `mde` → etapa `oos` → raport.

  python3 -m backtests.search.run --stage registry   # scrie docs/search/registry.json + registry.md (fără date)
  python3 -m backtests.search.run --stage fetch      # doar descarcă datele în cache (fără simulare, fără cifre)
  python3 -m backtests.search.run --stage mde        # descarcă date; simulează DOAR blocul de antrenare (serie tăiată
                                                     # la granița antrenare/OOS); scrie docs/search/SEARCH-mde.json
  python3 -m backtests.search.run --stage oos        # refuză fără registru + MDE; verifică sha256 registru, amprentele
                                                     # datelor și reproducerea n de antrenare; OOS doar pentru ipotezele
                                                     # care trec regula de consum; raport + jurnale de semnale
  python3 -m backtests.search.run --synthetic        # rulare uscată fără rețea/credențiale (rezultate NU sunt piață)

Regula de consum a OOS (scrisă în registru înainte de rezultate): o ipoteză consumă OOS doar dacă proiecția de trade-uri
OOS >= 0,8 × n necesar (max(100, n pentru +0,15R)); altfel e SUB-POWERED ANTICIPAT și nicio cifră OOS nu se calculează
pentru ea (mecanic: se simulează doar seria tăiată la granița antrenare/OOS).
"""

import argparse
import csv
import gzip
import hashlib
import json
import os
import sys
import time

import journal2  # noqa: F401 — întâi journal2: rupe ciclul journal2 → search.engine → pb3.sim → journal2
from backtests.pb2 import stats

from . import data, engine, hypotheses as H, report

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "docs", "search")
CACHE = os.path.join(ROOT, "backtests", "search", ".cache")
CONSUME_RATIO = 0.8
STRUCTURAL_COST_R = 0.35


def iso(ms):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(ms / 1000))


def default_end_ms():
    return int(time.time() * 1000) // H.DAY_MS * H.DAY_MS


# ----------------------------------------------------------------------------------------------- registru

def build_registry():
    hyps = []
    for h in H.HYPOTHESES:
        atrp = H.ATR_PCT_PRIOR[h["tf"]]
        sl = h["stop_mult"] * atrp
        hyps.append(dict(h, prior_atr_pct=atrp, prior_sl_pct=sl,
                         prior_cost_r_true=engine.true_cost_r(h["cost_model"], sl),
                         prior_structural=engine.true_cost_r(h["cost_model"], sl) > STRUCTURAL_COST_R,
                         label=("MAKER (se judecă separat)" if h["cost_model"] == "maker" else "taker")))
    return {
        "program": "SEARCH", "lot": 1, "counter_start": H.COUNTER_START, "n_lot": H.N_LOT, "counter_end": H.COUNTER_END,
        "symbols": H.SYMBOLS, "datasets": H.DATASETS,
        "costs": {"fee_taker": engine.FEE, "slip_per_market_leg": engine.SLIP, "fee_maker": engine.MAKER_FEE,
                  "fee_maker_note": "presupunere declarată, neverificată pe contul real (MEXC futures standard 0,02% maker)",
                  "cost_gate_r": engine.COST_GATE_R, "min_stop_pct": engine.MIN_STOP_PCT,
                  "structural_cost_r": STRUCTURAL_COST_R, "funding": "taxat pe deținere: real MEXC unde există, estimare marcată altfel"},
        "decision_rules": {
            "consume_oos_if": f"proiecție OOS >= {CONSUME_RATIO} × n necesar, n necesar = max(100, ((z.975+z.80)·σ/0,15)²), σ din blocul de antrenare "
                              "(fallback 1,2R la <30 trade-uri); altfel SUB-POWERED ANTICIPAT, fără cifre OOS",
            "structural_flag": f"mediana cost_R complet (scenariu pesimist de ieșire) pe TOATE semnalele loggate în antrenare > {STRUCTURAL_COST_R}; "
                               "estimarea a priori de mai jos e o presupunere de volatilitate, cea măsurată e în SEARCH-mde.json",
            "verdict": "ca PB2–PB6 (stats.decide): SUB-POWERED dacă n_OOS < max(100, n necesar); ACCEPTAT dacă mean>0 ȘI CI95 jos (cluster-zi)>0 "
                       "ȘI mean > MDE_R(n); altfel RESPINS",
            "multiplicity": f"CÂȘTIGĂTOR = ACCEPTAT + respins de Holm–Bonferroni pe familia lotului (m = {H.N_LOT}, FWER 0,05, p-valori "
                            "bilaterale din SE cluster-robust pe zi, df=G−1; ipotezele fără OOS au p=1). Se raportează și sensibilitatea la m = "
                            f"{H.COUNTER_END} (contor cumulativ). Fals-pozitive așteptate raportate.",
            "lane": "câștigătorii intră DOAR în lane-ul exploratoriu v2 (sizing 0), porți PB6-live; maker (M6, X1) se judecă și se etichetează separat",
        },
        "hypotheses": hyps,
    }


def registry_path():
    return os.path.join(DOCS, "registry.json")


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_json(path):
    with open(path) as f:
        return json.load(f)


def write_registry():
    os.makedirs(DOCS, exist_ok=True)
    reg = build_registry()
    with open(registry_path(), "w") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    with open(os.path.join(DOCS, "registry.md"), "w") as f:
        f.write(report.registry_md(reg))
    print(f"Registru scris: {registry_path()} ({H.N_LOT} ipoteze, contor {H.COUNTER_START}→{H.COUNTER_END})")


LOTS = {2: (H.HYPOTHESES_LOT2, H.BY_ID_LOT2, H.COUNTER_START_LOT2, H.N_LOT2, H.COUNTER_END_LOT2),
        3: (H.HYPOTHESES_LOT3, H.BY_ID_LOT3, H.COUNTER_START_LOT3, H.N_LOT3, H.COUNTER_END_LOT3),
        4: (H.HYPOTHESES_LOT4, H.BY_ID_LOT4, H.COUNTER_START_LOT4, H.N_LOT4, H.COUNTER_END_LOT4),
        5: (H.HYPOTHESES_LOT5, H.BY_ID_LOT5, H.COUNTER_START_LOT5, H.N_LOT5, H.COUNTER_END_LOT5),
        6: (H.HYPOTHESES_LOT6, H.BY_ID_LOT6, H.COUNTER_START_LOT6, H.N_LOT6, H.COUNTER_END_LOT6),
        7: (H.HYPOTHESES_LOT7, H.BY_ID_LOT7, H.COUNTER_START_LOT7, H.N_LOT7, H.COUNTER_END_LOT7),
        8: (H.HYPOTHESES_LOT8, H.BY_ID_LOT8, H.COUNTER_START_LOT8, H.N_LOT8, H.COUNTER_END_LOT8)}

# Referința lotului 7: DCA-1H singur (lotul 6, fără poartă), simulat pe ACEEAȘI fereastră și ACELEAȘI fold-uri.
# Nu e o variantă nouă (nu intră în contor, Holm sau verdict) — doar comparația decisivă cerută de brief.
LOT_REFERENCE = {7: "DCA-1H", 8: "DCA-1H"}
LOT_CRITERION = {8: ("o variantă e „mai bună decât DCA-1H” doar dacă expectancy depășește referința ȘI ΣR/lună nu scade "
                     "sub referință (regula lotului 7); ambele condiții raportate explicit, agregat și pe fold-uri.")}
LOT_TITLES = {7: "Confluență PB6 × DCA-1H (16 decembrie 2026)",
              8: "Variante de scară DCA: niveluri și ponderi (16 decembrie 2026)"}


def write_registry_lot(lot):
    """Adaugă ipotezele lotului peste registrul existent (loturile anterioare rămân înghețate)."""
    hyps_lot, _, c_start, n_lot, c_end = LOTS[lot]
    reg = read_json(registry_path())
    existing = {h["id"] for h in reg["hypotheses"]}
    for h in hyps_lot:
        if h["id"] in existing:
            sys.exit(f"REFUZ: {h['id']} există deja în registru — lotul {lot} e deja înghețat.")
        sl = h["prior_sl_pct"]
        reg["hypotheses"].append(dict(h, prior_atr_pct=H.ATR_PCT_PRIOR[h["tf"]], prior_sl_pct=sl,
                                      prior_cost_r_true=engine.true_cost_r(h["cost_model"], sl),
                                      prior_structural=engine.true_cost_r(h["cost_model"], sl) > STRUCTURAL_COST_R,
                                      label=h["cost_model"], lot=lot))
    reg["counter_end"] = c_end
    reg["n_lot"] = len(reg["hypotheses"])
    reg["lot"] = "1 + mining-1 + " + " + ".join(str(x) for x in range(2, lot + 1))
    reg["decision_rules"][f"lot{lot}_multiplicity"] = (
        f"CÂȘTIGĂTOR lotul {lot} = ACCEPTAT + respins de Holm–Bonferroni pe familia lotului {lot} (m = {n_lot}); "
        f"sensibilitate raportată la m = {c_end} (contor cumulativ). Aceleași porți ca lotul 1.")
    if lot == 2:
        reg["decision_rules"]["lot2_source"] = (
            "MSS1: video YouTube 100XClub 'BITCOIN RALLY OR CRASH — THESE LEVELS DECIDE' (reguli extrase, nu cifre). "
            "MSS2: rafinarea lui Mihai (zona Fibonacci 0,68–0,70, MSS 15m, context 4h).")
    if lot == 3:
        reg["decision_rules"]["lot3_source"] = (
            "MSS3: decizia lui Mihai (14 decembrie 2026) după respingerea MSS1/MSS2 — același setup ca MSS2, "
            "trigger și entry pe 1h în loc de 15m.")
    if lot == 4:
        reg["decision_rules"]["lot4_source"] = (
            "MSS4: decizia lui Mihai (14 decembrie 2026) după MSS3 — același setup, trigger și entry pe 4h; "
            "ultima treaptă a scării 15m → 1h → 4h.")
    if lot == 6:
        reg["decision_rules"]["lot6_source"] = (
            "Designul lui Mihai (14 decembrie 2026, confirmat pe imagine): scară DCA 0,5 (1u) / 0,618 (2u) / "
            "0,786 (3u) după MSS, armare 0,786, stop dincolo de origine, fără expirare/time-stop.")
    if lot == 7:
        reg["decision_rules"]["lot7_source"] = (
            "Ideea lui Mihai (16 decembrie 2026): „când amândouă [PB6 și DCA-1H] dau semnal de short sau long, atunci să "
            "se ia trade-ul”. Brief: docs/briefs/lot7-confluenta-pb6-dca.md (pre-înregistrat, preview MDE doar pe n/σ).")
        reg["decision_rules"]["lot7_comparison"] = (
            "Raportul compară fiecare variantă consumată cu DCA-1H singur pe ACELEAȘI fold-uri OOS: expectancy/trade, ΣR "
            "total, R/lună, maxDD, n, rata armărilor suprimate de poartă. Îmbunătățire reală = expectancy peste DCA-1H fără "
            "prăbușirea ΣR/lună; media mai mare cu ΣR/lună mult mai mic = filtru care taie ocazii, raportat ca atare. "
            "Câștigătorul intră doar într-un lane exploratoriu nou, separat (jurnal propriu, sizing 0), la decizia lui "
            "Mihai; nu se amestecă în verdictul DCA1H. Nicio cifră nu justifică bani reali.")
        reg["decision_rules"]["lot7_interpretations"] = (
            "Confirmate de Muse/Mihai (16 dec 2026) înainte de registru: (1) CF1 — poziția PB6 oprită de stop e închisă la "
            "ÎNCHIDEREA barei 4h în care e atins stopul (singura citire cauzală); ieșirea pe canal la open-ul barei de după "
            "semnal; poziție încă deschisă la capătul datelor = deschisă. (2) CF2/CF3 — fereastra (T−24h, T] / (T−7 zile, T], "
            "exact 6 / 42 bare 4h, inclusiv bara care se închide la T.")
        reg["decision_rules"]["lot7_pre_mde_checks"] = (
            "docs/search/lot7-checks.json (fereastra lotului 6, end 2026-12-14). (a) Poarta dezactivată: jurnal și trade-uri "
            "identice cu DCA-1H lotul 6, n_train=250, n_signals=2403, n necesar 428; σ recalculat 1,1065825 vs 1,1063772 comis — "
            "cauza: API-ul de funding MEXC păstrează doar ~1.620 de settle-uri (acum de la 2025-06-24), mediana funding-ului "
            "estimat din antrenare s-a mișcat; nu e o schimbare de definiție (acceptat, decizia Muse/Mihai). (b) Paritate stare "
            "PB6 vs logica live, 30 zile: 174 = 174 evenimente ema_ok, 54 = 54 poziții, 0/51.840 nepotriviri de stare. "
            "(c) Trunchiere pe date reale: 0 nepotriviri în 518.678 comparații; excepție documentată 18/518.760, toate CF1: "
            "semnal PB6 pe ultima bară 4h a seriei tăiate, a cărui poziție se decide cu porțile înghețate PB6 pe open-ul barei "
            "următoare = prețul la T (cunoscut la T, nu informație din viitor) — artefact de graniță al tăierii; semantica CF1 "
            "nu se schimbă. Protecție: etapa OOS verifică check_train_parity (MDE ⊆ rularea completă) și refuză la orice "
            "diferență neexplicată.")
    if lot == 8:
        reg["decision_rules"]["lot8_source"] = (
            "Mihai a dat libertate lui Muse să propună variante de parametri ai scării (inclusiv 0,886); candidații au "
            "fost selectați DOAR pe putere și mecanism din preview-ul de putere pe blocul de antrenare "
            "(docs/search/lot8-preview.json: n_train, σ, raport de proiecție — nicio cifră de performanță). Brief: "
            "docs/briefs/lot8-scari-dca.md. Candidații preview-ului rămași în afara lotului (CF1-lărgit 0,72×, scara "
            "0,618/0,786/0,886 0,75×, ponderi 1/1/1, PB6 trailing) NU sunt înregistrați și nu intră în contor.")
        reg["decision_rules"]["lot8_comparison"] = (
            "Raportul compară fiecare variantă consumată cu DCA-1H singur pe ACELEAȘI fold-uri OOS: expectancy, ΣR total, "
            "R/lună, maxDD, n. O variantă e „mai bună decât DCA-1H” doar dacă expectancy depășește referința ȘI ΣR/lună nu "
            "scade sub referință (regula lotului 7); ambele condiții se raportează explicit, pe fold-uri. Câștigătorul "
            "formal intră doar într-un lane exploratoriu nou pe hârtie, la decizia separată a lui Mihai; nicio propunere "
            "de sizing; nu se amestecă în verdictul DCA1H.")
        reg["decision_rules"]["lot8_pre_mde_checks"] = (
            "docs/search/lot8-checks.json (fereastra lotului 6, end 2026-12-14; amprente 1h/4h = lotul 6). (a) Scara "
            "standard declarată explicit (`ladder_levels` 0,5/0,618/0,786, 1/2/3): jurnal și trade-uri identice cu DCA-1H "
            "lotul 6, n_train=250, n_signals=2403, n necesar 428; σ 1,1065825 cu funding-ul MEXC curent (fereastră "
            "mobilă; 1,1063772 comis) — notat, nu criteriu, ca la lotul 7. (b) Trunchiere builder de scară pe date "
            "reale (DW1–DW3, 12 simboluri, tăieri la cele 4 granițe de fold): 0 serii cu diferențe, 86.901 evenimente "
            "comparate. (c) n_train și σ ale DW1–DW3 = preview-ul de putere (458/0,851; 168/1,289; 249/1,143).")
    if lot == 5:
        reg["decision_rules"]["lot5_source"] = (
            "Designul lui Mihai (14 decembrie 2026): armare la 0,786; MSS declanșează setup-ul; intrarea doar când "
            "prețul se întoarce la 0,786 (limit); timpul nu contează (fără expirare/time-stop); stop dincolo de "
            "originea piciorului. Toate timeframe-urile încercate anterior: 15m, 1h, 4h.")
    with open(registry_path(), "w") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    with open(os.path.join(DOCS, "registry.md"), "a") as f:
        f.write(f"\n\n---\n\n## Lotul {lot} — {LOT_TITLES.get(lot, 'MSS + retragere (14 decembrie 2026)')}\n\n")
        f.write(f"Contor: {c_start} → {c_end}. Reguli înghețate mai jos; detaliile complete în `registry.json`.\n\n")
        if lot in LOT_REFERENCE:
            f.write(f"- **Comparație decisivă:** {reg['decision_rules'][f'lot{lot}_comparison']}\n\n")
        for h in hyps_lot:
            costs = ("maker (fee 0,02%/leg presupus, slippage 0,02% doar pe leg-urile market), stop structural, "
                     "poartă cost_R > 0,25" if h["cost_model"] == "maker"
                     else "taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25")
            f.write(f"### {h['id']} — {h['name']}\n\n- **Mecanism:** {h['mechanism']}\n- **Reguli:** {h['rules']}\n"
                    f"- **Costuri:** {costs}.\n\n")
    print(f"Registru lotul {lot} scris: contor {c_start}→{c_end}")


# ----------------------------------------------------------------------------------------------- simulare

def hyp_window(h, end_ms, synth_start=None):
    start = synth_start if synth_start is not None else data.window_start(h["tf"], end_ms, h["months"])
    return start, stats.fold_bounds(start, end_ms)


def run_hyp(h, bars_by_sym, funding, start_ms, end_ms, cut_ms=None, ctx_by_sym=None):
    """(log, trades). Cu `cut_ms`: serie tăiată (fără bare după el), evaluare doar înainte de el, iar pozițiile rămase
    deschise la tăiere (period_end artificial) se elimină — în rularea completă ele traversează granița (purge)."""
    log, trades, step = [], [], h["step"]
    for sym, bars in bars_by_sym.items():
        b = bars if cut_ms is None else [x for x in bars if x["t"] + step <= cut_ms]
        cb = (ctx_by_sym or {}).get(sym)
        if cb is not None and cut_ms is not None:
            cb = [x for x in cb if x["t"] + H.STEP_MS[h["ctx_tf"]] <= cut_ms]
        lg, tr = engine.process(sym, b, funding.get(sym, []), h, start_ms, cut_ms, ctx_bars=cb)
        if cut_ms is not None:
            tr = [t for t in tr if not t["period_end"]]
        for row in lg:
            row["hyp"] = h["id"]
        log.extend(lg)
        trades.extend(tr)
    return log, trades


def mde_entry(h, log, trades, bounds, start_ms):
    day = stats.DAY_MS
    train_days = (bounds[1] - bounds[0]) / day
    oos_days = (bounds[-1] - bounds[1]) / day
    folds, _ = stats.assign_folds(trades, bounds)
    rs = [t["r_net"] for t in folds[0]]
    _, sd = stats.mean_sd(rs)
    src = "bloc antrenare"
    if len(rs) < stats.MIN_TRAIN_N or sd is None:
        sd, src = stats.SD_FALLBACK, "fallback documentat σ=1,2R (antrenare <30 trade-uri)"
    n_req = stats.mde_n(sd)
    need = max(100, n_req)
    rate = len(rs) / train_days
    proj = rate * oos_days
    costs = sorted(r["cost_r_true"] for r in log if r["cost_r_true"] is not None)
    gate = sorted(r["cost_r"] for r in log if r["cost_r"] is not None)
    med = costs[len(costs) // 2] if costs else None
    suppressed = {}
    for r in log:
        for x in r["reasons"]:
            k = x.split(":")[0] if x.startswith("filter") else x
            suppressed[k] = suppressed.get(k, 0) + 1
    return {
        "start_ms": start_ms, "bounds": bounds, "n_train": len(rs), "sd": sd, "sd_source": src, "n_req": n_req,
        "n_needed_for_verdict": need, "train_rate_per_day": rate, "projected_oos_n": proj,
        "projection_ratio": proj / need, "consume_oos": proj >= CONSUME_RATIO * need,
        "mde_r_at_projected_n": stats.mde_effect(sd, round(proj)) if proj >= 1 else None,
        "n_signals_train": len(log), "n_traded_train_raw": sum(1 for r in log if r["traded"]),
        "suppressed_train": suppressed,
        "cost_r_true_median_train": med, "cost_r_gate_median_train": gate[len(gate) // 2] if gate else None,
        "structural_flag": bool(med is not None and med > STRUCTURAL_COST_R),
    }


def train_keys(trades, bounds):
    return {(t["sym"], t["entry_ts"]): t for t in stats.assign_folds(trades, bounds)[0][0]}


def check_train_parity(h, full_trades, bars, fund, window, n_mde, ctx_by_sym=None):
    """Antrenarea din rularea completă vs MDE (serie tăiată). Cerință: trade-urile MDE ⊆ cele din rularea completă și
    orice trade în plus iese la open-ul barei care încă nu era închisă la graniță (artefact de tăiere: în seria tăiată el
    ar fi `period_end` și e eliminat). Orice altă diferență = look-ahead/neconcordanță → REFUZ."""
    st, en, b = window
    _, cut = run_hyp(h, bars, fund, st, en, cut_ms=b[1], ctx_by_sym=ctx_by_sym)
    kf, kc = train_keys(full_trades, b), train_keys(cut, b)
    if len(kc) != n_mde:
        sys.exit(f"REFUZ: {h['id']}: n antrenare reprodus {len(kc)} != {n_mde} din MDE.")
    if set(kc) - set(kf):
        sys.exit(f"REFUZ: {h['id']}: trade-uri din MDE absente în rularea completă.")
    last_end = max(x["t"] + h["step"] for sym_bars in bars.values() for x in sym_bars if x["t"] + h["step"] <= b[1])
    for k in set(kf) - set(kc):
        if not (kf[k]["exit_ts"] >= last_end and kf[k]["exit_ts"] <= b[1]):
            sys.exit(f"REFUZ: {h['id']}: diferență neexplicată la {k}.")
    return len(kf) - len(kc)


def run_reference(lot, ds, fund, windows, hyps):
    """Referința lotului (DCA-1H singur, regulile lotului 6) pe fereastra și fold-urile primei ipoteze a lotului."""
    ref = H.BY_ID_LOT6[LOT_REFERENCE[lot]]
    st, en, b = windows[hyps[0]["id"]]
    bars = {s: data.to_bars(d["rows"]) for s, d in ds[ref["tf"]].items()}
    ctx_by = {s: data.to_bars(d["rows"]) for s, d in ds[ref["ctx_tf"]].items()}
    lg, tr = run_hyp(ref, bars, fund, st, None, ctx_by_sym=ctx_by)
    print(f"    referință {ref['id']} (fără poartă): {len(lg)} semnale, {len(tr)} trade-uri", flush=True)
    crit = LOT_CRITERION.get(lot)
    return {"id": ref["id"], "log": lg, "trades": tr, "bounds": b, "start": st, "end": en, "criterion": crit}


def signal_log_sha256(rows):
    """sha256 pe conținutul CSV necomprimat al jurnalului de semnale (antet + rânduri) — independent de gzip."""
    import io
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(report.SIGNAL_HEADER)
    w.writerows(rows)
    return hashlib.sha256(buf.getvalue().encode("utf-8")).hexdigest()


# ----------------------------------------------------------------------------------------------- date

def load_all(end_ms, cache, synthetic, tfs=None):
    """({tf: {sym: {src, rows}}}, funding, parity, synth_info). `tfs`: doar aceste timeframe-uri (lotul 7: 1h + 4h;
    fără 15m nu se măsoară paritatea spot–perp pe M15 — limitare raportată)."""
    if synthetic:
        sizes = {"1d": 1500, "4h": 4000, "1h": 5000, "15m": 9000, "5m": 6000, "1m": 4000}
        ds, info = {}, {}
        for tf, n in sizes.items():
            ds[tf] = {}
            for k, s in enumerate(H.SYMBOLS[:4]):
                bars = data.synthetic_bars(n, H.STEP_MS[tf], seed=k + 31, price=100.0 * (k + 1))
                ds[tf][s] = {"src": "sintetic", "rows": data._rows(bars)}
            first = ds[tf][H.SYMBOLS[0]]["rows"][0][0]
            last = ds[tf][H.SYMBOLS[0]]["rows"][-1][0] + H.STEP_MS[tf]
            info[tf] = (first + H.DATASETS[tf]["warmup_bars"] * H.STEP_MS[tf], last)
        last4 = info["4h"][1]
        fund = {s: data.synthetic_funding(info["4h"][0] - 70 * 8 * 3_600_000, last4, seed=k)
                for k, s in enumerate(H.SYMBOLS[:4])}
        return ds, fund, {}, info
    ds = {}
    for tf in H.DATASETS:
        if tfs is not None and tf not in tfs:
            continue
        ds[tf] = data.load_tf(tf, end_ms, cache)
        print(f"  date {tf}: {sum(len(d['rows']) for d in ds[tf].values())} bare, "
              f"surse {sorted({d['src'] for d in ds[tf].values()})}", flush=True)
    fund = data.load_funding(end_ms, cache)
    par = data.load_parity(end_ms, cache, ds["15m"]) if "15m" in ds else {}
    return ds, fund, par, None


def by_tf(hyps):
    out = {}
    for h in hyps:
        out.setdefault(h["tf"], []).append(h)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["registry", "fetch", "mde", "oos"], default=None)
    ap.add_argument("--synthetic", action="store_true", help="rulare uscată, fără rețea")
    ap.add_argument("--end-ms", type=int)
    ap.add_argument("--cache", default=CACHE)
    ap.add_argument("--out", default=None, help="director de ieșire (implicit docs/search)")
    ap.add_argument("--lot", type=int, default=1, choices=[1, 2, 3, 4, 5, 6, 7, 8])
    a = ap.parse_args(argv)
    if a.synthetic:
        out_docs = a.out or os.path.join(ROOT, "backtests", "search", "out_dry")
        stages = ["mde", "oos"]
    else:
        out_docs = a.out or DOCS
        if a.stage is None:
            sys.exit("Specifică --stage registry|mde|oos (sau --synthetic).")
        stages = [a.stage]
    if "registry" in stages:
        if a.lot >= 2:
            write_registry_lot(a.lot)
        else:
            write_registry()
        return
    os.makedirs(out_docs, exist_ok=True)
    reg_file = os.path.join(out_docs, "registry.json") if a.synthetic else registry_path()
    if a.synthetic:
        with open(reg_file, "w") as f:
            json.dump(build_registry(), f, indent=1, ensure_ascii=False, sort_keys=True)
    if not os.path.exists(reg_file):
        sys.exit("REFUZ: lipsește registry.json — rulează întâi --stage registry și comite-l (brief SEARCH, Faza A).")
    reg_sha = sha256_file(reg_file)
    mde_file = os.path.join(out_docs, "SEARCH-mde.json")

    end_ms = a.end_ms
    if end_ms is None and "mde" not in stages and os.path.exists(mde_file):
        mde_all = read_json(mde_file)  # reproducere exactă a perioadei înghețate
        # loturile >= 2 au propria fereastră în secțiunea lor (nivelul de sus = lotul 1)
        end_ms = (mde_all.get(f"lot{a.lot}") or {}).get("end_ms") if a.lot >= 2 else None
        end_ms = end_ms or mde_all["end_ms"]
    if a.synthetic:
        end_ms = None
    else:
        end_ms = end_ms or default_end_ms()
        if "oos" in stages and not os.path.exists(mde_file):
            sys.exit("REFUZ: lipsește SEARCH-mde.json — rulează întâi --stage mde și comite-l (brief SEARCH, Faza B).")

    print(f"Încarc date (end {iso(end_ms) if end_ms else 'sintetic'})...", flush=True)
    tfs = None
    if a.lot >= 7:  # doar timeframe-urile de care au nevoie ipotezele lotului (+ context)
        tfs = {h["tf"] for h in LOTS[a.lot][0]} | {h["ctx_tf"] for h in LOTS[a.lot][0] if h.get("ctx_tf")}
    ds, fund, par, sinfo = load_all(end_ms, a.cache, a.synthetic, tfs=tfs)
    if "fetch" in stages:
        print(f"Cache complet pentru end_ms={end_ms}: " + ", ".join(f"{tf}={sum(len(d['rows']) for d in v.values())}" for tf, v in ds.items()))
        for ev in data.ACCESS_LOG:
            print("  acces:", ev)
        return
    if a.lot >= 2:
        hyps, by_id = list(LOTS[a.lot][0]), LOTS[a.lot][1]
    else:
        hyps, by_id = list(H.HYPOTHESES), H.BY_ID
    fp = {tf: data.fingerprint(ds[tf]) for tf in ds}
    gaps = {tf: {s: data.count_gaps(d["rows"], H.STEP_MS[tf]) for s, d in ds[tf].items()} for tf in ds}

    windows, bars_cache = {}, {}
    for h in hyps:
        if a.synthetic:
            st, en = sinfo[h["tf"]]
            windows[h["id"]] = (st, en, stats.fold_bounds(st, en))
        else:
            st, b = hyp_window(h, end_ms)
            windows[h["id"]] = (st, end_ms, b)

    bars_by_tf = {}

    def sim_group(tf, mode, mde=None):
        """{hid: (log, trades)}; mode 'train' (tăiat) sau 'full'/'mixed' (full doar pentru ipotezele consumate)."""
        bars = {s: data.to_bars(d["rows"]) for s, d in ds[tf].items()}
        bars_by_tf[tf] = bars
        res = {}
        for h in [x for x in hyps if x["tf"] == tf]:
            st, en, b = windows[h["id"]]
            full = mode == "full" or (mode == "mixed" and mde["hypotheses"][h["id"]]["consume_oos"])
            ctx_by = None
            if h.get("ctx_tf"):
                ctx_by = {s: data.to_bars(d["rows"]) for s, d in ds[h["ctx_tf"]].items()}
            if full:
                res[h["id"]] = run_hyp(h, bars, fund, st, None, ctx_by_sym=ctx_by)
            else:
                res[h["id"]] = run_hyp(h, bars, fund, st, en, cut_ms=b[1], ctx_by_sym=ctx_by)
            print(f"    {h['id']} ({tf}): {len(res[h['id']][0])} semnale, {len(res[h['id']][1])} trade-uri"
                  + ("" if full else " [antrenare]"), flush=True)
        return res

    if "mde" in stages:
        print("Etapa MDE (doar antrenare)...", flush=True)
        mde = {"program": "SEARCH", "lot": a.lot, "registry_sha256": reg_sha, "end_ms": end_ms, "synthetic": a.synthetic,
               "fingerprint": fp, "gaps": gaps, "params": {"target_r": stats.TARGET_R, "alpha": stats.ALPHA,
                                                           "power": stats.POWER, "consume_ratio": CONSUME_RATIO,
                                                           "structural_cost_r": STRUCTURAL_COST_R,
                                                           "sd_fallback": stats.SD_FALLBACK},
               "hypotheses": {}}
        for tf in ds:
            for hid, (lg, tr) in sim_group(tf, "train").items():
                st, en, b = windows[hid]
                m = mde_entry(by_id[hid], lg, tr, b, st)
                m["end_ms"] = en
                mde["hypotheses"][hid] = m
        if a.lot >= 2 and not a.synthetic:
            full = read_json(mde_file) if os.path.exists(mde_file) else {}
            full[f"lot{a.lot}"] = mde
            mde = full
        with open(mde_file, "w") as f:
            json.dump(mde, f, indent=1, ensure_ascii=False, sort_keys=True)
            f.write("\n")
        print(f"MDE scris: {mde_file}")
        mde = mde[f"lot{a.lot}"] if a.lot >= 2 and not a.synthetic else mde
        for hid in (h["id"] for h in hyps):
            m = mde["hypotheses"].get(hid)
            if m:
                print(f"  {hid}: n_train={m['n_train']} σ={m['sd']:.2f}R n_nec={m['n_needed_for_verdict']} "
                      f"proiecție={m['projected_oos_n']:.0f} ({m['projection_ratio']:.2f}×) "
                      f"cost_R_med={m['cost_r_true_median_train']} structural={m['structural_flag']} "
                      f"consumă OOS={m['consume_oos']}")

    if "oos" in stages:
        mde = read_json(mde_file)
        if a.lot >= 2 and not a.synthetic:
            if f"lot{a.lot}" not in mde:
                sys.exit(f"REFUZ: lipsește secțiunea lot{a.lot} din SEARCH-mde.json — rulează întâi --stage mde --lot {a.lot}.")
            mde = mde[f"lot{a.lot}"]
            end_ms = mde["end_ms"]
        if a.synthetic is False:
            if mde["registry_sha256"] != reg_sha:
                sys.exit("REFUZ: registry.json diferă de cel înghețat în SEARCH-mde.json (sha256) — registrul nu se modifică după MDE.")
            if mde["fingerprint"] != json.loads(json.dumps(fp)) or mde["gaps"] != json.loads(json.dumps(gaps)):
                sys.exit("REFUZ: datele diferă de amprentele din SEARCH-mde.json — rulează din nou --stage mde.")
        print("Etapa OOS...", flush=True)
        results = {}
        for tf in ds:
            for hid, (lg, tr) in sim_group(tf, "mixed", mde).items():
                st, en, b = windows[hid]
                cons = mde["hypotheses"][hid]["consume_oos"]
                n_tr = len(stats.assign_folds(tr, b)[0][0])
                if not cons:
                    if n_tr != mde["hypotheses"][hid]["n_train"]:
                        sys.exit(f"REFUZ: {hid}: n antrenare {n_tr} != {mde['hypotheses'][hid]['n_train']} din MDE.")
                else:
                    ctx_by = None
                    if by_id[hid].get("ctx_tf"):
                        ctx_by = {s: data.to_bars(d["rows"]) for s, d in ds[by_id[hid]["ctx_tf"]].items()}
                    check_train_parity(by_id[hid], tr, bars_by_tf[tf], fund, windows[hid], mde["hypotheses"][hid]["n_train"], ctx_by_sym=ctx_by)
                results[hid] = {"log": lg, "trades": tr, "consumed": cons, "bounds": b, "start": st, "end": en}
        reference = None
        if a.lot in LOT_REFERENCE and any(r["consumed"] for r in results.values()):
            reference = run_reference(a.lot, ds, fund, windows, hyps)
        md, sig_files = report.build(results, mde, reg=read_json(reg_file), fp=fp, gaps=gaps, parity=par,
                                     access_log=data.ACCESS_LOG, iso=iso, synthetic=a.synthetic,
                                     m_lot=(LOTS[a.lot][3] if a.lot >= 2 else None), lot_label=a.lot,
                                     order_ids=[h["id"] for h in hyps], reference=reference)
        res_dir = os.path.join(out_docs, "results")
        os.makedirs(os.path.join(res_dir, "signals"), exist_ok=True)
        with open(os.path.join(res_dir, f"lot-{a.lot}.md"), "w") as f:
            f.write(md)
        hashes = {}
        for hid, rows in sig_files.items():
            with gzip.open(os.path.join(res_dir, "signals", f"{hid}.csv.gz"), "wt", newline="") as f:
                w = csv.writer(f)
                w.writerow(report.SIGNAL_HEADER)
                w.writerows(rows)
            hashes[hid] = signal_log_sha256(rows)
        for hid, hx in hashes.items():
            print(f"  jurnal semnale {hid}: sha256(conținut CSV) = {hx}")
        print(f"Raport: {os.path.join(res_dir, f'lot-{a.lot}.md')} + jurnale în {os.path.join(res_dir, 'signals')}")


if __name__ == "__main__":
    main()
