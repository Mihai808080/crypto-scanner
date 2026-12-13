"""Generează raportul PB6 (format docs/briefs/results/README.md)."""

from collections import Counter
from statistics import median

from backtests.pb2 import stats
from backtests.pb3 import data as data_ref
from backtests.pb3.report import HEAD, _f, _row

from . import sim

DAY = 86_400_000


def concentration(trades, k=5):
    """Ponderea top-k trade-uri (după R net) în ΣR; None dacă ΣR <= 0 (raportul nu are sens).
    Întoarce {sum, top, share, mean_ex_top} — `mean_ex_top` = expectancy fără top-k."""
    rs = sorted((t["r_net"] for t in trades), reverse=True)
    tot, top = sum(rs), sum(rs[:k])
    rest = rs[k:]
    return {"sum": tot, "top": top, "share": (top / tot) if tot > 0 else None,
            "mean_ex_top": (sum(rest) / len(rest)) if rest else None, "k": min(k, len(rs))}


def _log_rows(v, r, iso):
    rows = []
    for x in r["log"]:
        rows.append([v, x["sym"], iso(x["t"]), x["dir"], x["side"], x["close"], x["ch_hi"], x["ch_lo"],
                     _f(x["ema"], 6), _f(x["atr"], 6), int(x["ema_ok"]), x["entry"], x["stop"],
                     _f(x["sl_pct"], 5), _f(x["cost_r"], 3), int(x["traded"]), "+".join(x["reasons"]),
                     x["exit_reason"] or "", _f(x["r_net"], 4) if x["r_net"] is not None else ""])
    return rows


def _tbl_trades(w, trades, iso):
    w("| simbol | dir | intrare (UTC) | R net | ieșire | zile deținere |\n|---|---|---|---|---|---|")
    for t in trades:
        w(f"| {t['sym']} | {'long' if t['dir'] == 1 else 'short'} | {iso(t['entry_ts'])} | {_f(t['r_net'], 2)} | "
          f"{t['exit_reason']} | {t['hold_ms'] / DAY:.1f} |")


