"""Generează registrul (registry.md) și raportul lotului 1 (lot-1.md) + jurnalele de semnale."""

from collections import Counter
import json
import os
from statistics import median

from backtests.pb2 import stats
from backtests.pb3.report import _f, _row, HEAD
from backtests.pb6.report import concentration

from . import engine, hypotheses as H, stats2

DAY = 86_400_000
SIGNAL_HEADER = ["hyp", "sym", "t_utc", "dir", "close", "atr14", "entry", "stop", "sl_pct", "cost_r_gate",
                 "cost_r_true", "traded", "reasons", "exit_reason", "r_net", "info"]
NOTES = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                     "docs", "search", "results", "lot-1-notes.md")


# ----------------------------------------------------------------------------------------------- registru

def registry_md(reg):
    L, w = [], None
    w = L.append
    c = reg["costs"]
    w("# Registrul de ipoteze — Programul SEARCH, lotul 1")
    w("")
    w(f"Brief: `docs/briefs/SEARCH-program.md`. Contor cumulativ de variante: pornește de la **{reg['counter_start']}** "
      f"(PB1–PB6, PB2b, PB1X); lotul 1 adaugă **{reg['n_lot']}** → **{reg['counter_end']}**. Sursa de adevăr mașină-citibilă: "
      "`registry.json` (generat din `backtests/search/hypotheses.py`).")
    w("")
    w("**Acest registru se comite ÎNAINTE de orice cifră OOS.** Regulile de mai jos sunt înghețate; orice schimbare ulterioară "
      "= ipoteză nouă în lotul următor, cu contorul actualizat. Etapa `oos` verifică mecanic sha256-ul acestui fișier față "
      "de cel înghețat în `SEARCH-mde.json` și refuză dacă diferă.")
    w("")
    w("## Convenții comune (toate ipotezele)")
    w("")
    w(f"- **Univers:** {len(reg['symbols'])} simboluri fixe ({', '.join(s[:-4] for s in reg['symbols'])} — USDT). Bare închise doar; "
      "indicatori cauzali (testați prin trunchiere pe fiecare timeframe).")
    w("- **Ferestre de date (declarate):** " + "; ".join(
        f"{tf}: {d['months']} luni (+{d['warmup_bars']} bare încălzire)" for tf, d in reg["datasets"].items()) +
      ". 1m: 2 luni (fereastra practică de descărcare în lotul 1, 12 simboluri); 5m: 12 luni. F1/F2: 17 luni (istoricul de "
      "funding MEXC începe la 2025-06-21). Sfârșitul ferestrei = începutul zilei UTC a rulării `mde`, înghețat în `SEARCH-mde.json`.")
    w("- **Entry executabil:** open-ul barei următoare (taker) sau, doar la ipotezele maker declarate, ordin limit cu simulare de fill "
      "(vezi `engine.py`). O poziție per simbol. Stop = entry ∓ stop_mult×ATR14 (Wilder). SL-first (worst case) când o bară atinge "
      "stop și țintă.")
    w(f"- **Costuri:** taker fee {c['fee_taker'] * 100:.2f}%/leg + slippage {c['slip_per_market_leg'] * 100:.2f}%/leg; **maker** fee "
      f"{c['fee_maker'] * 100:.2f}%/leg ({c['fee_maker_note']}), slippage doar pe leg-urile market (stop, time-stop, semnal, fill marketabil). "
      f"Funding: {c['funding']}.")
    w(f"- **Porți de execuție:** `cost` (cost_R de poartă > {c['cost_gate_r']} → suprimat), `stop_too_tight` (< {c['min_stop_pct'] * 100:.2f}%), "
      "filtre de ipoteză, `position_open`, `no_fill`, `bad_geometry`. Jurnal orb: fiecare semnal logat cu motivul suprimării.")
    w(f"- **Dezavantaj structural:** mediana cost_R complet (pesimist) pe toate semnalele din antrenare > {c['structural_cost_r']}. "
      "Mai jos e o estimare a priori (presupunând ATR/preț tipic per timeframe — presupunere, NU măsurată); marcajul măsurat e în `SEARCH-mde.json`.")
    w("- **Walk-forward purged:** 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ, rată, cost_R), 4 fold-uri OOS; purge pe "
      "trade-uri care traversează granițe + embargo 1 zi; CI95 cluster-robust pe zi.")
    w("")
    w("## Reguli de decizie (scrise înainte de rezultate)")
    w("")
    for k, v in reg["decision_rules"].items():
        w(f"- **{k}:** {v}")
    w("")
    w("## Grila de ipoteze")
    w("")
    w("| id | nume | familie | tf | model | fereastră | stop | cost_R a priori | structural a priori |")
    w("|---|---|---|---|---|---|---|---|---|")
    for h in reg["hypotheses"]:
        w(f"| {h['id']} | {h['name']} | {h['family']} | {h['tf']} | {h['label']} | {h['months']} luni | {h['stop_mult']}×ATR | "
          f"{h['prior_cost_r_true']:.2f} | {'DA' if h['prior_structural'] else 'nu'} |")
    w("")
    for h in reg["hypotheses"]:
        w(f"### {h['id']} — {h['name']}")
        w("")
        w(f"- **Mecanism economic (cine plătește):** {h['mechanism']}")
        w(f"- **Reguli înghețate:** {h['rules']}")
        w(f"- **Parametri:** `{json.dumps(h['params'], sort_keys=True)}`, stop {h['stop_mult']}×ATR14, ieșire: {h['exit_text'] or '—'}, "
          f"time-stop: {h['max_bars'] or '—'} bare, stop-and-reverse: {'da' if h['reenter_at_exit_open'] else 'nu'}.")
        w(f"- **Timeframe / model / fereastră:** {h['tf']} / {h['label']} / {h['months']} luni.")
        w(f"- **cost_R a priori** (ATR/preț presupus {h['prior_atr_pct'] * 100:.2f}% → stop {h['prior_sl_pct'] * 100:.2f}%): "
          f"{h['prior_cost_r_true']:.2f}" + (" — **structural dezavantajată a priori**" if h["prior_structural"] else "") + ".")
        w("")
    w("## Familii excluse din lotul 1")
    w("")
    w("- **PB7 (lichidări)** — blocat pe date până la o sursă verificabilă (brief SEARCH).")
    w("- Strategii minate din GitHub public — brief separat (`SEARCH-public-mining.md`), în afara lotului 1.")
    w("")
    return "\n".join(L) + "\n"


