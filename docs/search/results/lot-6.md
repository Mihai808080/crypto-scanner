# SEARCH — lotul 6 — raport

## Rezumat

- **Variante încercate:** 3 în lotul 6; contor cumulativ al programului **72** (pornit de la 21).
- **Au trecut screening-ul MDE** (proiecție OOS ≥ 0.8× n necesar → au consumat OOS): **2 din 3**; 1 sub-powered anticipat, fără nicio cifră OOS calculată.
- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): 0.
- **Verdicte:** CÂȘTIGĂTOR (lane exploratoriu): 1; RESPINS: 1; SUB-POWERED ANTICIPAT (OOS neconsumat): 1.
- **Acceptate la porțile standard** (înainte de multiplicitate): 1 (DCA-1H). **Câștigători după Holm–Bonferroni (m=3):** **1** (DCA-1H).
- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): 0.05 la 2 ipoteze testate OOS; 0.08 la 3 (lot); 1.80 la 72 (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.
- **Candidat pentru lane-ul exploratoriu v2 (sizing 0, jurnal forward, porți PB6-live):** DCA-1H. Rămâne o ipoteză: nicio cifră de aici nu justifică bani reali.

## Metodă

- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: `9d8ad184c0a48295…`. Perioada: sfârșit 2026-12-14 00:00 UTC.
- Comenzi: `python3 -m backtests.search.run --stage registry|mde|oos` (vezi `backtests/search/README.md`). Etapa `oos` refuză fără registru + MDE, verifică sha256 registru, amprentele datelor și reproducerea n de antrenare per ipoteză.
- Convenții: entry executabil, SL-first, funding taxat, costuri complete, walk-forward purged 5 blocuri, CI95 cluster-zi, porți PB2–PB6 + Holm–Bonferroni (vezi registru).
- Date (sursă, nr. bare, goluri față de pasul nominal, per timeframe):

| tf | simboluri | bare totale | surse | goluri (Σ) |
|---|---|---|---|---|
| 1d | 12 | 17818 | binance_spot | 0 |
| 4h | 12 | 88512 | binance_spot | 0 |
| 1h | 12 | 325248 | binance_spot | 0 |
| 15m | 12 | 1272192 | binance_spot | 0 |
| 5m | 12 | 1271040 | binance_spot | 0 |
| 1m | 12 | 1063680 | binance_spot | 0 |

- Paritate spot–perp (30 zile, M15, close): mediana mediană — bps, maxim — bps (`0` simboluri cu date MEXC).
- Acces la surse (403/451/erori), fapte verificate: niciun eveniment înregistrat.

## Screening MDE (blocul de antrenare; `SEARCH-mde.json`, comis înainte de OOS)

n necesar = max(100, ((z₀,₉₇₅+z₀,₈₀)·σ/0,15)²). Consumă OOS dacă proiecția ≥ 0,8 × n necesar.

| id | tf | model | n antrenare | σ (R) | n necesar | proiecție OOS | raport | cost_R median (măsurat) | structural | consumă OOS |
|---|---|---|---|---|---|---|---|---|---|---|
| DCA-15 | 15m | maker | 744 | 1.24 | 536 | 2976 | 5.55× | 0.05 | nu | DA |
| DCA-1H | 1h | maker | 250 | 1.11 | 428 | 1000 | 2.34× | 0.05 | nu | DA |
| DCA-4H | 4h | maker | 1 | 1.20 | 503 | 4 | 0.01× | 0.06 | nu | nu |

## Rezultate OOS (doar ipotezele care au consumat OOS)

| id | tf | model | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) | MDE_R(n) | p (bilateral) | CI jos Bonferroni (α/3) | Holm m=3 | Holm m=72 | verdict standard | verdict final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DCA-15 | 15m | maker | 2695 | 0.042 | [-0.026; 0.111] | 1.08 | 45.3% | 75.93 | 0.067 | 0.2263 | -0.041 | nu | nu | RESPINS | **RESPINS** |
| DCA-1H | 1h | maker | 1002 | 0.120 | [0.030; 0.211] | 1.28 | 50.2% | 17.65 | 0.098 | 0.0091 | 0.010 | respins | nu | ACCEPTAT | **CÂȘTIGĂTOR (lane exploratoriu)** |

Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).

## Ipoteze fără OOS (sub-powered anticipat)

Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.

