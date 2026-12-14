# SEARCH — lotul 5 — raport

## Rezumat

- **Variante încercate:** 3 în lotul 5; contor cumulativ al programului **72** (pornit de la 21).
- **Au trecut screening-ul MDE** (proiecție OOS ≥ 0.8× n necesar → au consumat OOS): **1 din 3**; 2 sub-powered anticipat, fără nicio cifră OOS calculată.
- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): 0.
- **Verdicte:** RESPINS: 1; SUB-POWERED ANTICIPAT (OOS neconsumat): 2.
- **Acceptate la porțile standard** (înainte de multiplicitate): 0. **Câștigători după Holm–Bonferroni (m=3):** **0**.
- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): 0.03 la 1 ipoteze testate OOS; 0.08 la 3 (lot); 1.80 la 72 (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.
- **Candidat real pentru lane-ul exploratoriu: NU.** Nicio ipoteză nu a trecut porțile standard ȘI corecția de multiplicitate.

## Metodă

- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: `14c1afa726d38473…`. Perioada: sfârșit 2026-12-14 00:00 UTC.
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
| MSS-L15 | 15m | maker | 465 | 1.90 | 1259 | 1860 | 1.48× | 0.07 | nu | DA |
| MSS-L1H | 1h | maker | 153 | 1.81 | 1141 | 612 | 0.54× | 0.07 | nu | nu |
| MSS-L4H | 4h | maker | 0 | 1.20 | 503 | 0 | 0.00× | 0.08 | nu | nu |

## Rezultate OOS (doar ipotezele care au consumat OOS)

| id | tf | model | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) | MDE_R(n) | p (bilateral) | CI jos Bonferroni (α/3) | Holm m=3 | Holm m=72 | verdict standard | verdict final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MSS-L15 | 15m | maker | 1602 | -0.123 | [-0.245; -0.002] | 0.86 | 20.4% | 231.31 | 0.133 | 0.0458 | -0.271 | nu | nu | RESPINS | **RESPINS** |

Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).

## Ipoteze fără OOS (sub-powered anticipat)

Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.

| id | nume | proiecție OOS | n necesar | raport | motiv principal |
|---|---|---|---|---|---|
| MSS-L1H | MSS 1h + intrare limit la 0,786 (armare 0,786) | 612 | 1141 | 0.54× | frecvență de semnal prea mică pentru +0,15R |
| MSS-L4H | MSS 4h + intrare limit la 0,786 (armare 0,786) | 0 | 503 | 0.00× | 0 trade-uri în antrenare (semnale suprimate de porți / date insuficiente) |

## Detaliu MSS-L15 — MSS 15m + intrare limit la 0,786 (armare 0,786) [MAKER]

Proiecție 1860 vs realizat 1602 (necesar 1259); purge 5, embargo 1.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 1602 | -0.123 | [-0.245; -0.002] | 0.86 | 20.4% | 231.31 |
| fold 1 (2024-07-20 → 2025-02-24) | 408 | -0.271 | [-0.477; -0.065] | 0.70 | 17.4% | 116.68 |
| fold 2 (2025-02-24 → 2025-10-01) | 418 | -0.135 | [-0.403; 0.133] | 0.85 | 19.1% | 94.75 |
| fold 3 (2025-10-01 → 2026-05-08) | 385 | -0.084 | [-0.356; 0.189] | 0.90 | 21.0% | 80.75 |
| fold 4 (2026-05-08 → 2026-12-14) | 391 | 0.004 | [-0.216; 0.225] | 1.01 | 24.3% | 43.54 |

- Costuri medii/trade (R): brut -0.034; fees −0.070; slippage −0.020; funding 0.000 (+ = încasat); net -0.123. Funding estimat (nu real) la 1602 din 1602 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-197.70≤0) din ΣR; expectancy fără top-5: -0.165 R. Ieșiri: PERIOD_END 3, STOP 1275, TP 324. Durata mediană de deținere: 6.2 h.
- Maker: semnale OOS fără fill 946; fill-uri: maker 1411, marketable 191.
- Semnale OOS: 9190, tranzacționate 1606; suprimări: bad_geometry 6119, cost 34, filter 6121, no_entry_bar 2, no_fill 946, position_open 1095.
- Per simbol (n / expectancy): BTC 137/-0.18, ETH 150/-0.04, SOL 134/0.00, DOGE 135/-0.16, XRP 129/-0.32, ADA 119/-0.05, LINK 132/0.11, AVAX 122/-0.27, DOT 134/0.31, NEAR 155/-0.21, ARB 108/-0.11, LTC 147/-0.55.