def build(res, mde, bounds, dataset, parity, access_log, variants, synthetic, iso, total_variants):
    L, logrows, per = [], [], {}
    w = L.append
    for v, r in res.items():
        folds, cnt = stats.assign_folds(r["trades"], bounds)
        oos = [t for f in (1, 2, 3, 4) for t in folds[f]]
        sd, n_req = mde["variants"][v]["sd"], mde["variants"][v]["n_req"]
        s = stats.summarize(oos)
        per[v] = {"folds": folds, "cnt": cnt, "oos": oos, "s": s, "dec": stats.decide(s, sd, n_req),
                  "sd": sd, "n_req": n_req, "conc": concentration(oos)}
        logrows.extend(_log_rows(v, r, iso))
    main = per["main"]
    s, dec, pm, conc = main["s"], main["dec"], mde["variants"]["main"], main["conc"]
    share_txt = (f"{_f(conc['share'], pct=True)} din ΣR ({_f(conc['top'], 2)}R din {_f(conc['sum'], 2)}R)"
                 if conc["share"] is not None else
                 f"nedefinită (ΣR={_f(conc['sum'], 2)}R ≤ 0; top-5 = {_f(conc['top'], 2)}R)")

    w("# PB6-backtest — rezultate" + (" (RULARE USCATĂ SINTETICĂ — NU ESTE UN REZULTAT)" if synthetic else ""))
    w("")
    w("## Rezumat")
    w("")
    w(f"**Verdict varianta principală: {dec['verdict']}.** Proiecția din etapa MDE (înghețată înainte de OOS): "
      f"{pm['projected_oos_n']:.1f} trade-uri OOS așteptate vs {pm['n_needed_for_verdict']} necesare. "
      f"Rezultat OOS agregat: n={s['n']} trade-uri, expectancy net {_f(s['mean'])} R, CI95 cluster-robust pe zi "
      f"[{_f(s['ci_lo'])}; {_f(s['ci_hi'])}] ({s['clusters']} zile-clustere). MDE: {main['n_req']} trade-uri pentru "
      f"+0,15R (σ={_f(main['sd'], 2)}R); la n={s['n']} efectul minim detectabil e {_f(dec['mde_r_at_n'])} R. "
      f"Ponderea top-5 trade-uri în rezultat: {share_txt}. "
      f"Variante încercate în proiect: {total_variants} (PB2–PB5: câte 3; PB6: {len(variants)}); verdictul oficial "
      f"e al variantei principale, rafinările (a)/(b) sunt raportate separat.")
    w("")
    w("## Metodă")
    w("")
    w(f"- Simboluri (12, fixe): {', '.join(dataset)}. Perioadă evaluată: {iso(bounds[0])} → {iso(bounds[-1])} UTC "
      f"(36 luni) + 100 de zile de încălzire înainte (≈600 bare 4h; brief cere ≥220; nefolosite pentru semnale).")
    w("- Sursa barelor (`src`), amprentă sha256 scurtă și acoperirea funding-ului per simbol:")
    w("")
    w("| simbol | src 4h | bare 4h | amprentă 4h | settle-uri funding MEXC | primul settle |\n|---|---|---|---|---|---|")
    for sym, d in dataset.items():
        first = iso(d["funding"][0]["settleTime"])[:10] if d["funding"] else "—"
        w(f"| {sym} | {d['src4']} | {len(d['b4'])} | {data_ref.bars_hash(d['b4'])} | {len(d['funding'])} | {first} |")
    w("")
    w("- Comandă: `python3 -m backtests.pb6.run --stage mde` apoi `--stage oos` (vezi `backtests/pb6/README.md`).")
    w("- Reguli: brief §3 integral; interpretările alese sunt în docstring-urile `backtests/pb6/signals.py` și "
      "`backtests/pb6/sim.py`. Parametri înghețați: canal intrare 20 / ieșire 10 (pe high/low ale barelor închise "
      "i−N…i−1), EMA200 4h cauzală pe close, stop 2×ATR(14,4h) de la entry, stop minim 0,15%, fără TP/time-stop, "
      "poartă cost 0,25R. Entry = open bara i+1; stop intrabar câștigă; ieșire pe canal = open bara următoare.")
    w("- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix (2 leg-uri), funding −dir·Σrate/slPct pe settle-uri în "
      "(entryTs, exitTs] (real MEXC unde istoricul acoperă intrarea, altfel estimare `journal2._funding_r` cu "
      "rata mediană a simbolului — marcată). exitTs la ieșire pe stop = închiderea barei (limită superioară).")
    w(f"- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ și proiecția de frecvență, nimic "
      f"retunat), blocurile 2–5 = 4 fold-uri OOS. Atribuire după entry, purge dacă exit-ul trece o graniță, embargo "
      f"1 zi. Excluse (varianta principală): {main['cnt']['purged']} purge, {main['cnt']['embargoed']} embargo — "
      f"deținerile lungi fac purge-ul netrivial; trade-urile purge-uite nu intră în nicio cifră.")
    w("- Etapa `mde` a rulat pe seria TĂIATĂ la granița antrenare/OOS (nicio bară OOS vizibilă); `PB6-mde.json` e "
      "comis înainte de raportul OOS.")
    w("")
    w("## MDE și proiecție de eșantion (înghețate în `PB6-mde.json`, înainte de cifrele OOS)")
    w("")
    w("n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Proiecție = rata de trade-uri/zi din "
      f"antrenare (toate simbolurile) × zilele OOS ({mde['oos_days']:.0f}); antrenare = {mde['train_days']:.0f} zile. "
      "Proiecția nu scade purge/embargo.")
    w("")
    w("| variantă | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar pt. verdict (max cu 100) | rată/zi | proiecție OOS | proiecția trece? |\n|---|---|---|---|---|---|---|---|---|")
    for v, m in mde["variants"].items():
        w(f"| {v} | {m['n_train']} | {_f(m['sd'], 3)} | {m['sd_source']} | {m['n_req']} | {m['n_needed_for_verdict']} | "
          f"{_f(m['train_rate_per_day'], 4)} | {m['projected_oos_n']:.1f} | {'da' if m['projection_passes'] else 'NU (sub-powered așteptat)'} |")
    w("")
    w(f"Proiecție vs realizat (varianta principală): {pm['projected_oos_n']:.1f} proiectate vs {s['n']} realizate "
      f"(n necesar {pm['n_needed_for_verdict']}).")
    w("")
    w("Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, n necesar); altfel "
      "ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.")
    w("")
    w("## Cifre OOS")
    w("")
    w("### Varianta principală — agregat și per fold")
    w("")
    w(HEAD.format("set"))
    w(_row("OOS agregat", s))
    for f in (1, 2, 3, 4):
        w(_row(f"fold {f} ({iso(bounds[f])[:10]} → {iso(bounds[f + 1])[:10]})", stats.summarize(main["folds"][f])))
    w("")
    w("### Per simbol (OOS agregat, varianta principală)")
    w("")
    w(HEAD.format("simbol"))
    for sym in dataset:
        w(_row(sym, stats.summarize([t for t in main["oos"] if t["sym"] == sym])))
    w("")
    w(f"### Variante (fiecare separat; variante PB6: {len(variants)}, total proiect: {total_variants})")
    w("")
    w(HEAD.format("variantă"))
    for v, cfg in variants.items():
        w(_row(f"{v}: {cfg['desc']}", per[v]["s"]))
    w("")
    w("| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) | proiecție vs n OOS | top-5 în ΣR |\n|---|---|---|---|---|---|---|---|")
    for v in variants:
        d, c = per[v]["dec"], per[v]["conc"]
        w(f"| {v} | {d['verdict']} | {'trece' if d['gate1'] else 'eșuează'} | {'trece' if d['gate2'] else 'eșuează'} | "
          f"{'trece' if d['gate3'] else 'eșuează'} | {_f(d['mde_r_at_n'])} | "
          f"{mde['variants'][v]['projected_oos_n']:.1f} vs {per[v]['s']['n']} | "
          f"{_f(c['share'], pct=True) if c['share'] is not None else 'n/a (ΣR≤0)'} |")
    w("")
    w("## Distribuția R și concentrarea (OOS, varianta principală)")
    w("")
    w("Trend-following trăiește din coada dreaptă; aici se vede explicit cât din rezultat vine din câteva trade-uri.")
    w("")
    w(f"- **Ponderea top-5 trade-uri în ΣR: {share_txt}.**")
    w(f"- Expectancy fără top-5: {_f(conc['mean_ex_top'])} R (pe {max(s['n'] - conc['k'], 0)} trade-uri); "
      f"cu top-5: {_f(s['mean'])} R.")
    srt = sorted(main["oos"], key=lambda t: t["r_net"])
    top5 = srt[::-1][:5]
    w(f"- Top-5 trade-uri: {len({t['entry_ts'] // DAY for t in top5})} zile calendaristice de intrare distincte, "
      f"{len({t['sym'] for t in top5})} simboluri distincte; intrările se întind pe "
      f"{(max(t['entry_ts'] for t in top5) - min(t['entry_ts'] for t in top5)) / DAY:.0f} zile "
      "(trade-urile din aceeași mișcare de piață nu sunt independente).")
    w("")
    w("Cele mai bune 5 trade-uri:")
    w("")
    _tbl_trades(w, srt[::-1][:5], iso)
    w("")
    w("Cele mai proaste 5 trade-uri:")
    w("")
    _tbl_trades(w, srt[:5], iso)
    w("")
    hold = [t["hold_ms"] / DAY for t in main["oos"]]
    ex = Counter(t["exit_reason"] for t in main["oos"])
    w(f"- Durata mediană de deținere: {_f(median(hold) if hold else None, 2)} zile; "
      f"ieșiri: " + ", ".join(f"{k} {n}" for k, n in sorted(ex.items())) + ".")
    pe = [t for t in main["oos"] if t["period_end"]]
    w(f"- Poziții închise artificial la sfârșitul perioadei (`period_end`, incluse în metrici): {len(pe)}"
      + (f" (R net total {_f(sum(t['r_net'] for t in pe), 2)})." if pe else "."))
    w("")
    w("## Costuri (OOS, varianta principală, medie per trade în R)")
    w("")
    w(f"- R brut: {_f(s['gross_r'])}; fees: −{_f(s['fee_r'])}; slippage: −{_f(s['slip_r'])}; "
      f"funding: {_f(s['funding_r'])} (semn + = încasat); R net: {_f(s['mean'])}.")
    w(f"- Trade-uri OOS cu funding ESTIMAT (nu real): {s['funding_est_n']} din {s['n']}.")
    w("")
    w("## Suprimări și jurnal de semnale (OOS, jurnal orb complet)")
    w("")
    w("Un rând de jurnal poate avea mai multe motive de suprimare. Jurnalul complet (doar perioada evaluată, "
      "antrenare + OOS; încălzirea nu se loghează) e în `PB6-signal-log.csv`; tabelul de mai jos numără doar semnalele OOS.")
    w("")
    w("| variantă | semnale OOS | tranzacționate | " + " | ".join(sim.REASONS) + " |\n|---|---|---|" + "---|" * len(sim.REASONS))
    for v in variants:
        rows = [x for x in res[v]["log"] if x["t"] >= bounds[1]]
        cnt = Counter(r for x in rows for r in x["reasons"])
        w(f"| {v} | {len(rows)} | {sum(1 for x in rows if x['traded'])} | "
          + " | ".join(str(cnt.get(r, 0)) for r in sim.REASONS) + " |")
    w("")
    w("Notă: semnalele din zona de embargo/purge apar aici (jurnal complet), dar trade-urile lor nu intră în metrici.")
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
    w("- **Fapt:** barele vin din spot (mirror Binance), execuția presupusă pe perp MEXC; paritatea de mai sus e "
      "măsurată doar pe ultimele 30 de zile — pe restul perioadei e presupunere.")
    w("- **Fapt:** istoricul de funding MEXC e limitat (vezi tabelul); înainte de primul settle funding-ul e "
      "ESTIMAT cu rata mediană a simbolului (numărul de trade-uri cu estimare e raportat mai sus). La dețineri de "
      "zile–săptămâni, funding-ul e costul care contează la PB6.")
    w("- **Presupunere:** slippage 0,02%/leg fix pentru toate simbolurile; un breakout 4h pe altcoins ilichide "
      "(ARB, NEAR, DOT) poate avea slippage mai mare. Ieșirea pe stop se presupune executată exact la nivelul stopului "
      "(fără gap-uri/slippage suplimentar).")
    w("- Poarta de cost folosește formula `features.cost_r(2·slip, fee, sl_pct)` (convenția PB3–PB5), care diferă puțin "
      "de costul efectiv din R net (fee 2 leg-uri + slippage 2 leg-uri); la stopuri 2×ATR pe 4h poarta nu are efect practic.")
    w("- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu (trendurile pe "
      "altcoins sunt puternic corelate cu BTC; clusterele pe zi acoperă doar parțial corelația, iar deținerile "
      "lungi suprapuse între simboluri nu sunt independente).")
    w("- Cu dețineri lungi, purge-ul la graniță elimină trade-uri (vezi numărul); eșantionul efectiv e mai mic decât "
      "numărul de semnale tranzacționabile.")
    w("- Interpretări de implementare (nu ale brief-ului): canale pe high/low; verificarea ieșirii pe canal și pe bara de "
      "intrare; semnalul din bara de ieșire pe canal e `position_open`; exitTs la stop = sfârșitul barei.")
    w("- Modulele v2 și codul PB2–PB5 au fost reutilizate fără modificări de comportament.")
    if synthetic:
        w("- **Date sintetice:** cifrele de mai sus NU spun nimic despre piață; demonstrează doar că entrypoint-ul rulează.")
    w("")
    w("## Verdict față de porți (varianta principală)")
    w("")
    w(f"1. expectancy>0 și CI95 cluster-zi jos>0: **{'TRECUT' if dec['gate1'] else 'EȘUAT'}** "
      f"(media {_f(s['mean'])}, CI jos {_f(s['ci_lo'])})")
    w(f"2. efect observat > MDE: **{'TRECUT' if dec['gate2'] else 'EȘUAT'}** "
      f"(MDE_R la n={s['n']}: {_f(dec['mde_r_at_n'])}; n necesar pentru +0,15R: {main['n_req']})")
    w(f"3. n ≥ 100 trade-uri OOS: **{'TRECUT' if dec['gate3'] else 'EȘUAT'}** (n={s['n']})")
    w("")
    w(f"**Verdict final: {dec['verdict']}.**")
    w("")
    if s["ci_hi"] is not None and s["ci_hi"] < 0:
        w("**Observație (nu modifică verdictul, scrisă pe regula pre-înregistrată):** CI95 al expectancy-ului OOS "
          f"e în întregime sub zero ([{_f(s['ci_lo'])}; {_f(s['ci_hi'])}]) — datele resping o expectancy pozitivă, nu "
          "doar nu o confirmă. Verdictul formal rămâne cel de mai sus.")
        w("")
    return "\n".join(L) + "\n", logrows