| id | nume | proiecție OOS | n necesar | raport | motiv principal |
|---|---|---|---|---|---|
| DCA-4H | DCA Fibonacci 4h: MSS + scară 0,5/0,618/0,786 (1/2/3) | 4 | 503 | 0.01× | frecvență de semnal prea mică pentru +0,15R |

## Detaliu DCA-15 — DCA Fibonacci 15m: MSS + scară 0,5/0,618/0,786 (1/2/3) [MAKER]

Proiecție 2976 vs realizat 2695 (necesar 536); purge 6, embargo 4.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 2695 | 0.042 | [-0.026; 0.111] | 1.08 | 45.3% | 75.93 |
| fold 1 (2024-07-20 → 2025-02-24) | 651 | -0.046 | [-0.152; 0.060] | 0.92 | 43.6% | 61.33 |
| fold 2 (2025-02-24 → 2025-10-01) | 652 | 0.044 | [-0.117; 0.205] | 1.08 | 44.3% | 49.46 |
| fold 3 (2025-10-01 → 2026-05-08) | 709 | 0.093 | [-0.064; 0.251] | 1.18 | 44.6% | 36.85 |
| fold 4 (2026-05-08 → 2026-12-14) | 683 | 0.072 | [-0.040; 0.184] | 1.14 | 48.5% | 25.36 |

- Costuri medii/trade (R): brut 0.112; fees −0.053; slippage −0.017; funding 0.000 (+ = încasat); net 0.042. Funding estimat (nu real) la 2695 din 2695 trade-uri.
- Top-5 trade-uri = 51.1% din ΣR; expectancy fără top-5: 0.021 R. Ieșiri: INVALID 7, PERIOD_END 3, STOP 1223, SUPERSEDED 771, TP 691. Durata mediană de deținere: 9.5 h.
- Maker: semnale OOS fără fill 360; fill-uri: ladder 2695.
- Semnale OOS: 9190, tranzacționate 2701; suprimări: bad_geometry 6119, cost 8, filter 6121, no_entry_bar 2, no_fill 360.
- Per simbol (n / expectancy): BTC 214/-0.09, ETH 261/0.17, SOL 215/0.08, DOGE 235/0.10, XRP 245/-0.11, ADA 223/0.08, LINK 196/0.12, AVAX 215/0.13, DOT 217/0.22, NEAR 245/-0.03, ARB 202/0.04, LTC 227/-0.19.

## Detaliu DCA-1H — DCA Fibonacci 1h: MSS + scară 0,5/0,618/0,786 (1/2/3) [MAKER]

Proiecție 1000 vs realizat 1002 (necesar 428); purge 3, embargo 2.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 1002 | 0.120 | [0.030; 0.211] | 1.28 | 50.2% | 17.65 |
| fold 1 (2024-07-20 → 2025-02-24) | 254 | 0.082 | [-0.095; 0.259] | 1.18 | 48.4% | 13.14 |
| fold 2 (2025-02-24 → 2025-10-01) | 234 | 0.122 | [-0.055; 0.298] | 1.30 | 52.1% | 12.24 |
| fold 3 (2025-10-01 → 2026-05-08) | 262 | 0.178 | [-0.023; 0.379] | 1.41 | 48.5% | 16.21 |
| fold 4 (2026-05-08 → 2026-12-14) | 252 | 0.098 | [-0.072; 0.269] | 1.22 | 52.0% | 17.65 |

- Costuri medii/trade (R): brut 0.173; fees −0.041; slippage −0.011; funding 0.000 (+ = încasat); net 0.120. Funding estimat (nu real) la 1002 din 1002 trade-uri.
- Top-5 trade-uri = 17.8% din ΣR; expectancy fără top-5: 0.099 R. Ieșiri: INVALID 4, STOP 364, SUPERSEDED 301, TP 333. Durata mediană de deținere: 10.0 h.
- Maker: semnale OOS fără fill 376; fill-uri: ladder 1002.
- Semnale OOS: 9191, tranzacționate 1006; suprimări: bad_geometry 7804, cost 1, filter 7807, no_entry_bar 3, no_fill 376, position_open 3.
- Per simbol (n / expectancy): BTC 93/0.03, ETH 99/0.11, SOL 73/0.43, DOGE 85/0.27, XRP 84/-0.16, ADA 83/-0.02, LINK 74/0.17, AVAX 79/0.20, DOT 87/0.13, NEAR 85/0.05, ARB 78/0.29, LTC 82/0.02.

## Multiplicitate

- N lot = 3; N cumulativ = 72. Familia Holm = lotul (3); ipotezele fără OOS au p = 1.
- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m=3) pentru ipotezele testate:

