"""Generează raportul PB4 (format docs/briefs/results/README.md)."""

from collections import Counter

from backtests.pb2 import stats
from backtests.pb3.report import HEAD, _f, _row

from backtests.pb3 import data as data_ref

from . import sim


def _log_rows(v, r, iso):
    rows = []
    for x in r["log"]:
        rows.append([v, "breakout", x["sym"], iso(x["t"]), x["dir"], x["side"], x["hi"], x["lo"], x["mid"],
                     _f(x["adx4"], 2), _f(x["pct4"], 1), _f(x["vol_ratio"], 2), _f(x["cvd_delta"], 2),
                     x["entry"], x["stop"], _f(x["sl_pct"], 5), _f(x["cost_r"], 3), int(x["traded"]),
                     "+".join(x["reasons"])])
    for e in r["episodes"]:
        fired = e["fired"]
        rows.append([v, "episod", e["sym"], iso(e["t_start"]), "", "", "", "", "", "", "", "", "", "", "", "", "", 0,
                     ("cu_breakout" if fired else ("fara_breakout" if e["t_end"] else "deschis_la_final"))
                     + (f"; reset {iso(e['t_end'])}" if e["t_end"] else "")])
    return rows


def build(res, mde, bounds, dataset, parity, access_log, variants, synthetic, iso, total_variants):
    L, logrows, per = [], [], {}
    w = L.append
    for v, r in res.items():
        folds, cnt = stats.assign_folds(r["trades"], bounds)
        oos = [t for f in (1, 2, 3, 4) for t in folds[f]]
        sd, n_req = mde["variants"][v]["sd"], mde["variants"][v]["n_req"]
        s = stats.summarize(oos)
        per[v] = {"folds": folds, "cnt": cnt, "oos": oos, "s": s, "dec": stats.decide(s, sd, n_req),
                  "sd": sd, "n_req": n_req}
        logrows.extend(_log_rows(v, r, iso))
    main = per["main"]
    s, dec, pm = main["s"], main["dec"], mde["variants"]["main"]

    w("# PB4-backtest — rezultate" + (" (RULARE USCATĂ SINTETICĂ — NU ESTE UN REZULTAT)" if synthetic else ""))
    w("")
    w("## Rezumat")
    w("")
    w(f"**Verdict varianta principală: {dec['verdict']}.** Proiecția din etapa MDE (înghețată înainte de OOS): "
      f"{pm['projected_oos_n']:.1f} trade-uri OOS așteptate vs {pm['n_needed_for_verdict']} necesare. "
      f"Rezultat OOS agregat: n={s['n']} trade-uri, expectancy net {_f(s['mean'])} R, CI95 cluster-robust pe zi "
      f"[{_f(s['ci_lo'])}; {_f(s['ci_hi'])}] ({s['clusters']} zile-clustere). MDE: {main['n_req']} trade-uri pentru "
      f"+0,15R (σ={_f(main['sd'], 2)}R); la n={s['n']} efectul minim detectabil e {_f(dec['mde_r_at_n'])} R. "
      f"Variante încercate în proiect: {total_variants} (PB2: 3; PB3: 3; PB4: {len(variants)}); verdictul oficial "
      f"e al variantei principale, rafinările (a)/(b) sunt raportate separat.")
    w("")
    w("## Metodă")
    w("")
    w(f"- Simboluri (12, fixe): {', '.join(dataset)}. Perioadă evaluată: {iso(bounds[0])} → {iso(bounds[-1])} UTC "
      f"(36 luni) + 75 zile de încălzire înainte (nefolosite pentru semnale).")
    w("- Sursa barelor (`src`), amprente sha256 scurte și acoperirea funding-ului per simbol:")
    w("")
    w("| simbol | src M15 | src 4h | bare M15 | amprentă M15 | amprentă 4h | settle-uri funding MEXC |\n|---|---|---|---|---|---|---|")
    for sym, d in dataset.items():
        w(f"| {sym} | {d['src15']} | {d['src4']} | {len(d['b15'])} | {data_ref.bars_hash(d['b15'])} | "
          f"{data_ref.bars_hash(d['b4'])} | {len(d['funding'])} |")
    w("")
    w("- Comandă: `python3 -m backtests.pb4.run --stage mde` apoi `--stage oos` (vezi `backtests/pb4/README.md`).")
    w("- Reguli: brief §3 integral; interpretările alese sunt în docstring-urile `backtests/pb4/signals.py` și "
      "`backtests/pb4/sim.py`. Parametri înghețați: ATR(14,4h) percentila ≤20% pe 180 bare, ≥6 bare susținut, "
      "ADX(14,4h)<25, cutie 12 bare 4h, breakout close ± 0,1×ATR(14,M15), volum ≥1,5× mediana a 48 bare, CVD 12 bare, "
      "stop = mijlocul cutiei, stop minim 0,15%, TP1 1,5R (50%) + SL la entry, TP2 3R, time-stop 32 bare M15, "
      "poartă cost 0,25R.")
    w("- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix, funding −dir·Σrate/slPct (real MEXC unde istoricul "
      "acoperă intrarea, altfel estimare `journal2._funding_r` cu rata mediană a simbolului — marcată).")
    w(f"- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ și proiecția de frecvență, nimic "
      f"retunat), blocurile 2–5 = 4 fold-uri OOS. Purge pe trade-uri care traversează o graniță, embargo 1 zi. "
      f"Excluse (varianta principală): {main['cnt']['purged']} purge, {main['cnt']['embargoed']} embargo.")
    w("")
    w("## MDE și proiecție de eșantion (înghețate în `PB4-mde.json`, înainte de cifrele OOS)")
    w("")
    w("n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Proiecție = rata de trade-uri/zi din "
      f"antrenare (toate simbolurile) × zilele OOS ({mde['oos_days']:.0f}); antrenare = {mde['train_days']:.0f} zile. "
      "Proiecția nu scade purge/embargo (efect mic).")
    w("")
    w("| variantă | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar pt. verdict (max cu 100) | rată/zi | proiecție OOS | proiecția trece? |\n|---|---|---|---|---|---|---|---|---|")
    for v, m in mde["variants"].items():
        w(f"| {v} | {m['n_train']} | {_f(m['sd'], 3)} | {m['sd_source']} | {m['n_req']} | {m['n_needed_for_verdict']} | "
          f"{_f(m['train_rate_per_day'], 4)} | {m['projected_oos_n']:.1f} | {'da' if m['projection_passes'] else 'NU (sub-powered așteptat)'} |")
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
    w(f"### Variante (fiecare separat; variante PB4: {len(variants)}, total proiect: {total_variants})")
    w("")
    w(HEAD.format("variantă"))
    for v, cfg in variants.items():
        w(_row(f"{v}: {cfg['desc']}", per[v]["s"]))
    w("")
    w("| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) | proiecție vs n OOS |\n|---|---|---|---|---|---|---|")
    for v in variants:
        d = per[v]["dec"]
        w(f"| {v} | {d['verdict']} | {'trece' if d['gate1'] else 'eșuează'} | {'trece' if d['gate2'] else 'eșuează'} | "
          f"{'trece' if d['gate3'] else 'eșuează'} | {_f(d['mde_r_at_n'])} | "
          f"{mde['variants'][v]['projected_oos_n']:.1f} vs {per[v]['s']['n']} |")
    w("")
    w("## Costuri (OOS, varianta principală, medie per trade în R)")
    w("")
    w(f"- R brut: {_f(s['gross_r'])}; fees: −{_f(s['fee_r'])}; slippage: −{_f(s['slip_r'])}; "
      f"funding: {_f(s['funding_r'])} (semn + = încasat); R net: {_f(s['mean'])}.")
    w(f"- Trade-uri OOS cu funding ESTIMAT (nu real): {s['funding_est_n']} din {s['n']}.")
    w("")
    w("## Rata de conversie și suprimări (OOS, jurnal complet)")
    w("")
    w("Episod de compresie → breakout (eveniment de preț) → trece volum → trece CVD → tranzacționat. "
      "Un rând de jurnal poate avea mai multe motive de suprimare.")
    w("")
    w("| variantă | episoade | cu breakout | fără breakout (închise) | deschise la final | breakout-uri | fără motiv de volum | "
      "fără motiv volum/CVD | tranzacționate |\n|---|---|---|---|---|---|---|---|---|")
    for v in variants:
        eps = [e for e in res[v]["episodes"] if e["t_start"] >= bounds[1]]
        rows = [x for x in res[v]["log"] if x["t"] >= bounds[1]]
        ok_vol = [x for x in rows if "volume" not in x["reasons"]]
        ok_cvd = [x for x in ok_vol if not any(r.startswith("cvd") for r in x["reasons"])]
        w(f"| {v} | {len(eps)} | {sum(1 for e in eps if e['fired'])} | "
          f"{sum(1 for e in eps if not e['fired'] and e['t_end'])} | "
          f"{sum(1 for e in eps if not e['fired'] and not e['t_end'])} | {len(rows)} | {len(ok_vol)} | "
          f"{len(ok_cvd)} | {sum(1 for x in rows if x['traded'])} |")
    w("")
    rows = [x for x in res["main"]["log"] if x["t"] >= bounds[1]]
    cnt = Counter(r for x in rows for r in x["reasons"])
    w(f"### Suprimări per poartă (varianta principală; {len(rows)} breakout-uri OOS)")
    w("")
    w("| motiv | rânduri | % din breakout-uri |\n|---|---|---|")
    for r in sim.REASONS:
        if cnt.get(r):
            w(f"| {r} | {cnt[r]} | {_f(cnt[r] / len(rows), pct=True)} |")
    if not cnt:
        w("| (niciunul) | 0 | — |")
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
      "ESTIMAT cu rata mediană a simbolului (numărul de trade-uri cu estimare e raportat mai sus).")
    w("- **Presupunere:** slippage 0,02%/leg fix pentru toate simbolurile (spread istoric indisponibil); pe altcoins "
      "ilichide (ARB, NEAR, DOT) poate fi subestimat, iar un breakout cu volum 1,5× are slippage probabil mai mare "
      "decât media.")
    w("- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu (breakout-urile "
      "pe altcoins sunt corelate cu BTC; clusterele pe zi acoperă parțial corelația).")
    w("- Interpretările din docstring-uri (percentilă = % ≤ curent pe 180 valori; resetare doar prin percentilă; "
      "episod deschis cât ADX ≥ 25; un breakout de preț fără confirmări consumă episodul; gap la intrare ⇒ "
      "`invalid_risk`) sunt alegeri ale implementării, nu ale brief-ului.")
    w("- Percentila ATR numără pozițiile în serie, nu timpul calendaristic: golurile din barele 4h ale sursei nu sunt "
      "compensate.")
    w("- Modulele v2 și codul PB2/PB3 au fost reutilizate fără modificări de comportament "
      "(`resolve_trade` cu time-stop 32 prin parametrul existent).")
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
