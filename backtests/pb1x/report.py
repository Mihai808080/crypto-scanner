"""Generează raportul PB1X (format docs/briefs/results/README.md)."""

from collections import Counter

from backtests.pb2 import stats
from backtests.pb3 import data as data_ref
from backtests.pb3.report import _f, _row

from . import sim

HEAD_SYM = ("| {} | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |\n"
            "|---|---|---|---|---|---|---|")
REPL = ("DOGEUSDT", "SOLUSDT")


def _dir(trades, d):
    return [t for t in trades if t["dir"] == d]


def _ci_txt(s):
    return f"[{_f(s['ci_lo'])}; {_f(s['ci_hi'])}]"


def _log_rows(v, r, iso):
    return [[v, x["sym"], iso(x["t"]), x["dir"], x["side"], x["kind"], x["level"], x["step"], x["stop"], x["tp2"],
             _f(x["sl_pct"], 5), x["grade"], x["funding_rate"], int(x["funding_missing"]), x["outcome"],
             int(x["traded"]), "+".join(x["reasons"]), x["exit_reason"] or "",
             _f(x["r_net"], 4) if x["r_net"] is not None else ""] for x in r["log"]]


def build(res, mde, bounds, dataset, parity, access_log, variants, synthetic, iso, total_variants, eval_start):
    L, logrows, per = [], [], {}
    w = L.append
    syms = list(dataset)
    for v, r in res.items():
        folds, cnt = stats.assign_folds(r["trades"], bounds)
        oos = [t for f in (1, 2, 3, 4) for t in folds[f]]
        per[v] = {"folds": folds, "cnt": cnt, "oos": oos, "sym": {}}
        for sym, m in mde["variants"][v].items():
            tr = [t for t in oos if t["sym"] == sym]
            s = stats.summarize(tr)
            per[v]["sym"][sym] = {"trades": tr, "s": s, "dec": stats.decide(s, m["sd"], m["n_req"]), "m": m,
                                  "folds": {f: [t for t in folds[f] if t["sym"] == sym] for f in (1, 2, 3, 4)}}
        logrows.extend(_log_rows(v, r, iso))
    main = per["main"]
    acc = [s for s in syms if main["sym"][s]["dec"]["verdict"] == "ACCEPTAT"]
    rej = [s for s in syms if main["sym"][s]["dec"]["verdict"] == "RESPINS"]
    sub = [s for s in syms if main["sym"][s]["dec"]["verdict"] == "SUB-POWERED"]
    allo = stats.summarize(main["oos"])

    def warn_dirs(sym):
        out = []
        for d, name in ((1, "long"), (-1, "short")):
            sd_ = stats.summarize(_dir(main["sym"][sym]["trades"], d))
            if sd_["n"] and sd_["ci_hi"] is not None and sd_["ci_hi"] < 0:
                out.append(f"{name}: CI95 integral sub zero {_ci_txt(sd_)} (n={sd_['n']})")
        return out

    w("# PB1X-backtest — rezultate" + (" (RULARE USCATĂ SINTETICĂ — NU ESTE UN REZULTAT)" if synthetic else ""))
    w("")
    w("## Rezumat")
    w("")
    w(f"**Simboluri ACCEPTATE (varianta principală, porțile §6): {', '.join(acc) if acc else 'niciunul'}.** "
      f"Respinse: {', '.join(rej) if rej else 'niciunul'}. Sub-powered: {', '.join(sub) if sub else 'niciunul'}. "
      f"Agregat descriptiv pe univers (OOS, toate cele 12): n={allo['n']}, expectancy {_f(allo['mean'])} R, CI95 "
      f"{_ci_txt(allo)}. Multiplicitate: 12 simboluri × α=0,05 ⇒ ~0,6 pozitive false așteptate; contor cumulativ de "
      f"variante: {total_variants}. Promovarea în live cere decizia lui Mihai; backtestul doar propune candidați.")
    w("")
    w("### Verdict per simbol (varianta principală) — long și short separat")
    w("")
    w("| simbol | verdict | n OOS | expectancy R | CI95 cluster-zi | poarta 1 | poarta 2 (>MDE_R) | poarta 3 (n≥100) | "
      "long: n / E[R] / CI95 | short: n / E[R] / CI95 |\n|---|---|---|---|---|---|---|---|---|---|")
    for sym in syms:
        p = main["sym"][sym]
        s, d = p["s"], p["dec"]
        lg = stats.summarize(_dir(p["trades"], 1))
        sh = stats.summarize(_dir(p["trades"], -1))
        w(f"| {sym} | **{d['verdict']}** | {s['n']} | {_f(s['mean'])} | {_ci_txt(s)} | "
          f"{'trece' if d['gate1'] else 'eșuează'} | {'trece' if d['gate2'] else 'eșuează'} (MDE_R={_f(d['mde_r_at_n'])}) | "
          f"{'trece' if d['gate3'] else 'eșuează'} | {lg['n']} / {_f(lg['mean'])} / {_ci_txt(lg)} | "
          f"{sh['n']} / {_f(sh['mean'])} / {_ci_txt(sh)} |")
    w("")
    for sym in acc:
        for msg in warn_dirs(sym):
            w(f"- **AVERTISMENT ({sym}, simbol acceptat):** {msg} — de luat în calcul la decizia de promovare.")
    w("")
    w("### Replicarea DOGE / SOL pe 36 de luni (varianta (b))")
    w("")
    w("Referința validării originale (12 luni M5, brief): DOGE +0,29R/trade, PF 1,81. Aici, același detector înghețat pe 36 de "
      "luni (OOS = ultimele ~29 de luni, 4 fold-uri), cu costuri complete.")
    w("")
    w(HEAD_SYM.format("set"))
    for sym in REPL:
        p = main["sym"][sym]
        w(_row(f"{sym} (agregat)", p["s"]))
        for d, name in ((1, "long"), (-1, "short")):
            w(_row(f"{sym} {name}", stats.summarize(_dir(p["trades"], d))))
    pooled = [t for sym in REPL for t in main["sym"][sym]["trades"]]
    w(_row("DOGE+SOL (grupat, descriptiv)", stats.summarize(pooled)))
    w("")
    w("Per fold (expectancy R net / n):")
    w("")
    w("| simbol | " + " | ".join(f"fold {f}" for f in (1, 2, 3, 4)) + " |\n|---|---|---|---|---|")
    for sym in REPL:
        cells = []
        for f in (1, 2, 3, 4):
            sf = stats.summarize(main["sym"][sym]["folds"][f])
            cells.append(f"{_f(sf['mean'])} / {sf['n']}")
        w(f"| {sym} | " + " | ".join(cells) + " |")
    w("")
    w("## Metodă")
    w("")
    w(f"- Simboluri (12, fixe): {', '.join(syms)}. Perioadă: {iso(bounds[0])} → {iso(bounds[-1])} UTC (36 luni) + 5 zile de "
      f"încălzire înainte (PDH/PDL, equal highs). Primele 30 de zile ({iso(bounds[0])[:10]} → {iso(eval_start)[:10]}) sunt "
      "folosite DOAR pentru pasul ROUND_STEP al celor 8 simboluri noi; semnale se evaluează de la "
      f"{iso(eval_start)[:10]} (interpretarea lui „doar date de încălzire”; evită orice folosire a datelor viitoare la un semnal).")
    w("- Detectorul: `sfp.detect_sfp` / `sfp.build_levels` / `sfp.opposite_pool` / `sfp.funding_grade` neschimbate; apelat pe "
      "`bars[i-700:i+1]` (adaptare de performanță, echivalentă cu seria completă — test în `tests/test_pb1x.py`). "
      "Parametrii: BUFFER 0,0005, TOL 0,0008, PIVOT_K 2, EQ_LOOKBACK 150, CVD_WIN 12, MIN_STOP_PCT 0,0015, "
      "FUNDING_PCTILE 0,80; ferestre 07:00–08:30 și 13:00–14:30 UTC. Rezolvare: `journal2.resolve_sfp_row` neschimbat.")
    w("- Sursa barelor, amprentă sha256 scurtă, funding și ROUND_STEP per simbol:")
    w("")
    w("| simbol | src M5 | bare M5 | amprentă | bare cu CVD proxy | settle-uri funding MEXC | primul settle | ROUND_STEP | sursă pas |\n"
      "|---|---|---|---|---|---|---|---|---|")
    for sym, d in dataset.items():
        first = iso(d["funding"][0]["settleTime"])[:10] if d["funding"] else "—"
        rs = mde["round_steps"][sym]
        w(f"| {sym} | {d['src5']} | {len(d['b5'])} | {data_ref.bars_hash(d['b5'])} | {d['cvd_proxy_bars']} | "
          f"{len(d['funding'])} | {first} | {rs['step']:g} | {rs['source']} |")
    w("")
    w("- Comandă: `python3 -m backtests.pb1x.run --stage mde` apoi `--stage oos` (vezi `backtests/pb1x/README.md`). "
      "`PB1X-mde.json` (inclusiv pașii ROUND_STEP) a fost comis înaintea acestui raport.")
    w("- Costuri: fee 0,05%/leg + slippage 0,02%/leg (2 leg-uri efective); funding −dir·Σrate/slPct pe settle-uri în "
      "(fill, ieșire], real MEXC unde istoricul acoperă intrarea, altfel estimare marcată (`funding_est`, rata mediană "
      "a simbolului din istoricul disponibil).")
    w("- Gradare funding: `sfp.funding_grade` pe ultimele 91 de settle-uri REALE cu t ≤ închiderea barei de semnal (cauzal). "
      "Cu <91 settle-uri anterioare (inclusiv tot intervalul dinaintea istoricului MEXC) gradul e B și semnalul e marcat "
      "`funding_missing` — deci gradul A e posibil doar în partea târzie a perioadei (vezi tabelul grad A vs B). "
      "Varianta principală tranzacționează toate gradele.")
    w("- Interpretări de implementare (brief tace): poziție unică per simbol (semnal în timpul unui ordin/trade deschis → "
      "`position_open`); trade-uri nerezolvate la sfârșitul datelor excluse (`unresolved_end`); detalii în `backtests/pb1x/sim.py`.")
    w(f"- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (σ + proiecție), 4 fold-uri OOS; atribuire după "
      f"fill, purge dacă ieșirea trece o graniță, embargo 1 zi. Excluse (main): {main['cnt']['purged']} purge, "
      f"{main['cnt']['embargoed']} embargo. Etapa `mde` a rulat pe seria TĂIATĂ la granița antrenare/OOS.")
    w("")
    w("## MDE și proiecție de eșantion per simbol (înghețate în `PB1X-mde.json`, înainte de cifrele OOS)")
    w("")
    w("n = ((z₀,₉₇₅ + z₀,₈₀)·σ/0,15)²; proiecție = rata de trade-uri/zi din antrenare × zilele OOS "
      f"({mde['oos_days']:.0f}); antrenare = {mde['train_days']:.0f} zile. Reguli de verdict (scrise înainte de rezultate): "
      "SUB-POWERED dacă n_OOS < max(100, n necesar); altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI "
      "expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.")
    w("")
    w("| simbol | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar verdict | proiecție OOS | proiecția trece? | realizat OOS |\n"
      "|---|---|---|---|---|---|---|---|---|")
    for sym in syms:
        m = mde["variants"]["main"][sym]
        w(f"| {sym} | {m['n_train']} | {_f(m['sd'], 3)} | {m['sd_source']} | {m['n_req']} | {m['n_needed_for_verdict']} | "
          f"{m['projected_oos_n']:.1f} | {'da' if m['projection_passes'] else 'NU (sub-powered așteptat)'} | "
          f"{main['sym'][sym]['s']['n']} |")
    w("")
    w("## Cifre OOS")
    w("")
    w("### Per simbol, agregat (varianta principală)")
    w("")
    w(HEAD_SYM.format("simbol"))
    for sym in syms:
        w(_row(sym, main["sym"][sym]["s"]))
    w(_row("UNIVERS (descriptiv)", allo))
    w("")
    w("### Per simbol × direcție")
    w("")
    w(HEAD_SYM.format("simbol / direcție"))
    for sym in syms:
        for d, name in ((1, "long"), (-1, "short")):
            w(_row(f"{sym} {name}", stats.summarize(_dir(main["sym"][sym]["trades"], d))))
    for d, name in ((1, "long"), (-1, "short")):
        w(_row(f"UNIVERS {name} (descriptiv)", stats.summarize(_dir(main["oos"], d))))
    w("")
    w("### Per fold (expectancy R net / n, varianta principală)")
    w("")
    w("| simbol | " + " | ".join(f"fold {f} ({iso(bounds[f])[:7]})" for f in (1, 2, 3, 4)) + " |\n|---|---|---|---|---|")
    for sym in syms:
        cells = []
        for f in (1, 2, 3, 4):
            sf = stats.summarize(main["sym"][sym]["folds"][f])
            cells.append(f"{_f(sf['mean'])} / {sf['n']}")
        w(f"| {sym} | " + " | ".join(cells) + " |")
    w("")
    w("### Grad A vs B (descriptiv, OOS, varianta principală)")
    w("")
    w(HEAD_SYM.format("set"))
    for g in ("A", "B"):
        w(_row(f"UNIVERS grad {g}", stats.summarize([t for t in main["oos"] if t["grade"] == g])))
    for sym in syms:
        for g in ("A", "B"):
            tr = [t for t in main["sym"][sym]["trades"] if t["grade"] == g]
            if tr:
                w(_row(f"{sym} grad {g}", stats.summarize(tr)))
    w("")
    w(f"### Variante (fiecare separat; variante PB1X: {len(variants)}, total proiect: {total_variants})")
    w("")
    w("**(a) doar grad A** — per simbol:")
    w("")
    w(HEAD_SYM.format("simbol"))
    for sym in syms:
        w(_row(sym, per["a_gradeA"]["sym"][sym]["s"]))
    w(_row("UNIVERS grad A (descriptiv)", stats.summarize(per["a_gradeA"]["oos"])))
    w("")
    w("| simbol | verdict (a) | n | MDE_R(n) | proiecție vs realizat |\n|---|---|---|---|---|")
    for sym in syms:
        p = per["a_gradeA"]["sym"][sym]
        w(f"| {sym} | {p['dec']['verdict']} | {p['s']['n']} | {_f(p['dec']['mde_r_at_n'])} | "
          f"{p['m']['projected_oos_n']:.1f} vs {p['s']['n']} |")
    w("")
    w("**(b) doar DOGE+SOL** = varianta principală restrânsă la cele două simboluri (vezi secțiunea de replicare; "
      "cifrele per simbol sunt identice cu cele din varianta principală, simulate separat și verificate).")
    w("")
    w(HEAD_SYM.format("simbol (b)"))
    for sym in REPL:
        w(_row(sym, per["b_doge_sol"]["sym"][sym]["s"]))
    w("")
    w("## Costuri (OOS, varianta principală, medie per trade în R)")
    w("")
    w("| simbol | n | R brut | fees | slippage | funding (+ = încasat) | R net | trade-uri cu funding estimat |\n|---|---|---|---|---|---|---|---|")
    for sym in syms + ["UNIVERS"]:
        s = allo if sym == "UNIVERS" else main["sym"][sym]["s"]
        w(f"| {sym} | {s['n']} | {_f(s['gross_r'])} | −{_f(s['fee_r'])} | −{_f(s['slip_r'])} | {_f(s['funding_r'])} | "
          f"{_f(s['mean'])} | {s['funding_est_n']} |")
    w("")
    w("## Suprimări, rata de fill și jurnal de semnale (OOS, jurnal orb complet)")
    w("")
    w("Jurnalul complet (antrenare + OOS, fiecare semnal cu fill/no_fill/suprimat + motiv, direcție, grad, nivel, round_step) e în "
      "`PB1X-signal-log.csv`; tabelul numără semnalele OOS ale variantei principale. Rata de fill = filled / (filled + no_fill).")
    w("")
    w("| simbol | semnale | long | short | " + " | ".join(sim.REASONS) + " | no_fill | filled | rata de fill |\n|---|---|---|---|"
      + "---|" * (len(sim.REASONS) + 3))
    for sym in syms + ["UNIVERS"]:
        rows = [x for x in res["main"]["log"] if x["t"] >= bounds[1] and (sym == "UNIVERS" or x["sym"] == sym)]
        cnt = Counter(r for x in rows for r in x["reasons"])
        nf = sum(1 for x in rows if x["outcome"] == "no_fill")
        fl = sum(1 for x in rows if x["outcome"] == "filled")
        w(f"| {sym} | {len(rows)} | {sum(1 for x in rows if x['dir'] == 1)} | {sum(1 for x in rows if x['dir'] == -1)} | "
          + " | ".join(str(cnt.get(r, 0)) for r in sim.REASONS)
          + f" | {nf} | {fl} | {_f(fl / (fl + nf) if fl + nf else None, pct=True)} |")
    w("")
    ex = Counter(t["exit_reason"] for t in main["oos"])
    w("Ieșiri OOS (UNIVERS): " + ", ".join(f"{k} {n}" for k, n in sorted(ex.items())) + ".")
    w("")
    w("## Paritate spot–perp (ultimele 30 de zile, M15, close, bps)")
    w("")
    if parity:
        w("| simbol | n | mediană | p95 | max |\n|---|---|---|---|---|")
        for sym, p in parity.items():
            w(f"| {sym} | {p['n']} | {_f(p['median_bps'], 2)} | {_f(p['p95_bps'], 2)} | {_f(p['max_bps'], 2)} |")
    else:
        w("(indisponibilă în rularea sintetică)")
    w("")
    w("## Accese de rețea problematice (fapte verificate)")
    w("")
    if access_log:
        c = Counter((a["host"], a["status"], a["note"]) for a in access_log)
        for (h, st, note), n in c.most_common():
            w(f"- {h}: status {st} ×{n}" + (f" — {note}" if note else ""))
    else:
        w("- Niciun 403/451/eroare de rețea înregistrat în această rulare.")
    w("")
    w("## Limitări")
    w("")
    w("- **Fapt:** barele sunt spot (mirror Binance), execuția presupusă pe perp MEXC; paritatea e măsurată doar pe ultimele 30 de zile.")
    w("- **Fapt:** istoricul de funding MEXC e scurt față de 36 de luni (vezi tabelul): înainte de primul settle funding-ul e "
      "ESTIMAT (marcat) și gradul e B (`funding_missing`). Deci comparația grad A vs B și varianta (a) se bazează doar pe "
      "partea târzie a perioadei, iar costul de funding din partea timpurie e o estimare.")
    w("- **Presupunere:** fill-ul limit se consideră executat dacă prețul atinge nivelul (fără prioritate în coadă/fill parțial) — "
      "optimist pentru un limit atins exact; slippage 0,02%/leg fix pentru toate simbolurile (ARB/NEAR/DOT pot avea mai mult).")
    w("- **Presupunere:** worst-case intrabar pe bara de fill (SL bate TP) și ieșire exactă la nivelul stopului (fără gap-uri).")
    w("- Simbolurile se însumează fără model de portofoliu; clusterele pe zi acoperă doar parțial corelația dintre simboluri "
      "(sweep-uri simultane pe altcoins corelate cu BTC).")
    w("- Pași ROUND_STEP noi derivați mecanic (regulă pre-înregistrată); sensibilitatea la alt pas nu e testată (ar fi retunare).")
    w("- Modulele `sfp.py`/`journal2.py` și codul PB2–PB6 au fost reutilizate fără modificări de comportament.")
    if synthetic:
        w("- **Date sintetice:** cifrele de mai sus NU spun nimic despre piață; demonstrează doar că entrypoint-ul rulează.")
    w("")
    w("## Verdict față de porți (varianta principală, per simbol)")
    w("")
    w("| simbol | 1. E>0 și CI95 jos>0 | 2. efect > MDE_R(n) | 3. n ≥ 100 | verdict |\n|---|---|---|---|---|")
    for sym in syms:
        d, s = main["sym"][sym]["dec"], main["sym"][sym]["s"]
        w(f"| {sym} | {'TRECUT' if d['gate1'] else 'EȘUAT'} (E={_f(s['mean'])}, CI jos {_f(s['ci_lo'])}) | "
          f"{'TRECUT' if d['gate2'] else 'EȘUAT'} (MDE_R={_f(d['mde_r_at_n'])}) | "
          f"{'TRECUT' if d['gate3'] else 'EȘUAT'} (n={s['n']}) | **{d['verdict']}** |")
    w("")
    w(f"**Candidați pentru universul live PB1 (propunere, decizia aparține lui Mihai): {', '.join(acc) if acc else 'niciunul'}.**")
    w("")
    return "\n".join(L) + "\n", logrows
