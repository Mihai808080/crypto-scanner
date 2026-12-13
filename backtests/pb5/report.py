"""Raportul PB5 (format docs/briefs/results/README.md). Acoperirea funding/OI apare ÎNAINTE de cifrele OOS."""

from collections import Counter

from backtests.pb2 import stats
from backtests.pb3 import data as data_ref
from backtests.pb3.report import HEAD, _f, _row

from . import data as d5
from . import signals, sim

TIE_MASS = 27  # ceil(5% × 540): o valoare repetată de ≥27 ori acoperă singură >5% din fereastră
PCT_BUCKETS = ((0.0, 0.90), (0.90, 0.95), (0.95, 0.97), (0.97, 0.99), (0.99, 1.0001))


def _log_rows(v, r, iso):
    rows = []
    for x in r["log"]:
        rows.append([v, "trigger", x["sym"], iso(x["t"]), x["dir"], x["side"], x["outcome"], x["crowd"],
                     _f(x["pct"], 4), x["rate"], x["ties"], x["level"], x["entry"], x["stop"], _f(x["sl_pct"], 5),
                     _f(x["cost_r"], 3), int(x["traded"]), "+".join(x["reasons"])])
    for e in r["episodes"]:
        rows.append([v, "episod", e["sym"], iso(e["t_start"]), "", "", "", e["crowd"], _f(e["pct_start"], 4), "", "", "",
                     "", "", "", "", 0,
                     f"sweep-uri={e['setups']}; " + ("cu_reclaim" if e["fired"] else "fara_reclaim")
                     + (f"; terminat {iso(e['t_end'])}" if e["t_end"] else "; deschis_la_final")])
    return rows


def _saturation(funding):
    """Diagnostic descriptiv pe funding-ul real (fără rezultate de trading): câte settle-uri ≥95% / ≤5% au
    rata pe un mod saturat (≥27 de egalități în fereastră)."""
    rates = [f["fundingRate"] for f in funding]
    pcts = signals.funding_percentiles(rates)
    out = {"n": sum(1 for p in pcts if p is not None), "hi": 0, "hi_tied": 0, "lo": 0, "lo_tied": 0}
    for j, p in enumerate(pcts):
        if p is None:
            continue
        for key, ok in (("hi", p >= 0.95), ("lo", p <= 0.05)):
            if ok:
                out[key] += 1
                out[key + "_tied"] += tie_flag(rates, j)
    top, cnt = Counter(rates).most_common(1)[0]
    out["mode"], out["mode_share"] = top, cnt / len(rates)
    return out


def tie_flag(rates, j):
    return 1 if signals.tie_count(rates, j) >= TIE_MASS else 0


def _pct_dist(trades):
    """Distribuția „extremității” percentilei la entry (pct pentru aglomerare long, 1−pct pentru short)."""
    c = Counter()
    for t in trades:
        x = t["pct"] if t["crowd"] == 1 else 1 - t["pct"]
        for lo, hi in PCT_BUCKETS:
            if lo <= x < hi:
                c[(lo, hi)] += 1
    return c


