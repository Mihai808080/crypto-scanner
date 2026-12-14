# SEARCH — lotul 3 — raport

## Rezumat

- **Variante încercate:** 1 în lotul 3; contor cumulativ al programului **65** (pornit de la 21).
- **Au trecut screening-ul MDE** (proiecție OOS ≥ 0.8× n necesar → au consumat OOS): **1 din 1**; 0 sub-powered anticipat, fără nicio cifră OOS calculată.
- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): 0.
- **Verdicte:** RESPINS: 1.
- **Acceptate la porțile standard** (înainte de multiplicitate): 0. **Câștigători după Holm–Bonferroni (m=1):** **0**.
- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): 0.03 la 1 ipoteze testate OOS; 0.03 la 1 (lot); 1.62 la 65 (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.
- **Candidat real pentru lane-ul exploratoriu: NU.** Nicio ipoteză nu a trecut porțile standard ȘI corecția de multiplicitate.

## Metodă

- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: `271b5b133d3f613d…`. Perioada: sfârșit 2026-12-14 00:00 UTC.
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
| MSS3 | 1h | taker | 356 | 0.89 | 278 | 1424 | 5.12× | 0.04 | nu | DA |

## Rezultate OOS (doar ipotezele care au consumat OOS)

| id | tf | model | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) | MDE_R(n) | p (bilateral) | CI jos Bonferroni (α/1) | Holm m=1 | Holm m=65 | verdict standard | verdict final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MSS3 | 1h | taker | 1434 | -0.051 | [-0.109; 0.007] | 0.87 | 59.1% | 88.69 | 0.066 | 0.0841 | -0.109 | nu | nu | RESPINS | **RESPINS** |

Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).

## Ipoteze fără OOS (sub-powered anticipat)

Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.

| id | nume | proiecție OOS | n necesar | raport | motiv principal |
|---|---|---|---|---|---|

## Detaliu MSS3 — MSS pe 1h din zona Fibonacci 0,68–0,70: picior 4h, MSS 1h

Proiecție 1424 vs realizat 1434 (necesar 278); purge 2, embargo 2.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 1434 | -0.051 | [-0.109; 0.007] | 0.87 | 59.1% | 88.69 |
| fold 1 (2024-07-20 → 2025-02-24) | 375 | -0.167 | [-0.266; -0.068] | 0.62 | 55.2% | 75.38 |
| fold 2 (2025-02-24 → 2025-10-01) | 348 | 0.101 | [-0.034; 0.236] | 1.30 | 64.9% | 11.95 |
| fold 3 (2025-10-01 → 2026-05-08) | 353 | -0.040 | [-0.172; 0.091] | 0.90 | 56.9% | 32.23 |
| fold 4 (2026-05-08 → 2026-12-14) | 358 | -0.088 | [-0.183; 0.008] | 0.76 | 59.8% | 34.28 |

- Costuri medii/trade (R): brut 0.001; fees −0.037; slippage −0.015; funding 0.000 (+ = încasat); net -0.051. Funding estimat (nu real) la 1434 din 1434 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-73.03≤0) din ΣR; expectancy fără top-5: -0.064 R. Ieșiri: PERIOD_END 2, STOP 518, TIME 57, TP 857. Durata mediană de deținere: 9.0 h.
- Semnale OOS: 9192, tranzacționate 1437; suprimări: bad_geometry 7569, cost 1, filter 7281, no_entry_bar 2, position_open 584.
- Per simbol (n / expectancy): BTC 117/0.09, ETH 134/-0.11, SOL 117/-0.01, DOGE 119/0.04, XRP 124/-0.10, ADA 124/-0.21, LINK 109/-0.01, AVAX 117/-0.02, DOT 124/-0.09, NEAR 116/-0.09, ARB 108/-0.00, LTC 125/-0.07.

## Multiplicitate

- N lot = 1; N cumulativ = 65. Familia Holm = lotul (1); ipotezele fără OOS au p = 1.
- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m=1) pentru ipotezele testate:

| rang | id | p | prag Holm | respins |
|---|---|---|---|---|
| 1 | MSS3 | 0.08415 | 0.05000 | nu |

- Fals-pozitive așteptate fără corecție: 0.03 (testate OOS), 0.03 (lot), 1.62 (cumulativ, dacă toate cele 65 ar fi fost testate OOS). Observat: 0 acceptate standard.

## Verdict față de porți (scrise în registru înainte de rezultate)

| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |
|---|---|---|---|---|---|---|
| MSS3 | eșuează | eșuează | trece | da | nu | RESPINS |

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

- *Fapt:* MSS3 (trigger 1h) e **mai puțin rău** decât MSS2 (trigger 15m): expectancy −0,051R vs −0,098R, brut ≈ 0,000R vs −0,022R, win-rate 59,1% vs 44,9%. Schimbarea de structură pe 1h filtrează o parte din zgomotul de 15m — direcția ipotezei lui Mihai e corectă.
- *Fapt:* dar brutul e **zero**, nu pozitiv: semnalul nu are avantaj, iar costurile (−0,052R: fees −0,037, slippage −0,015) produc rezultatul net negativ. CI95 [−0,109; +0,007] atinge zero doar la marginea superioară.
- *Fapt:* fold-urile sunt instabile: fold 2 = +0,101R, celelalte trei negative (−0,167 / −0,040 / −0,088). Un singur fold pozitiv din patru nu e o dovadă de regim favorabil, e varianță.
- *Presupunere (de verificat, nu concluzie):* treapta 15m → 1h a mișcat brutul de la −0,02 la 0,00. O treaptă următoare (MSS pe 4h, adică structură pe același timeframe cu piciorul) ar fi o ipoteză nouă (contor +1); dar cu brut zero la 1h, așteptarea rațională e că și 4h dă ≈0 brut, cu mult mai puține trade-uri (risc sub-powered). Decizia lui Mihai.

**Recomandare (decide Mihai):** MSS3 respins; nu intră în lane-ul forward. Familia MSS+retragere rămâne fără avantaj brut demonstrat pe orice trigger testat (15m: −0,02R brut; 1h: 0,00R brut).

