# SEARCH — lotul 2 — raport

## Rezumat

- **Variante încercate:** 2 în lotul 2; contor cumulativ al programului **64** (pornit de la 21).
- **Au trecut screening-ul MDE** (proiecție OOS ≥ 0.8× n necesar → au consumat OOS): **2 din 2**; 0 sub-powered anticipat, fără nicio cifră OOS calculată.
- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): 0.
- **Verdicte:** RESPINS: 2.
- **Acceptate la porțile standard** (înainte de multiplicitate): 0. **Câștigători după Holm–Bonferroni (m=2):** **0**.
- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): 0.05 la 2 ipoteze testate OOS; 0.05 la 2 (lot); 1.60 la 64 (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.
- **Candidat real pentru lane-ul exploratoriu: NU.** Nicio ipoteză nu a trecut porțile standard ȘI corecția de multiplicitate.

## Metodă

- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: `5daf29d15fe6d5ed…`. Perioada: sfârșit 2026-12-14 00:00 UTC.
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
| MSS1 | 15m | taker | 1054 | 1.25 | 543 | 4216 | 7.76× | 0.07 | nu | DA |
| MSS2 | 15m | taker | 804 | 1.21 | 514 | 3216 | 6.26× | 0.07 | nu | DA |

## Rezultate OOS (doar ipotezele care au consumat OOS)

| id | tf | model | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) | MDE_R(n) | p (bilateral) | CI jos Bonferroni (α/2) | Holm m=2 | Holm m=64 | verdict standard | verdict final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MSS1 | 15m | taker | 3914 | -0.098 | [-0.158; -0.038] | 0.83 | 45.4% | 409.81 | 0.056 | 0.0013 | -0.167 | respins (efect NEGATIV) | nu | RESPINS | **RESPINS** |
| MSS2 | 15m | taker | 3012 | -0.098 | [-0.160; -0.035] | 0.83 | 44.9% | 300.49 | 0.062 | 0.0022 | -0.169 | respins (efect NEGATIV) | nu | RESPINS | **RESPINS** |

Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).

## Ipoteze fără OOS (sub-powered anticipat)

Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.

| id | nume | proiecție OOS | n necesar | raport | motiv principal |
|---|---|---|---|---|---|

## Detaliu MSS1 — MSS după retragere 50% (video): picior 4h, MSS 15m

Proiecție 4216 vs realizat 3914 (necesar 543); purge 6, embargo 5.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 3914 | -0.098 | [-0.158; -0.038] | 0.83 | 45.4% | 409.81 |
| fold 1 (2024-07-20 → 2025-02-24) | 950 | -0.101 | [-0.218; 0.016] | 0.82 | 45.7% | 124.22 |
| fold 2 (2025-02-24 → 2025-10-01) | 966 | -0.093 | [-0.209; 0.023] | 0.85 | 43.3% | 94.87 |
| fold 3 (2025-10-01 → 2026-05-08) | 1020 | -0.083 | [-0.201; 0.036] | 0.86 | 45.1% | 105.34 |
| fold 4 (2026-05-08 → 2026-12-14) | 978 | -0.117 | [-0.245; 0.012] | 0.79 | 47.4% | 142.43 |

- Costuri medii/trade (R): brut -0.021; fees −0.055; slippage −0.022; funding 0.000 (+ = încasat); net -0.098. Funding estimat (nu real) la 3914 din 3914 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-384.20≤0) din ΣR; expectancy fără top-5: -0.107 R. Ieșiri: PERIOD_END 7, STOP 2046, TIME 152, TP 1709. Durata mediană de deținere: 8.0 h.
- Semnale OOS: 9192, tranzacționate 3922; suprimări: bad_geometry 3701, cost 55, filter 3544, position_open 1784.
- Per simbol (n / expectancy): BTC 297/-0.13, ETH 355/-0.10, SOL 328/-0.14, DOGE 345/-0.12, XRP 336/-0.14, ADA 337/-0.15, LINK 311/-0.04, AVAX 315/-0.06, DOT 307/0.00, NEAR 329/-0.08, ARB 307/-0.02, LTC 347/-0.16.

## Detaliu MSS2 — MSS din zona Fibonacci 0,68–0,70 (Mihai): picior 4h, MSS 15m