| rang | id | p | prag Holm | respins |
|---|---|---|---|---|
| 1 | DCA-1H | 0.00909 | 0.01667 | da |
| 2 | DCA-15 | 0.22630 | 0.02500 | nu |

- Fals-pozitive așteptate fără corecție: 0.05 (testate OOS), 0.08 (lot), 1.80 (cumulativ, dacă toate cele 72 ar fi fost testate OOS). Observat: 1 acceptate standard.

## Verdict față de porți (scrise în registru înainte de rezultate)

| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |
|---|---|---|---|---|---|---|
| DCA-15 | eșuează | eșuează | trece | da | nu | RESPINS |
| DCA-1H | trece | trece | trece | da | respins | CÂȘTIGĂTOR (lane exploratoriu) |
| DCA-4H | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.01×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |

## Limitări

- Maker: fee 0,02% e o presupunere neverificată; simularea de fill e conservatoare (trecere strictă) dar nu modelează coada de ordine.
- Funding: istoric MEXC real doar de la 2025-06-21; înainte, estimare marcată (rata mediană a simbolului). Ipotezele funding folosesc fereastra de 17 luni.
- 1m: fereastră de 2 luni (puțină istorie) — chiar dacă ar trece, n ar fi mic; 5m: 12 luni.
- Prețuri: bare spot Binance, execuție pe perp MEXC — paritatea a fost măsurată pe 30 de zile (tabel mai sus), nu pe toată perioada.
- Cele 12 simboluri sunt puternic corelate: CI cluster-zi corectează corelația în aceeași zi, nu pe orizonturi mai lungi.
- Ora sesiunii NY e fixă în UTC (fără DST). VWAP-ul e ancorat la ziua UTC.
- Statistica a fost pe σ din antrenare; ipotezele cu σ mare (trend 1d) cer mii de trade-uri pentru +0,15R — neatingibil cu 12 simboluri în 36 de luni.

## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Primul câștigător al programului SEARCH: DCA-1H.** +0,120R net (CI95 [0,030; 0,211], n=1002), brut +0,173R, toate cele 4 fold-uri pozitive (+0,082/+0,122/+0,178/+0,098), top-5 doar 17,8% din ΣR, maxDD 17,65R. A trecut porțile standard și corecția Holm pe lot (m=3, p=0,0091 < 0,0167).

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* scara repară exact defectul lotului 5. Limitul singur la 0,786 avea brut −0,034R (selecție adversă pură); scara 0,5/0,618/0,786 are brut +0,112R (15m) și +0,173R (1h). Intrările mai devreme (0,5, 0,618) prind reluările care nu mai revin la 0,786; unitățile mari la 0,786 țin prețul mediu bun.
- *Fapt:* pe 15m, DCA-15 e +0,042R cu CI95 [−0,026; 0,111] — respins (intervalul include zero), dar brutul pozitiv arată că mecanismul nu e zgomot pur nici acolo; costurile și zgomotul 15m mănâncă marginea.
- *Fapt:* ieșirile SUPERSEDED (301 din 1002 pe 1h) fac parte din regulile testate: când un setup nou înlocuiește scara, poziția se închide la close-ul barei. Integrarea live trebuie să reproducă exact această ieșire, altfel măsoară altă strategie.
- *Avertisment onest:* sensibilitatea cumulativă (m=72) respinge DCA-1H (p=0,0091 > 0,05/72). Cu 72 de variante încercate, ~1,8 fals-pozitive sunt așteptate sub ipoteza nulă — DCA-1H ar putea fi unul. De aceea regula programului rămâne: câștigătorul intră DOAR în lane-ul exploratoriu (sizing 0), iar banii reali cer confirmare pe date viitoare (n≥50, P(edge>0)≥0,90). Backtestul a câștigat dreptul la testul forward, nu la capital.
- *Limitări:* funding estimat pe toate trade-urile (date spot); jurnalul forward pe perp va taxa funding real. Datele sunt spot Binance; execuția reală e pe perp (paritate spot–perp măsurată ~6,7 bps median în lotul 1).

**Recomandare (decide Mihai):** DCA-1H intră în lane-ul exploratoriu v2 (jurnal orb, sizing 0, alerte informative cu grafic — ca PB6), cu porțile pre-angajate n≥50 + P≥0,90 pentru promovare și pauză la P<0,6 (n≥30). Ritmul așteptat: ~35 trade-uri/lună → n=50 în ~6 săptămâni.