# ----------------------------------------------------------------------------------------------- raport

def _log_rows(hid, log, iso):
    rows = []
    for x in log:
        rows.append([hid, x["sym"], iso(x["t"]), x["dir"], x["close"], _f(x["atr"], 6), x["entry"], x["stop"],
                     _f(x["sl_pct"], 5), _f(x["cost_r"], 3), _f(x["cost_r_true"], 3), int(x["traded"]),
                     "+".join(x["reasons"]), x["exit_reason"] or "",
                     _f(x["r_net"], 4) if x["r_net"] is not None else "",
                     json.dumps({k: (round(v, 6) if isinstance(v, float) else v) for k, v in x["info"].items()},
                                sort_keys=True)])
    return rows


def _ci_dict(s):
    return {"mean": s["mean"], "se": s["se"], "clusters": s["clusters"]}


MONTH_DAYS = 30.4375


def armings(log):
    """Rândurile de armare (scară DCA declanșată de MSS) — setup-urile moarte nu sunt armări."""
    return [x for x in log if "ladder" in x["info"]]


def compare_row(label, trades, log_oos, oos_days):
    """Rând de comparație: n, expectancy, ΣR, R/lună, maxDD, armări OOS, rata suprimării de poartă."""
    s = stats.summarize(trades)
    tot = sum(t["r_net"] for t in trades)
    arm = armings(log_oos)
    gated = sum(1 for x in arm if "confluence_gate" in x["reasons"])
    rate = gated / len(arm) if arm else None
    return (f"| {label} | {s['n']} | {_f(s['mean'])} | [{_f(s['ci_lo'])}; {_f(s['ci_hi'])}] | {_f(tot, 2)} | "
            f"{_f(tot / (oos_days / MONTH_DAYS), 2)} | {_f(s['max_dd'], 2)} | {len(arm)} | {gated} | "
            f"{_f(rate, pct=True) if rate is not None else 'n/a'} |")