Proiecție 3216 vs realizat 3012 (necesar 514); purge 5, embargo 3.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 3012 | -0.098 | [-0.160; -0.035] | 0.83 | 44.9% | 300.49 |
| fold 1 (2024-07-20 → 2025-02-24) | 725 | -0.170 | [-0.276; -0.065] | 0.72 | 41.9% | 126.36 |
| fold 2 (2025-02-24 → 2025-10-01) | 763 | -0.056 | [-0.172; 0.061] | 0.90 | 45.5% | 59.19 |
| fold 3 (2025-10-01 → 2026-05-08) | 773 | -0.108 | [-0.246; 0.030] | 0.82 | 42.7% | 103.36 |
| fold 4 (2026-05-08 → 2026-12-14) | 751 | -0.061 | [-0.197; 0.076] | 0.89 | 49.5% | 80.75 |

- Costuri medii/trade (R): brut -0.022; fees −0.054; slippage −0.022; funding 0.000 (+ = încasat); net -0.098. Funding estimat (nu real) la 3012 din 3012 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-294.72≤0) din ΣR; expectancy fără top-5: -0.110 R. Ieșiri: PERIOD_END 5, STOP 1591, TIME 128, TP 1288. Durata mediană de deținere: 8.2 h.
- Semnale OOS: 9193, tranzacționate 3017; suprimări: bad_geometry 5202, cost 35, filter 5104, no_entry_bar 1, position_open 1281.
- Per simbol (n / expectancy): BTC 233/-0.09, ETH 273/-0.05, SOL 248/-0.12, DOGE 252/-0.12, XRP 260/-0.10, ADA 263/-0.19, LINK 235/-0.01, AVAX 244/-0.10, DOT 243/-0.07, NEAR 256/-0.10, ARB 240/-0.00, LTC 265/-0.20.

## Multiplicitate

- N lot = 2; N cumulativ = 64. Familia Holm = lotul (2); ipotezele fără OOS au p = 1.
- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m=2) pentru ipotezele testate:

| rang | id | p | prag Holm | respins |
|---|---|---|---|---|
| 1 | MSS1 | 0.00131 | 0.02500 | da (efect NEGATIV) |
| 2 | MSS2 | 0.00223 | 0.05000 | da (efect NEGATIV) |

- Fals-pozitive așteptate fără corecție: 0.05 (testate OOS), 0.05 (lot), 1.60 (cumulativ, dacă toate cele 64 ar fi fost testate OOS). Observat: 0 acceptate standard.

## Verdict față de porți (scrise în registru înainte de rezultate)

| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |
|---|---|---|---|---|---|---|
| MSS1 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |
| MSS2 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |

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

- *Fapt:* ambele variante MSS sunt **negative chiar înainte de costuri** (brut ≈ −0,02R/trade); costurile (fees ≈ −0,055R, slippage ≈ −0,022R) adâncesc pierderea la −0,098R net. Nu e un efect de cost: semnalul însuși nu are avantaj brut pe aceste date.
- *Fapt:* toate cele 4 fold-uri OOS sunt negative pentru ambele variante, iar per simbol niciunul nu e pozitiv (cel mai bun: DOT 0,00R la MSS1, ARB 0,00R la MSS2). Zona mai adâncă (MSS2, 0,68–0,70) nu îmbunătățește nimic față de 50% (MSS1): expectancy identică (−0,098R), mai puține trade-uri.
- *Fapt:* ieșirile sunt dominate de stop (MSS1: 2046 STOP vs 1709 TP) — după MSS, prețul revine sub minimul retragerii mai des decât ajunge la maximul piciorului. Win-rate ~45% cu TP la ~1–1,5R tipic nu acoperă pierderile.
- *Presupunere (de verificat, nu concluzie):* MSS-ul pe 15m după retragere prinde mai degrabă continuarea corecției decât reversarea — structura mică se schimbă des în zgomot. O variantă cu MSS pe 1h sau cu confirmare de deplasare ar fi o ipoteză nouă (contor +1), nu o reparație a acesteia.

**Recomandare (decide Mihai):** familia MSS+retragere pe 15m se închide cu dovadă negativă tare (n≈3900/3000, CI integral sub zero). Nu intră în lane-ul forward. Dacă se mai încearcă ceva din familia SMC, doar ca ipoteză nouă pre-înregistrată, cu mecanism diferit declarat.