## Multiplicitate

- N lot = 3; N cumulativ = 72. Familia Holm = lotul (3); ipotezele fără OOS au p = 1.
- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m=3) pentru ipotezele testate:

| rang | id | p | prag Holm | respins |
|---|---|---|---|---|
| 1 | MSS-L15 | 0.04583 | 0.01667 | nu |

- Fals-pozitive așteptate fără corecție: 0.03 (testate OOS), 0.08 (lot), 1.80 (cumulativ, dacă toate cele 72 ar fi fost testate OOS). Observat: 0 acceptate standard.

## Verdict față de porți (scrise în registru înainte de rezultate)

| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |
|---|---|---|---|---|---|---|
| MSS-L15 | eșuează | eșuează | trece | da | nu | RESPINS |
| MSS-L1H | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.54×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| MSS-L4H | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.00×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |

## Limitări

- Maker: fee 0,02% e o presupunere neverificată; simularea de fill e conservatoare (trecere strictă) dar nu modelează coada de ordine.
- Funding: istoric MEXC real doar de la 2025-06-21; înainte, estimare marcată (rata mediană a simbolului). Ipotezele funding folosesc fereastra de 17 luni.
- 1m: fereastră de 2 luni (puțină istorie) — chiar dacă ar trece, n ar fi mic; 5m: 12 luni.
- Prețuri: bare spot Binance, execuție pe perp MEXC — paritatea a fost măsurată pe 30 de zile (tabel mai sus), nu pe toată perioada.
- Cele 12 simboluri sunt puternic corelate: CI cluster-zi corectează corelația în aceeași zi, nu pe orizonturi mai lungi.
- Ora sesiunii NY e fixă în UTC (fără DST). VWAP-ul e ancorat la ziua UTC.
- Statistica a fost pe σ din antrenare; ipotezele cu σ mare (trend 1d) cer mii de trade-uri pentru +0,15R — neatingibil cu 12 simboluri în 36 de luni.

## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* MSS-L15 (15m, limit la 0,786) e **mai rău** decât intrarea la MSS: −0,123R net (CI95 [−0,245; −0,002], n=1602) față de −0,098R (MSS2) și −0,051R (MSS3 pe 1h). Brut −0,034R: nici prețul mai bun de intrare nu creează avantaj.
- *Fapt:* win-rate-ul a căzut la 20,4% (1275 STOP vs 324 TP): geometria 3,7R (țintă la extrem, stop dincolo de origine) cere o reluare completă a piciorului, care se întâmplă rar după o retragere la 0,786.
- *Fapt:* 946 de semnale OOS nu s-au umplut niciodată (prețul nu s-a întors la 0,786) — iar cele umplute sunt selectate advers: limitul se umple tocmai când prețul cade înapoi prin zonă, adică momentum împotriva poziției. E selecția adversă clasică a intrărilor limit după confirmare.
- *Fapt:* MSS-L1H (proiecție 0,54×) și MSS-L4H (0 trade-uri) sunt sub-powered anticipat — OOS neconsumat, fără cifre. σ mare (1,8–1,9R) din geometria largă cere >1100 de trade-uri pentru +0,15R; limitul rar umplut pe 1h/4h nu le produce.
- *Presupunere (de verificat, nu concluzie):* intrarea limit la 0,786 după MSS cumpără exact mișcarea de eșec al MSS-ului. O scară DCA (0,5/0,618/0,786) ar distribui același risc pe trei niveluri — geometria medie se îmbunătățește (intrări mai devreme, preț mediu mai bun), dar selecția adversă rămâne de testat, nu de presupus.

**Recomandare (decide Mihai):** MSS-L15 respins; familia MSS rămâne fără avantaj brut pe orice intrare testată (la MSS: −0,02R brut pe 15m, 0,00R pe 1h; limit 0,786: −0,034R brut pe 15m). Următorul test rațional e scara DCA propusă de Mihai, ca lot nou pre-înregistrat.

