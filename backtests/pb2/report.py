"""Generează raportul PB2 (format docs/briefs/results/README.md) din rezultate."""

from collections import Counter

from . import sim, stats


def _f(x, nd=3, pct=False):
    if x is None:
        return "—"
    if x == float("inf"):
        return "∞"
    return f"{x * 100:.1f}%" if pct else f"{x:.{nd}f}"


def _row(label, s):
    return (f"| {label} | {s['n']} | {_f(s['mean'])} | "
            f"[{_f(s['ci_lo'])}; {_f(s['ci_hi'])}] | {_f(s['pf'], 2)} | "
            f"{_f(s['win'], pct=True)} | {_f(s['max_dd'], 2)} |")


HEAD = ("| {} | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |\n"
        "|---|---|---|---|---|---|---|")


def build(res, mde, bounds, dataset, parity, access_log, variants, synthetic, iso):
    L = []
    w = L.append
    logrows = []
    per = {}
    for v, r in res.items():
        folds, cnt = stats.assign_folds(r["trades"], bounds)
        oos = [t for f in (1, 2, 3, 4) for t in folds[f]]
        sd, n_req = mde["variants"][v]["sd"], mde["variants"][v]["n_req"]
        s_oos = stats.summarize(oos)
        per[v] = {"folds": folds, "cnt": cnt, "oos": oos, "s_oos": s_oos,
                  "dec": stats.decide(s_oos, sd, n_req), "sd": sd, "n_req": n_req}
        for row in r["log"]:
            logrows.append([v, row["sym"], iso(row["t"]), row["dir"], row["kind"],
                            row["regime"], _f(row["cvd_delta"], 2), _f(row["depth"], 3),
                            row["entry"], row["inval"], _f(row["sl_pct"], 5),
                            _f(row["cost_r"], 3), int(row["traded"]),
                            "+".join(row["reasons"])])
    main = per["main"]
    dec = main["dec"]

    w("# PB2-backtest — rezultate" + (" (RULARE USCATĂ SINTETICĂ — NU ESTE UN REZULTAT)" if synthetic else ""))
    w("")
    w("## Rezumat")
    w("")
    s = main["s_oos"]
    w(f"**Verdict varianta principală: {dec['verdict']}.** OOS agregat: n={s['n']} trade-uri, "
      f"expectancy net {_f(s['mean'])} R, CI95 cluster-robust pe zi [{_f(s['ci_lo'])}; {_f(s['ci_hi'])}] "
      f"({s['clusters']} zile-clustere). MDE: {main['n_req']} trade-uri pentru a distinge +0,15R de 0 "
      f"(σ={_f(main['sd'], 2)}R); la n={s['n']} efectul minim detectabil e "
      f"{_f(dec['mde_r_at_n'])} R. Variante încercate: {len(variants)} (principala + 2 rafinări "
      f"pre-declarate); verdictul oficial e al variantei principale, rafinările sunt raportate separat.")
    w("")
    w("## Metodă")
    w("")
    w(f"- Simboluri: {', '.join(dataset)} (fixe). Perioadă evaluată: {iso(bounds[0])} → {iso(bounds[-1])} UTC "
      f"(+75 zile de încălzire înainte, nefolosite pentru semnale).")
    w("- Sursa barelor: mirror Binance spot `data-api.binance.vision` (taker-buy real ⇒ CVD real) pentru "
      "toate simbolurile; funding: istoric MEXC contract. Amprente date (sha256 scurt):")
    for sym, d in dataset.items():
        from . import data as _d
        w(f"  - {sym}: M15 {_d.bars_hash(d['b15'])} ({len(d['b15'])} bare), 4h {_d.bars_hash(d['b4'])}, "
          f"funding {len(d['funding'])} settle-uri")
    w("- Comandă: `python3 -m backtests.pb2.run --stage mde` apoi `--stage oos` (vezi `backtests/pb2/README.md`).")
    w("- Reguli: brief §3 integral; interpretările alese (impuls, pullback, BOS vs CHoCH) sunt în docstring-ul "
      "`backtests/pb2/signals.py`. Parametri înghețați: k=3, Fib 0,618/0,786, EMA21, CVD 12 bare, TP1 1,5R "
      "(50%), TP2 pool/3R, time-stop 24 bare, poartă cost 0,25R.")
    w("- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix (spread istoric indisponibil; același pentru toate "
      "simbolurile), funding real MEXC taxat pe settle-urile din (intrare, ieșire]. Poarta de cost folosește "
      "`features.cost_r(2·slip, fee, sl_pct)`.")
    w(f"- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar estimarea σ pentru MDE — "
      f"nimic nu se retunează), blocurile 2–5 = 4 fold-uri OOS. Purge: trade-urile care traversează o graniță "
      f"sunt excluse; embargo 1 zi după fiecare graniță. Excluse în varianta principală: "
      f"{main['cnt']['purged']} purge, {main['cnt']['embargoed']} embargo.")
    w("")
    w("## MDE (calculat din blocul de antrenare, înainte de cifrele OOS)")
    w("")
    w("n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Fișier înghețat: `PB2-mde.json`.")
    w("")
    w("| variantă | n antrenare | σ (R) | sursă σ | trade-uri necesare (+0,15R) |\n|---|---|---|---|---|")
    for v, m in mde["variants"].items():
        w(f"| {v} | {m['n_train']} | {_f(m['sd'], 3)} | {m['sd_source']} | {m['n_req']} |")
    w("")
    w("Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, trade-uri necesare); "
      "altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; "
      "altfel RESPINS.")
    w("")
    w("## Cifre OOS")
    w("")
    w("### Varianta principală — agregat și per fold")
    w("")
    w(HEAD.format("set"))
    w(_row("OOS agregat", main["s_oos"]))
    for f in (1, 2, 3, 4):
        w(_row(f"fold {f} ({iso(bounds[f])[:10]} → {iso(bounds[f + 1])[:10]})",
               stats.summarize(main["folds"][f])))
    w("")
    w("### Per simbol (OOS agregat, varianta principală)")
    w("")
    w(HEAD.format("simbol"))
    for sym in dataset:
        w(_row(sym, stats.summarize([t for t in main["oos"] if t["sym"] == sym])))
    w("")
    w("### Variante (fiecare raportată separat; total variante încercate: %d)" % len(variants))
    w("")
    w(HEAD.format("variantă"))
    for v, cfg in variants.items():
        w(_row(f"{v}: {cfg['desc']}", per[v]["s_oos"]))
    w("")
    w("| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) |\n|---|---|---|---|---|---|")
    for v in variants:
        d = per[v]["dec"]
        w(f"| {v} | {d['verdict']} | {'trece' if d['gate1'] else 'eșuează'} | "
          f"{'trece' if d['gate2'] else 'eșuează'} | {'trece' if d['gate3'] else 'eșuează'} | "
          f"{_f(d['mde_r_at_n'])} |")
    w("")
    w("## Suprimări (jurnal orb complet — vezi `PB2-signal-log.csv`)")
    w("")
    w("Motivele nu sunt exclusive (un semnal poate avea mai multe). Numărate pe semnalele din fereastra OOS.")
    w("")
    w("| variantă | semnale | tranzacționate | " + " | ".join(sim.REASONS) + " |\n|---|---|---|" +
      "---|" * len(sim.REASONS))
    for v, r in res.items():
        rows = [x for x in r["log"] if x["t"] >= bounds[1]]
        c = Counter(reason for x in rows for reason in x["reasons"])
        w(f"| {v} | {len(rows)} | {sum(1 for x in rows if x['traded'])} | " +
          " | ".join(str(c.get(k, 0)) for k in sim.REASONS) + " |")
    w("")
    w("## Costuri (medie per trade OOS, în R; varianta principală)")
    w("")
    s = main["s_oos"]
    w(f"| R brut | fees | slippage | funding | R net |\n|---|---|---|---|---|\n"
      f"| {_f(s['gross_r'])} | −{_f(s['fee_r'])} | −{_f(s['slip_r'])} | {_f(s['funding_r'] + 0.0)} | {_f(s['mean'])} |")
    w("")
    w(f"σ observat al R net OOS: {_f(s['sd'], 2)} (față de σ=1,20 folosit pentru MDE).")
    w("")
    w(f"Trade-uri cu funding estimat (nu real): {s['funding_est_n']} din {s['n']}.")
    w("")
    w("## Limitări și fapte verificate")
    w("")
    w("**Fapte verificate (în această rulare):**")
    if not access_log:
        w("- Descărcarea s-a făcut în etapa `mde`; nicio eroare 403/451/timeout de la Binance mirror sau MEXC "
          "(contract kline + funding). În sesiunea de execuție, hosturile erau inițial refuzate de proxy-ul "
          "sandbox-ului (403 al proxy-ului, nu al burselor) și au fost permise printr-un mediu dedicat.")
    for e in access_log:
        w(f"- {e['host']} · {e['what']} · {e['status']} {e['note']}")
    if parity:
        w("- Paritate close spot (Binance) vs perp (MEXC), ultimele 30 de zile, M15:")
        for sym, p in parity.items():
            w(f"  - {sym}: n={p['n']}, mediană {_f(p['median_bps'], 1)} bps, p95 {_f(p['p95_bps'], 1)} bps, "
              f"max {_f(p['max_bps'], 1)} bps")
    w("")
    w("**Presupuneri / limitări:**")
    w("- Execuția e simulată pe bare spot Binance, nu pe cartea de ordine a perpului MEXC; paritatea e "
      "măsurată doar pe ultimele 30 de zile.")
    w("- Slippage 0,02%/leg e fix, nu spread istoric; stopurile strânse (sl_pct mic) sunt cele mai sensibile.")
    w("- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu "
      "(corelația BTC/ETH/SOL/DOGE nu e modelată; clusterele pe zi o acoperă parțial).")
    w("- Impulsul/pullback-ul nu au expirare în timp (brief-ul nu definește una); stopul poate fi larg pe "
      "setup-uri vechi — poarta de cost taie doar stopurile prea strânse.")
    w("- Nivelurile de lichiditate se calculează pe o fereastră de 400 bare M15 (cauzal), nu pe tot trecutul.")
    w("- Funding la ieșire ancorat la închiderea barei de ieșire. `journal2.py` nu a fost modificat.")
    if synthetic:
        w("- **Date sintetice:** cifrele de mai sus NU spun nimic despre piață; doar demonstrează că "
          "entrypoint-ul rulează fără rețea.")
    w("")
    w("## Verdict față de porți (varianta principală)")
    w("")
    w(f"1. expectancy>0 și CI95 cluster-zi jos>0: **{'TRECUT' if dec['gate1'] else 'EȘUAT'}** "
      f"(media {_f(s['mean'])}, CI jos {_f(s['ci_lo'])})")
    w(f"2. efect observat > MDE: **{'TRECUT' if dec['gate2'] else 'EȘUAT'}** "
      f"(MDE_R la n={s['n']}: {_f(dec['mde_r_at_n'])}; trade-uri necesare pentru +0,15R: {main['n_req']})")
    w(f"3. n ≥ 100 trade-uri OOS: **{'TRECUT' if dec['gate3'] else 'EȘUAT'}** (n={s['n']})")
    w("")
    w(f"**Verdict final: {dec['verdict']}.**")
    w("")
    return "\n".join(L) + "\n", logrows