def comparison_md(per, order, reference, iso, criterion=None):
    """Comparația decisivă a lotului 7: fiecare variantă consumată vs DCA-1H singur pe aceleași fold-uri OOS."""
    L = []
    w = L.append
    b = reference["bounds"]
    oos_days = (b[-1] - b[1]) / stats.DAY_MS
    rf, _ = stats.assign_folds(reference["trades"], b)
    ref_oos = [t for f in (1, 2, 3, 4) for t in rf[f]]
    ref_log = [x for x in reference["log"] if x["t"] >= b[1]]
    w(f"## Comparație decisivă vs {reference['id']} singur (aceleași fold-uri OOS)")
    w("")
    w(f"Referința = {reference['id']} cu regulile lotului 6 (fără poartă), simulată pe aceeași fereastră și aceleași "
      f"granițe de fold ({iso(b[1])[:10]} → {iso(b[-1])[:10]}, {oos_days:.0f} zile OOS). Nu e o variantă nouă: nu intră "
      "în contor, Holm sau verdict. Criteriu (scris înainte): " + (criterion or
      "îmbunătățire reală = expectancy peste referință fără prăbușirea ΣR/lună; doar media mai mare cu ΣR/lună mult "
      "mai mic = filtru care taie ocazii, nu edge adăugat."))
    w("")
    w("| set | n | expectancy R net | CI95 cluster-zi | ΣR total | R/lună | maxDD (R) | armări OOS | suprimate de poartă | rata suprimării |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    w(compare_row(f"{reference['id']} singur (referință)", ref_oos, ref_log, oos_days))
    for hid in order:
        p = per[hid]
        if p["consumed"]:
            w(compare_row(hid, p["oos"], p["sig_oos"], oos_days))
        else:
            w(f"| {hid} | — | SUB-POWERED ANTICIPAT: nicio cifră OOS calculată | — | — | — | — | — | — | — |")
    w("")
    w("Pe fold-uri (n / expectancy / ΣR):")
    w("")
    tested = [hid for hid in order if per[hid]["consumed"]]
    w("| fold | " + " | ".join([reference["id"]] + tested) + " |")
    w("|---|" + "---|" * (1 + len(tested)))
    for f in (1, 2, 3, 4):
        cells = []
        for ts in [rf[f]] + [per[hid]["folds"][f] for hid in tested]:
            m = sum(t["r_net"] for t in ts) / len(ts) if ts else None
            cells.append(f"{len(ts)} / {_f(m)} / {_f(sum(t['r_net'] for t in ts), 2)}")
        w(f"| {f} ({iso(b[f])[:10]} → {iso(b[f + 1])[:10]}) | " + " | ".join(cells) + " |")
    w("")
    if criterion and tested:
        # ambele condiții ale criteriului, explicit, agregat și pe fold-uri (R/lună = ΣR / lunile fold-ului)
        def cond(ts_v, ts_r, days):
            mv = sum(t["r_net"] for t in ts_v) / len(ts_v) if ts_v else None
            mr = sum(t["r_net"] for t in ts_r) / len(ts_r) if ts_r else None
            rv = sum(t["r_net"] for t in ts_v) / (days / MONTH_DAYS)
            rr = sum(t["r_net"] for t in ts_r) / (days / MONTH_DAYS)
            c1 = mv is not None and mr is not None and mv > mr
            c2 = rv >= rr
            return (f"{_f(mv)} vs {_f(mr)}: {'DA' if c1 else 'nu'} | {_f(rv, 2)} vs {_f(rr, 2)}: {'DA' if c2 else 'nu'} | "
                    f"{'DA' if c1 and c2 else 'nu'}")
        w("Condițiile criteriului (variantă vs referință): (1) expectancy peste referință; (2) R/lună nu sub referință; "
          "„mai bună” = ambele.")
        w("")
        w("| variantă | set | (1) expectancy > ref | (2) R/lună ≥ ref | ambele |")
        w("|---|---|---|---|---|")
        for hid in tested:
            w(f"| {hid} | OOS agregat | " + cond(per[hid]["oos"], ref_oos, oos_days) + " |")
            for f in (1, 2, 3, 4):
                w(f"| {hid} | fold {f} | " + cond(per[hid]["folds"][f], rf[f], (b[f + 1] - b[f]) / stats.DAY_MS) + " |")
        w("")
    return L


def build(results, mde, reg, fp, gaps, parity, access_log, iso, synthetic, m_lot=None, lot_label=1, order_ids=None,
          reference=None):
    hyps = {h["id"]: h for h in reg["hypotheses"]}
    order = order_ids or [h["id"] for h in H.HYPOTHESES if h["id"] in results]
    per, sig_files = {}, {}
    n_lot, n_cum = (m_lot or reg["n_lot"]), reg["counter_end"]
    for hid in order:
        r, m, h = results[hid], mde["hypotheses"][hid], hyps[hid]
        bounds = r["bounds"]
        sig_files[hid] = _log_rows(hid, r["log"], iso)
        p = {"h": h, "m": m, "consumed": r["consumed"], "bounds": bounds}
        if r["consumed"]:
            folds, cnt = stats.assign_folds(r["trades"], bounds)
            oos = [t for f in (1, 2, 3, 4) for t in folds[f]]
            s = stats.summarize(oos)
            dec = stats.decide(s, m["sd"], m["n_req"])
            p.update({"folds": folds, "cnt": cnt, "oos": oos, "s": s, "dec": dec,
                      "p": stats2.p_from_ci(_ci_dict(s)), "conc": concentration(oos),
                      "bonf_lo": stats2.ci_lower(_ci_dict(s), 0.05 / n_lot),
                      "sig_oos": [x for x in r["log"] if x["t"] >= bounds[1]]})
        per[hid] = p
    tested = {hid: p for hid, p in per.items() if p["consumed"]}
    holm_lot = stats2.holm({hid: p["p"] for hid, p in tested.items()}, 0.05, n_lot)
    holm_cum = stats2.holm({hid: p["p"] for hid, p in tested.items()}, 0.05, n_cum)
    for hid, p in tested.items():
        p["holm_lot"], p["holm_cum"] = holm_lot[hid], holm_cum[hid]
        neg = p["s"]["mean"] is not None and p["s"]["mean"] <= 0
        p["holm_txt"] = ("respins (efect NEGATIV)" if neg else "respins") if p["holm_lot"] else "nu"
        p["holm_txt_cum"] = ("respins (efect NEGATIV)" if neg else "respins") if p["holm_cum"] else "nu"
        std = p["dec"]["verdict"]
        if std == "ACCEPTAT":
            p["final"] = "CÂȘTIGĂTOR (lane exploratoriu)" if p["holm_lot"] else "ACCEPTAT STANDARD, PICĂ CORECȚIA DE MULTIPLICITATE"
        else:
            p["final"] = std
    for hid, p in per.items():
        if not p["consumed"]:
            p["final"] = "SUB-POWERED ANTICIPAT (OOS neconsumat)"
    cnt_final = Counter(p["final"] for p in per.values())
    winners = [hid for hid, p in per.items() if p["final"].startswith("CÂȘTIGĂTOR")]
    std_acc = [hid for hid, p in tested.items() if p["dec"]["verdict"] == "ACCEPTAT"]
    exp_fp_lot = 0.025 * len(tested)

    L = []
    w = L.append
    w(f"# SEARCH — lotul {lot_label} — raport" + (" (RULARE USCATĂ SINTETICĂ — NU ESTE UN REZULTAT)" if synthetic else ""))
    w("")
    w("## Rezumat")
    w("")
    n_struct = sum(1 for p in per.values() if p["m"]["structural_flag"])
    w(f"- **Variante încercate:** {n_lot} în lotul {lot_label}; contor cumulativ al programului **{n_cum}** (pornit de la {reg['counter_start']}).")
    w(f"- **Au trecut screening-ul MDE** (proiecție OOS ≥ {0.8:.1f}× n necesar → au consumat OOS): **{len(tested)} din {n_lot}**; "
      f"{n_lot - len(tested)} sub-powered anticipat, fără nicio cifră OOS calculată.")
    w(f"- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): {n_struct}.")
    w("- **Verdicte:** " + "; ".join(f"{k}: {v}" for k, v in sorted(cnt_final.items())) + ".")
    w(f"- **Acceptate la porțile standard** (înainte de multiplicitate): {len(std_acc)}"
      + (f" ({', '.join(std_acc)})" if std_acc else "") + f". **Câștigători după Holm–Bonferroni (m={n_lot}):** "
      + (f"**{len(winners)}** ({', '.join(winners)})" if winners else "**0**") + ".")
    w(f"- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): "
      f"{exp_fp_lot:.2f} la {len(tested)} ipoteze testate OOS; {0.025 * n_lot:.2f} la {n_lot} (lot); "
      f"{0.025 * n_cum:.2f} la {n_cum} (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.")
    if winners:
        w(f"- **Candidat pentru lane-ul exploratoriu v2 (sizing 0, jurnal forward, porți PB6-live):** {', '.join(winners)}. "
          "Rămâne o ipoteză: nicio cifră de aici nu justifică bani reali.")
    else:
        w("- **Candidat real pentru lane-ul exploratoriu: NU.** Nicio ipoteză nu a trecut porțile standard ȘI corecția de multiplicitate.")
    w("")
    w("## Metodă")
    w("")
    w(f"- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: "
      f"`{mde['registry_sha256'][:16]}…`. Perioada: sfârșit {iso(mde['end_ms']) if mde['end_ms'] else 'sintetic'} UTC.")
    w("- Comenzi: `python3 -m backtests.search.run --stage registry|mde|oos` (vezi `backtests/search/README.md`). Etapa `oos` refuză fără "
      "registru + MDE, verifică sha256 registru, amprentele datelor și reproducerea n de antrenare per ipoteză.")
    w("- Convenții: entry executabil, SL-first, funding taxat, costuri complete, walk-forward purged 5 blocuri, CI95 cluster-zi, porți PB2–PB6 "
      "+ Holm–Bonferroni (vezi registru).")
    w("- Date (sursă, nr. bare, goluri față de pasul nominal, per timeframe):")
    w("")
    w("| tf | simboluri | bare totale | surse | goluri (Σ) |\n|---|---|---|---|---|")
    for tf, d in fp.items():
        w(f"| {tf} | {len(d)} | {sum(x['n'] for x in d.values())} | {', '.join(sorted({x['src'] for x in d.values()}))} | "
          f"{sum(gaps[tf].values())} |")
    w("")
    if parity:
        med = sorted(p["median_bps"] for p in parity.values() if p["median_bps"] is not None)
        mx = max((p["max_bps"] for p in parity.values() if p["max_bps"] is not None), default=None)
        w(f"- Paritate spot–perp (30 zile, M15, close): mediana mediană {_f(med[len(med) // 2] if med else None, 2)} bps, maxim {_f(mx, 2)} bps "
          f"(`{len([p for p in parity.values() if p['n']])}` simboluri cu date MEXC).")
    w("- Acces la surse (403/451/erori), fapte verificate: " + (
        "; ".join(f"{k[0]} {k[1]} {k[2]}" for k in sorted({(a['host'], a['what'].split()[0], a['status']) for a in access_log}))
        if access_log else "niciun eveniment înregistrat") + ".")
    w("")
    w("## Screening MDE (blocul de antrenare; `SEARCH-mde.json`, comis înainte de OOS)")
    w("")
    w("n necesar = max(100, ((z₀,₉₇₅+z₀,₈₀)·σ/0,15)²). Consumă OOS dacă proiecția ≥ 0,8 × n necesar.")
    w("")
    w("| id | tf | model | n antrenare | σ (R) | n necesar | proiecție OOS | raport | cost_R median (măsurat) | structural | consumă OOS |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for hid in order:
        p = per[hid]
        m, h = p["m"], p["h"]
        w(f"| {hid} | {h['tf']} | {h['label'].split(' ')[0]} | {m['n_train']} | {_f(m['sd'], 2)} | {m['n_needed_for_verdict']} | "
          f"{m['projected_oos_n']:.0f} | {m['projection_ratio']:.2f}× | {_f(m['cost_r_true_median_train'], 2)} | "
          f"{'DA' if m['structural_flag'] else 'nu'} | {'DA' if m['consume_oos'] else 'nu'} |")
    w("")
    w("## Rezultate OOS (doar ipotezele care au consumat OOS)")
    w("")
    if tested:
        w("| id | tf | model | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) | MDE_R(n) | p (bilateral) | CI jos Bonferroni (α/"
          f"{n_lot}) | Holm m={n_lot} | Holm m={n_cum} | verdict standard | verdict final |")
        w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for hid, p in tested.items():
            s, d = p["s"], p["dec"]
            w(f"| {hid} | {p['h']['tf']} | {p['h']['label'].split(' ')[0]} | {s['n']} | {_f(s['mean'])} | [{_f(s['ci_lo'])}; {_f(s['ci_hi'])}] | "
              f"{_f(s['pf'], 2)} | {_f(s['win'], pct=True)} | {_f(s['max_dd'], 2)} | {_f(d['mde_r_at_n'])} | {p['p']:.4f} | "
              f"{_f(p['bonf_lo'])} | {p['holm_txt']} | {p['holm_txt_cum']} | "
              f"{d['verdict']} | **{p['final']}** |")
    else:
        w("Nicio ipoteză nu a consumat OOS.")
    w("")
    w("Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. "
      "Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).")
    w("")
    w("## Ipoteze fără OOS (sub-powered anticipat)")
    w("")
    w("Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.")
    w("")
    w("| id | nume | proiecție OOS | n necesar | raport | motiv principal |\n|---|---|---|---|---|---|")
    for hid in order:
        p = per[hid]
        if p["consumed"]:
            continue
        m = p["m"]
        why = "frecvență de semnal prea mică pentru +0,15R" if m["sd"] < 5 else "σ foarte mare"
        if m["structural_flag"]:
            why = "cost structural (cost_R median > 0,35) → majoritatea semnalelor suprimate de poartă"
        elif m["n_train"] == 0:
            why = "0 trade-uri în antrenare (semnale suprimate de porți / date insuficiente)"
        w(f"| {hid} | {p['h']['name']} | {m['projected_oos_n']:.0f} | {m['n_needed_for_verdict']} | {m['projection_ratio']:.2f}× | {why} |")
    w("")
    for hid, p in tested.items():
        s, d, h, m = p["s"], p["dec"], p["h"], p["m"]
        w(f"## Detaliu {hid} — {h['name']}" + (" [MAKER]" if h["cost_model"] == "maker" else ""))
        w("")
        w(f"Proiecție {m['projected_oos_n']:.0f} vs realizat {s['n']} (necesar {m['n_needed_for_verdict']}); purge {p['cnt']['purged']}, "
          f"embargo {p['cnt']['embargoed']}.")
        w("")
        w(HEAD.format("set"))
        w(_row("OOS agregat", s))
        for f in (1, 2, 3, 4):
            w(_row(f"fold {f} ({iso(p['bounds'][f])[:10]} → {iso(p['bounds'][f + 1])[:10]})", stats.summarize(p["folds"][f])))
        w("")
        c = p["conc"]
        share = (_f(c["share"], pct=True) if c["share"] is not None else f"n/a (ΣR={_f(c['sum'], 2)}≤0)")
        ex = Counter(t["exit_reason"] for t in p["oos"])
        hold = [t["hold_ms"] / 3_600_000 for t in p["oos"]]
        w(f"- Costuri medii/trade (R): brut {_f(s['gross_r'])}; fees −{_f(s['fee_r'])}; slippage −{_f(s['slip_r'])}; funding {_f(s['funding_r'])} "
          f"(+ = încasat); net {_f(s['mean'])}. Funding estimat (nu real) la {s['funding_est_n']} din {s['n']} trade-uri.")
        w(f"- Top-5 trade-uri = {share} din ΣR; expectancy fără top-5: {_f(c['mean_ex_top'])} R. Ieșiri: "
          + ", ".join(f"{k} {n}" for k, n in sorted(ex.items())) + f". Durata mediană de deținere: {_f(median(hold) if hold else None, 1)} h.")
        if h["cost_model"] == "maker":
            nofill = sum(1 for x in p["sig_oos"] if "no_fill" in x["reasons"])
            kinds = Counter(t["entry_kind"] for t in p["oos"])
            w(f"- Maker: semnale OOS fără fill {nofill}; fill-uri: " + ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) + ".")
        so = Counter(r.split(":")[0] if r.startswith("filter") else r for x in p["sig_oos"] for r in x["reasons"])
        w(f"- Semnale OOS: {len(p['sig_oos'])}, tranzacționate {sum(1 for x in p['sig_oos'] if x['traded'])}; suprimări: "
          + (", ".join(f"{k} {n}" for k, n in sorted(so.items())) or "—") + ".")
        w(f"- Per simbol (n / expectancy): " + ", ".join(
            f"{sym[:-4]} {len(ts)}/{_f(sum(t['r_net'] for t in ts) / len(ts), 2)}"
            for sym in H.SYMBOLS for ts in [[t for t in p["oos"] if t["sym"] == sym]] if ts) + ".")
        w("")
    if reference is not None:
        L.extend(comparison_md(per, order, reference, iso, criterion=reference.get("criterion")))
    w("## Multiplicitate")
    w("")
    w(f"- N lot = {n_lot}; N cumulativ = {n_cum}. Familia Holm = lotul ({n_lot}); ipotezele fără OOS au p = 1.")
    w(f"- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m={n_lot}) pentru ipotezele testate:")
    w("")
    w("| rang | id | p | prag Holm | respins |\n|---|---|---|---|---|")
    for k, (hid, p) in enumerate(sorted(tested.items(), key=lambda kv: kv[1]["p"]), start=1):
        w(f"| {k} | {hid} | {p['p']:.5f} | {0.05 / (n_lot - k + 1):.5f} | {p['holm_txt'].replace('respins', 'da') if p['holm_lot'] else 'nu'} |")
    w("")
    w(f"- Fals-pozitive așteptate fără corecție: {exp_fp_lot:.2f} (testate OOS), {0.025 * n_lot:.2f} (lot), {0.025 * n_cum:.2f} (cumulativ, dacă toate cele "
      f"{n_cum} ar fi fost testate OOS). Observat: {len(std_acc)} acceptate standard.")
    w("")
    w("## Verdict față de porți (scrise în registru înainte de rezultate)")
    w("")
    w("| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |")
    w("|---|---|---|---|---|---|---|")
    for hid in order:
        p = per[hid]
        if p["consumed"]:
            d = p["dec"]
            w(f"| {hid} | {'trece' if d['gate1'] else 'eșuează'} | {'trece' if d['gate2'] else 'eșuează'} | {'trece' if d['gate3'] else 'eșuează'} | "
              f"{'da' if p['s']['n'] >= p['m']['n_needed_for_verdict'] else 'nu'} | {p['holm_txt']} | {p['final']} |")
        else:
            w(f"| {hid} | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție {p['m']['projection_ratio']:.2f}×) | n/a | {p['final']} |")
    w("")
    w("## Limitări")
    w("")
    w("- Maker: fee 0,02% e o presupunere neverificată; simularea de fill e conservatoare (trecere strictă) dar nu modelează coada de ordine.")
    w("- Funding: istoric MEXC real doar de la 2025-06-21; înainte, estimare marcată (rata mediană a simbolului). Ipotezele funding folosesc fereastra de 17 luni.")
    w("- 1m: fereastră de 2 luni (puțină istorie) — chiar dacă ar trece, n ar fi mic; 5m: 12 luni.")
    w("- Prețuri: bare spot Binance, execuție pe perp MEXC — paritatea a fost măsurată pe 30 de zile (tabel mai sus), nu pe toată perioada.")
    w("- Cele 12 simboluri sunt puternic corelate: CI cluster-zi corectează corelația în aceeași zi, nu pe orizonturi mai lungi.")
    w("- Ora sesiunii NY e fixă în UTC (fără DST). VWAP-ul e ancorat la ziua UTC.")
    w("- Statistica a fost pe σ din antrenare; ipotezele cu σ mare (trend 1d) cer mii de trade-uri pentru +0,15R — neatingibil cu 12 simboluri în 36 de luni.")
    w("")
    notes_path = NOTES.replace("lot-1-notes.md", f"lot-{lot_label}-notes.md")
    if os.path.exists(notes_path) and not synthetic:
        w(open(notes_path).read().rstrip())
        w("")
    return "\n".join(L) + "\n", sig_files