def build(res, mde, bounds, dataset, parity, access_log, variants, plan, oi, synthetic, iso, total_variants):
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
    gate_ok, gate_n = d5.oi_gate(oi)
    sats = [_saturation(d["funding"]) for d in dataset.values()]
    sat_hi, sat_hi_tied = sum(x["hi"] for x in sats), sum(x["hi_tied"] for x in sats)

    w("# PB5-backtest — rezultate" + (" (RULARE USCATĂ SINTETICĂ — NU ESTE UN REZULTAT)" if synthetic else ""))
    w("")
    w("## Rezumat")
    w("")
    w(f"**Verdict varianta principală: {dec['verdict']}.** Proiecția din etapa MDE (înghețată înainte de OOS): "
      f"{pm['projected_oos_n']:.1f} trade-uri OOS așteptate vs {pm['n_needed_for_verdict']} necesare "
      f"(n necesar pentru +0,15R: {pm['n_req']}, σ={_f(pm['sd'], 2)}R, {pm['sd_source']}). "
      f"Rezultat OOS agregat: n={s['n']} trade-uri, expectancy net {_f(s['mean'])} R, CI95 cluster-robust pe zi "
      f"[{_f(s['ci_lo'])}; {_f(s['ci_hi'])}] ({s['clusters']} zile-clustere); la n={s['n']} efectul minim "
      f"detectabil e {_f(dec['mde_r_at_n'])} R. Fapt de interpretat: {sat_hi_tied} din {sat_hi} settle-uri „≥95%” "
      f"(toate simbolurile, toată fereastra) stau pe o rată saturată (baza 0,0001), nu pe un extrem real; vezi "
      f"diagnosticul de saturare. Varianta (a) cu OI: "
      f"{'rulabilă' if gate_ok else 'NERULABILĂ pe date'} (acoperire OI ≥80% la {gate_n} din 12 simboluri; "
      f"poartă: ≥{d5.OI_MIN_SYMBOLS}). Variante declarate în proiect: {total_variants} "
      f"(PB2–PB5 câte 3); verdictul oficial e al variantei principale.")
    w("")
    w("## Acoperirea datelor (măsurată ÎNAINTE de cifrele OOS)")
    w("")
    w("### Funding real MEXC (fapt măsurat, per simbol)")
    w("")
    w("Doar settle-uri reale intră în percentilă, semnal și taxare. Eligibil = ≥ 540 + 1080 settle-uri reale "
      "(540 încălzire + 12 luni × 30 zile × 3/zi; interpretare a brief-ului, scrisă înainte de rezultate). "
      "Start = al 541-lea settle real (primul settle + 540 de settle-uri); end = începutul zilei UTC a rulării.")
    w("")
    w("| simbol | settle-uri reale | primul settle (UTC) | ultimul settle (UTC) | start evaluare (UTC) | end (UTC) | "
      "zile evaluare | eligibil |\n|---|---|---|---|---|---|---|---|")
    for sym, p in plan.items():
        w(f"| {sym} | {p['n_real']} | {iso(p['first_ts']) if p['first_ts'] else '—'} | "
          f"{iso(p['last_ts']) if p['last_ts'] else '—'} | {iso(p['start_ms']) if p['start_ms'] else '—'} | "
          f"{iso(bounds[-1])} | {_f(p['eval_days'], 1)} | {'da' if p['eligible'] else 'NU: ' + p['reason']} |")
    w("")
    w(f"Fereastra de evaluare comună: {iso(bounds[0])} → {iso(bounds[-1])} UTC "
      f"({(bounds[-1] - bounds[0]) / 86_400_000:.1f} zile). Simboluri eligibile: "
      f"{sum(1 for p in plan.values() if p['eligible'])} din {len(plan)}.")
    w("")
    w("### Diagnostic de saturare a percentilei de funding (fapt măsurat, descriptiv; nu schimbă definiția din brief)")
    w("")
    w("Percentila e fracția ratelor ≤ curentă (brief). O rată aflată pe un mod repetat (ex. baza 0,0001) primește "
      f"percentilă mare fără a fi un extrem real. „Saturat” = rata curentă apare de ≥{TIE_MASS} ori (≥5%) în fereastra de 540.")
    w("")
    w("| simbol | settle-uri cu percentilă | ≥95% | din care saturate | ≤5% | din care saturate | modul cel mai frecvent (rată; % din settle-uri) |\n|---|---|---|---|---|---|---|")
    for sym, d in dataset.items():
        sat = _saturation(d["funding"])
        w(f"| {sym} | {sat['n']} | {sat['hi']} | {sat['hi_tied']} | {sat['lo']} | {sat['lo_tied']} | "
          f"{sat['mode']:.6f}; {_f(sat['mode_share'], pct=True)} |")
    w("")
    w("### Open interest (varianta (a)) — acoperire istorică măsurată")
    w("")
    w("Sondă: o încercare per simbol per sursă (Binance `openInterestHist` zilnic; MEXC `ticker`/holdVol). "
      "Poartă (brief §2): acoperire ≥80% din zilele perioadei la ≥8 simboluri; altfel varianta (a) = „nerulabilă "
      "pe date”, fără proxy-uri.")
    w("")
    w("| simbol | Binance OI hist: status | zile OI în perioadă | MEXC ticker: status | MEXC = doar snapshot curent | acoperire |\n"
      "|---|---|---|---|---|---|")
    for sym, o in oi.items():
        w(f"| {sym} | {o['binance_status']} | {o['binance_days']} | {o['mexc_status']} | "
          f"{o['mexc_snapshot_only']} | {_f(o['coverage'], pct=True)} |")
    w("")
    w(f"**Poarta OI: {'TRECUTĂ' if gate_ok else 'ESUATĂ'}** — {gate_n} simboluri cu acoperire ≥80% (necesar "
      f"{d5.OI_MIN_SYMBOLS}). " + ("" if gate_ok else "Varianta (a) **nu a rulat** (nerulabilă pe date); nu s-a folosit nicio "
      "aproximare/proxy. Ea rămâne în contorul cumulativ declarat (12)."))
    w("")
    w("## Metodă")
    w("")
    w("- Simboluri (12, fixe): " + ", ".join(plan) + ". Bare: " + ", ".join(sorted({d['src15'] for d in dataset.values()}))
      + " (`src` per simbol mai jos); 75 zile de încălzire pentru ATR/pivoturi (nefolosite pentru semnale).")
    w("")
    w("| simbol | src M15 | src 4h | bare M15 | amprentă M15 | amprentă 4h | settle-uri funding (≤ end) |\n|---|---|---|---|---|---|---|")
    for sym, d in dataset.items():
        w(f"| {sym} | {d['src15']} | {d['src4']} | {len(d['b15'])} | {data_ref.bars_hash(d['b15'])} | "
          f"{data_ref.bars_hash(d['b4'])} | {len(d['funding'])} |")
    w("")
    w("- Comandă: `python3 -m backtests.pb5.run --stage mde` apoi `--stage oos` (vezi `backtests/pb5/README.md`).")
    w("- Parametri înghețați: percentila pe 540 settle-uri reale (rang cauzal, ≤ curentă), intrare ≥95%/≤5%, ieșire "
      "<90%/>10% la 3 settle-uri consecutive, pivoturi 4h k=3, sweep ≥0,05%, reclaim ≤2 bare, stop = extrem sweep ± "
      "0,1×ATR(14,M15), stop minim 0,15%, TP1 1R (50%) + SL la entry, TP2 3R, time-stop 48 bare, poartă cost 0,25R. "
      "Interpretările alese sunt în docstring-urile `backtests/pb5/signals.py`, `sim.py` și `data.py`.")
    w("- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix, funding −dir·Σrate(settle ∈ (entry, exit])/slPct, doar real.")
    w(f"- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ și proiecția de frecvență), "
      f"blocurile 2–5 = 4 fold-uri OOS. Purge pe trade-uri care traversează o graniță, embargo 1 zi. "
      f"Excluse (principală): {main['cnt']['purged']} purge, {main['cnt']['embargoed']} embargo; trade-uri "
      f"excluse pentru funding în afara acoperirii reale: "
      f"{sum(1 for x in res['main']['log'] if 'funding_out_of_coverage' in x['reasons'])}.")
    w("")
    w("## MDE și proiecție de eșantion (înghețate în `PB5-mde.json`, înainte de cifrele OOS)")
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
    w("### Per direcție de aglomerare (OOS, varianta principală)")
    w("")
    w(HEAD.format("aglomerare"))
    w(_row("long aglomerat → short", stats.summarize([t for t in main["oos"] if t["crowd"] == 1])))
    w(_row("short aglomerat → long", stats.summarize([t for t in main["oos"] if t["crowd"] == -1])))
    w("")
    w(f"### Defalcare EXPLORATORIE post-hoc după saturarea percentilei (nu intră în verdict, nu e variantă; "
      f"saturat = ≥{TIE_MASS} egalități în fereastră)")
    w("")
    w(HEAD.format("subset"))
    for lab, c, tied in (("long aglomerat, saturat", 1, True), ("long aglomerat, nesaturat", 1, False),
                         ("short aglomerat, saturat", -1, True), ("short aglomerat, nesaturat", -1, False)):
        w(_row(lab, stats.summarize([t for t in main["oos"] if t["crowd"] == c and (t["ties"] >= TIE_MASS) == tied])))
    w("")
    w(f"### Variante (declarate: 2 + contor cumulativ {total_variants}; (a) OI: {'rulată' if gate_ok else 'nerulabilă pe date'})")
    w("")
    w(HEAD.format("variantă"))
    for v, cfg in variants.items():
        w(_row(f"{v}: {cfg['desc']}", per[v]["s"]))
    if not gate_ok:
        w("| a_oi: (a) + confirmare OI în creștere 24h | — | — | — | — | — | — |")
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
    w(f"- Trade-uri OOS cu funding ESTIMAT (nu real): {s['funding_est_n']} din {s['n']} (așteptat 0).")
    for lab, c in (("long aglomerat (fade short)", 1), ("short aglomerat (fade long)", -1)):
        ts = [t for t in main["oos"] if t["crowd"] == c]
        ss = stats.summarize(ts)
        w(f"- {lab}: n={ss['n']}, funding mediu {_f(ss['funding_r'])} R/trade.")
    w("")
    w("## Conversie episod → trigger → trade și suprimări (OOS, jurnal complet)")
    w("")
    w("Episod de aglomerare → sweep (setup) → reclaim → tranzacționat. `breakout`, `no_reclaim`, `episode_ended` "
      "invalidează trigger-ul curent, episodul rămâne activ (nu se consumă); un reclaim consumă episodul chiar dacă "
      "o poartă îl suprimă.")
    w("")
    w("| variantă | episoade (start OOS) | cu ≥1 sweep | cu reclaim | sweep-uri | breakout | no_reclaim | episode_ended | "
      "reclaim-uri | tranzacționate (înainte de purge/embargo) |\n|---|---|---|---|---|---|---|---|---|---|")
    for v in variants:
        eps = [e for e in res[v]["episodes"] if e["t_start"] >= bounds[1]]
        rows = [x for x in res[v]["log"] if x["t"] >= bounds[1]]
        oc = Counter(x["outcome"] for x in rows)
        w(f"| {v} | {len(eps)} | {sum(1 for e in eps if e['setups'])} | {sum(1 for e in eps if e['fired'])} | "
          f"{len(rows)} | {oc['breakout']} | {oc['no_reclaim']} | {oc['episode_ended']} | {oc['reclaim']} | "
          f"{sum(1 for x in rows if x['traded'])} |")
    w("")
    rows = [x for x in res["main"]["log"] if x["t"] >= bounds[1]]
    cnt = Counter(r for x in rows for r in x["reasons"])
    w(f"### Suprimări per poartă (varianta principală; {len(rows)} trigger-e OOS)")
    w("")
    w("| motiv | rânduri | % din trigger-e |\n|---|---|---|")
    for r in sim.REASONS:
        if cnt.get(r):
            w(f"| {r} | {cnt[r]} | {_f(cnt[r] / len(rows), pct=True)} |")
    if not cnt:
        w("| (niciunul) | 0 | — |")
    w("")
    w("### Distribuția percentilei de funding la entry (OOS, varianta principală; extremitate: pct pentru long "
      "aglomerat, 1−pct pentru short aglomerat)")
    w("")
    w("| bandă | trade-uri |\n|---|---|")
    dist = _pct_dist(main["oos"])
    for lo, hi in PCT_BUCKETS:
        w(f"| [{lo:.2f}; {min(hi, 1.0):.2f}{']' if hi > 1 else ')'}{' (episod activ, percentila curentă a ieșit din bandă)' if hi == 0.90 else ''} | {dist.get((lo, hi), 0)} |")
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
    w("- **Fapt:** istoricul real de funding MEXC e de 1620 de settle-uri/simbol (≈540 de zile): după 540 de "
      "încălzire rămân ≈360 de zile de evaluare (≈72 antrenare + ≈287 OOS). Perioada e mult mai scurtă decât la PB2–PB4 "
      "(36 de luni) și acoperă un singur regim de piață; verdictul nu se extinde dincolo de el.")
    w("- **Interpretare:** „12 luni de evaluare” = 360 de zile (1080 settle-uri); cu luni calendaristice (365 de zile) "
      "niciun simbol n-ar fi eligibil (1620 < 1635). Interpretarea e scrisă înainte de rezultate și semnalată în PR.")
    w("- **Fapt:** barele vin din spot (mirror Binance), execuția presupusă pe perp MEXC; paritatea e măsurată doar pe "
      "ultimele 30 de zile — pe restul perioadei e presupunere.")
    w("- **Presupunere:** slippage 0,02%/leg fix pentru toate simbolurile (poate fi subestimat pe altcoins ilichide "
      "la sweep-uri cu aglomerare, unde lichidările lărgesc spread-ul).")
    w("- **Fapt:** funding-ul e identic ca ciclu (8h) la toate cele 12 simboluri în datele descărcate; simbolurile "
      "sunt puternic corelate (aglomerarea funding apare simultan pe mai multe), iar clusterele pe zi acoperă doar "
      "parțial această corelație.")
    w("- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu.")
    w("- Armarea sweep-ului (dezarmare la close dincolo de nivel, urmărită pe toate barele) e o strângere față de PB3, "
      "declarată în `signals.py`.")
    w("- Modulele v2 și codul PB2–PB4 au fost reutilizate fără modificări de comportament.")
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
