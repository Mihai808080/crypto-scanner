# SEARCH — lotul 8 — raport

## Rezumat

- **Variante încercate:** 3 în lotul 8; contor cumulativ al programului **78** (pornit de la 21).
- **Au trecut screening-ul MDE** (proiecție OOS ≥ 0.8× n necesar → au consumat OOS): **3 din 3**; 0 sub-powered anticipat, fără nicio cifră OOS calculată.
- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): 0.
- **Verdicte:** CÂȘTIGĂTOR (lane exploratoriu): 3.
- **Acceptate la porțile standard** (înainte de multiplicitate): 3 (DW1, DW2, DW3). **Câștigători după Holm–Bonferroni (m=3):** **3** (DW1, DW2, DW3).
- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): 0.08 la 3 ipoteze testate OOS; 0.08 la 3 (lot); 1.95 la 78 (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.
- **Candidat pentru lane-ul exploratoriu v2 (sizing 0, jurnal forward, porți PB6-live):** DW1, DW2, DW3. Rămâne o ipoteză: nicio cifră de aici nu justifică bani reali.

## Metodă

- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: `4f6cc78f395199a6…`. Perioada: sfârșit 2026-12-16 00:00 UTC.
- Comenzi: `python3 -m backtests.search.run --stage registry|mde|oos` (vezi `backtests/search/README.md`). Etapa `oos` refuză fără registru + MDE, verifică sha256 registru, amprentele datelor și reproducerea n de antrenare per ipoteză.
- Convenții: entry executabil, SL-first, funding taxat, costuri complete, walk-forward purged 5 blocuri, CI95 cluster-zi, porți PB2–PB6 + Holm–Bonferroni (vezi registru).
- Date (sursă, nr. bare, goluri față de pasul nominal, per timeframe):

| tf | simboluri | bare totale | surse | goluri (Σ) |
|---|---|---|---|---|
| 4h | 12 | 88512 | binance_spot | 0 |
| 1h | 12 | 325248 | binance_spot | 0 |

- Acces la surse (403/451/erori), fapte verificate: niciun eveniment înregistrat.

## Screening MDE (blocul de antrenare; `SEARCH-mde.json`, comis înainte de OOS)

n necesar = max(100, ((z₀,₉₇₅+z₀,₈₀)·σ/0,15)²). Consumă OOS dacă proiecția ≥ 0,8 × n necesar.

| id | tf | model | n antrenare | σ (R) | n necesar | proiecție OOS | raport | cost_R median (măsurat) | structural | consumă OOS |
|---|---|---|---|---|---|---|---|---|---|---|
| DW1 | 1h | maker | 459 | 0.85 | 254 | 1836 | 7.23× | 0.03 | nu | DA |
| DW2 | 1h | maker | 170 | 1.28 | 575 | 680 | 1.18× | 0.07 | nu | DA |
| DW3 | 1h | maker | 254 | 1.13 | 449 | 1016 | 2.26× | 0.05 | nu | DA |

## Rezultate OOS (doar ipotezele care au consumat OOS)

| id | tf | model | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) | MDE_R(n) | p (bilateral) | CI jos Bonferroni (α/3) | Holm m=3 | Holm m=78 | verdict standard | verdict final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DW1 | 1h | maker | 1738 | 0.061 | [0.006; 0.116] | 1.17 | 52.8% | 20.86 | 0.057 | 0.0286 | -0.006 | respins | nu | ACCEPTAT | **CÂȘTIGĂTOR (lane exploratoriu)** |
| DW2 | 1h | maker | 696 | 0.176 | [0.064; 0.288] | 1.39 | 51.9% | 19.18 | 0.136 | 0.0021 | 0.040 | respins | nu | ACCEPTAT | **CÂȘTIGĂTOR (lane exploratoriu)** |
| DW3 | 1h | maker | 994 | 0.162 | [0.068; 0.257] | 1.38 | 50.9% | 17.38 | 0.101 | 0.0008 | 0.047 | respins | nu | ACCEPTAT | **CÂȘTIGĂTOR (lane exploratoriu)** |

Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).

## Ipoteze fără OOS (sub-powered anticipat)

Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.

| id | nume | proiecție OOS | n necesar | raport | motiv principal |
|---|---|---|---|---|---|

## Detaliu DW1 — Scară DCA 1h mai puțin adâncă: 0,382/0,5/0,618 (1/2/3), armare 0,618 [MAKER]

Proiecție 1836 vs realizat 1738 (necesar 254); purge 1, embargo 13.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 1738 | 0.061 | [0.006; 0.116] | 1.17 | 52.8% | 20.86 |
| fold 1 (2024-07-22 → 2025-02-26) | 451 | 0.070 | [-0.034; 0.174] | 1.21 | 54.8% | 20.86 |
| fold 2 (2025-02-26 → 2025-10-03) | 427 | 0.079 | [-0.032; 0.191] | 1.25 | 52.2% | 12.30 |
| fold 3 (2025-10-03 → 2026-05-10) | 422 | 0.049 | [-0.084; 0.182] | 1.13 | 50.0% | 17.80 |
| fold 4 (2026-05-10 → 2026-12-16) | 438 | 0.046 | [-0.045; 0.137] | 1.13 | 54.1% | 16.74 |

- Costuri medii/trade (R): brut 0.098; fees −0.029; slippage −0.008; funding -0.000 (+ = încasat); net 0.061. Funding estimat (nu real) la 1738 din 1738 trade-uri.
- Top-5 trade-uri = 20.0% din ΣR; expectancy fără top-5: 0.049 R. Ieșiri: INVALID 4, STOP 472, SUPERSEDED 579, TP 683. Durata mediană de deținere: 11.0 h.
- Maker: semnale OOS fără fill 490; fill-uri: ladder 1738.
- Semnale OOS: 9204, tranzacționate 1752; suprimări: bad_geometry 6959, filter 6959, no_entry_bar 2, no_fill 490, position_open 1.
- Per simbol (n / expectancy): BTC 151/0.01, ETH 161/-0.01, SOL 131/0.16, DOGE 149/0.10, XRP 167/0.04, ADA 144/-0.06, LINK 134/0.13, AVAX 134/0.14, DOT 138/0.02, NEAR 142/0.04, ARB 143/0.12, LTC 144/0.07.

## Detaliu DW2 — Scară DCA 1h cu patru niveluri: 0,5/0,618/0,786/0,886 (1/2/3/4), armare 0,886 [MAKER]

Proiecție 680 vs realizat 696 (necesar 575); purge 1, embargo 5.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 696 | 0.176 | [0.064; 0.288] | 1.39 | 51.9% | 19.18 |
| fold 1 (2024-07-22 → 2025-02-26) | 169 | 0.235 | [-0.004; 0.475] | 1.54 | 54.4% | 8.01 |
| fold 2 (2025-02-26 → 2025-10-03) | 166 | 0.183 | [-0.020; 0.386] | 1.45 | 54.8% | 11.33 |
| fold 3 (2025-10-03 → 2026-05-10) | 177 | 0.218 | [-0.045; 0.481] | 1.45 | 46.3% | 19.18 |
| fold 4 (2026-05-10 → 2026-12-16) | 184 | 0.076 | [-0.117; 0.268] | 1.16 | 52.2% | 15.23 |

- Costuri medii/trade (R): brut 0.239; fees −0.049; slippage −0.013; funding -0.000 (+ = încasat); net 0.176. Funding estimat (nu real) la 696 din 696 trade-uri.
- Top-5 trade-uri = 19.5% din ΣR; expectancy fără top-5: 0.143 R. Ieșiri: INVALID 3, STOP 267, SUPERSEDED 194, TP 232. Durata mediană de deținere: 10.0 h.
- Maker: semnale OOS fără fill 217; fill-uri: ladder 696.
- Semnale OOS: 9202, tranzacționate 702; suprimări: bad_geometry 8275, cost 7, filter 8275, no_fill 217, position_open 3.
- Per simbol (n / expectancy): BTC 63/0.03, ETH 73/0.11, SOL 55/0.44, DOGE 55/0.43, XRP 55/-0.30, ADA 60/0.13, LINK 53/0.22, AVAX 52/0.40, DOT 58/0.23, NEAR 63/0.02, ARB 51/0.29, LTC 58/0.20.

## Detaliu DW3 — Scară DCA 1h cu ponderi grele la adâncime: 0,5/0,618/0,786 (1/2/5), armare 0,786 [MAKER]

Proiecție 1016 vs realizat 994 (necesar 449); purge 1, embargo 6.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 994 | 0.162 | [0.068; 0.257] | 1.38 | 50.9% | 17.38 |
| fold 1 (2024-07-22 → 2025-02-26) | 249 | 0.138 | [-0.047; 0.324] | 1.32 | 49.4% | 12.16 |
| fold 2 (2025-02-26 → 2025-10-03) | 234 | 0.147 | [-0.035; 0.328] | 1.36 | 52.6% | 11.13 |
| fold 3 (2025-10-03 → 2026-05-10) | 259 | 0.220 | [0.012; 0.429] | 1.52 | 49.4% | 14.87 |
| fold 4 (2026-05-10 → 2026-12-16) | 252 | 0.141 | [-0.039; 0.321] | 1.32 | 52.4% | 17.38 |

- Costuri medii/trade (R): brut 0.215; fees −0.041; slippage −0.011; funding -0.000 (+ = încasat); net 0.162. Funding estimat (nu real) la 994 din 994 trade-uri.
- Top-5 trade-uri = 13.3% din ΣR; expectancy fără top-5: 0.142 R. Ieșiri: INVALID 4, STOP 357, SUPERSEDED 299, TP 334. Durata mediană de deținere: 10.0 h.
- Maker: semnale OOS fără fill 377; fill-uri: ladder 994.
- Semnale OOS: 9203, tranzacționate 1001; suprimări: bad_geometry 7820, cost 3, filter 7820, no_entry_bar 1, no_fill 377, position_open 3.
- Per simbol (n / expectancy): BTC 91/0.10, ETH 98/0.15, SOL 73/0.48, DOGE 85/0.30, XRP 84/-0.15, ADA 82/0.03, LINK 74/0.20, AVAX 78/0.25, DOT 86/0.15, NEAR 87/0.08, ARB 77/0.33, LTC 79/0.10.

## Comparație decisivă vs DCA-1H singur (aceleași fold-uri OOS)

Referința = DCA-1H cu regulile lotului 6 (fără poartă), simulată pe aceeași fereastră și aceleași granițe de fold (2024-07-22 → 2026-12-16, 877 zile OOS). Nu e o variantă nouă: nu intră în contor, Holm sau verdict. Criteriu (scris înainte): o variantă e „mai bună decât DCA-1H” doar dacă expectancy depășește referința ȘI ΣR/lună nu scade sub referință (regula lotului 7); ambele condiții raportate explicit, agregat și pe fold-uri.

| set | n | expectancy R net | CI95 cluster-zi | ΣR total | R/lună | maxDD (R) | armări OOS | suprimate de poartă | rata suprimării |
|---|---|---|---|---|---|---|---|---|---|
| DCA-1H singur (referință) | 996 | 0.129 | [0.039; 0.220] | 128.96 | 4.48 | 17.71 | 1383 | 0 | 0.0% |
| DW1 | 1738 | 0.061 | [0.006; 0.116] | 106.27 | 3.69 | 20.86 | 2245 | 0 | 0.0% |
| DW2 | 696 | 0.176 | [0.064; 0.288] | 122.64 | 4.26 | 19.18 | 927 | 0 | 0.0% |
| DW3 | 994 | 0.162 | [0.068; 0.257] | 161.49 | 5.61 | 17.38 | 1383 | 0 | 0.0% |

Pe fold-uri (n / expectancy / ΣR):

| fold | DCA-1H | DW1 | DW2 | DW3 |
|---|---|---|---|---|
| 1 (2024-07-22 → 2025-02-26) | 249 / 0.105 / 26.02 | 451 / 0.070 / 31.53 | 169 / 0.235 / 39.78 | 249 / 0.138 / 34.48 |
| 2 (2025-02-26 → 2025-10-03) | 234 / 0.122 / 28.60 | 427 / 0.079 / 33.94 | 166 / 0.183 / 30.38 | 234 / 0.147 / 34.36 |
| 3 (2025-10-03 → 2026-05-10) | 260 / 0.187 / 48.51 | 422 / 0.049 / 20.79 | 177 / 0.218 / 38.56 | 259 / 0.220 / 57.06 |
| 4 (2026-05-10 → 2026-12-16) | 253 / 0.102 / 25.82 | 438 / 0.046 / 20.00 | 184 / 0.076 / 13.93 | 252 / 0.141 / 35.59 |

Condițiile criteriului (variantă vs referință): (1) expectancy peste referință; (2) R/lună nu sub referință; „mai bună” = ambele.

| variantă | set | (1) expectancy > ref | (2) R/lună ≥ ref | ambele |
|---|---|---|---|---|
| DW1 | OOS agregat | 0.061 vs 0.129: nu | 3.69 vs 4.48: nu | nu |
| DW1 | fold 1 | 0.070 vs 0.105: nu | 4.38 vs 3.61: DA | nu |
| DW1 | fold 2 | 0.079 vs 0.122: nu | 4.71 vs 3.97: DA | nu |
| DW1 | fold 3 | 0.049 vs 0.187: nu | 2.89 vs 6.74: nu | nu |
| DW1 | fold 4 | 0.046 vs 0.102: nu | 2.78 vs 3.59: nu | nu |
| DW2 | OOS agregat | 0.176 vs 0.129: DA | 4.26 vs 4.48: nu | nu |
| DW2 | fold 1 | 0.235 vs 0.105: DA | 5.52 vs 3.61: DA | DA |
| DW2 | fold 2 | 0.183 vs 0.122: DA | 4.22 vs 3.97: DA | DA |
| DW2 | fold 3 | 0.218 vs 0.187: DA | 5.35 vs 6.74: nu | nu |
| DW2 | fold 4 | 0.076 vs 0.102: nu | 1.93 vs 3.59: nu | nu |
| DW3 | OOS agregat | 0.162 vs 0.129: DA | 5.61 vs 4.48: DA | DA |
| DW3 | fold 1 | 0.138 vs 0.105: DA | 4.79 vs 3.61: DA | DA |
| DW3 | fold 2 | 0.147 vs 0.122: DA | 4.77 vs 3.97: DA | DA |
| DW3 | fold 3 | 0.220 vs 0.187: DA | 7.92 vs 6.74: DA | DA |
| DW3 | fold 4 | 0.141 vs 0.102: DA | 4.94 vs 3.59: DA | DA |

## Multiplicitate

- N lot = 3; N cumulativ = 78. Familia Holm = lotul (3); ipotezele fără OOS au p = 1.
- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m=3) pentru ipotezele testate:

| rang | id | p | prag Holm | respins |
|---|---|---|---|---|
| 1 | DW3 | 0.00076 | 0.01667 | da |
| 2 | DW2 | 0.00208 | 0.02500 | da |
| 3 | DW1 | 0.02859 | 0.05000 | da |

- Fals-pozitive așteptate fără corecție: 0.08 (testate OOS), 0.08 (lot), 1.95 (cumulativ, dacă toate cele 78 ar fi fost testate OOS). Observat: 3 acceptate standard.

## Verdict față de porți (scrise în registru înainte de rezultate)

| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |
|---|---|---|---|---|---|---|
| DW1 | trece | trece | trece | da | respins | CÂȘTIGĂTOR (lane exploratoriu) |
| DW2 | trece | trece | trece | da | respins | CÂȘTIGĂTOR (lane exploratoriu) |
| DW3 | trece | trece | trece | da | respins | CÂȘTIGĂTOR (lane exploratoriu) |

## Limitări

- Maker: fee 0,02% e o presupunere neverificată; simularea de fill e conservatoare (trecere strictă) dar nu modelează coada de ordine.
- Funding: istoric MEXC real doar de la 2025-06-21; înainte, estimare marcată (rata mediană a simbolului). Ipotezele funding folosesc fereastra de 17 luni.
- 1m: fereastră de 2 luni (puțină istorie) — chiar dacă ar trece, n ar fi mic; 5m: 12 luni.
- Prețuri: bare spot Binance, execuție pe perp MEXC — paritatea a fost măsurată pe 30 de zile (tabel mai sus), nu pe toată perioada.
- Cele 12 simboluri sunt puternic corelate: CI cluster-zi corectează corelația în aceeași zi, nu pe orizonturi mai lungi.
- Ora sesiunii NY e fixă în UTC (fără DST). VWAP-ul e ancorat la ziua UTC.
- Statistica a fost pe σ din antrenare; ipotezele cu σ mare (trend 1d) cer mii de trade-uri pentru +0,15R — neatingibil cu 12 simboluri în 36 de luni.


## Limitări specifice lotului 8

- **OOS-ul nu e independent de loturile 6–7.** Fereastra lotului 8 (sfârșit 2026-12-16) se suprapune aproape integral cu OOS-ul în care DCA-1H a fost deja găsit câștigător (lotul 6) și re-măsurat (lotul 7). Variantele DW sunt deformări ale aceluiași sistem, alese *după* ce se știa că DCA-1H funcționează pe aceste date. Selecția a fost doar pe putere și mecanism (fără cifre de performanță), dar regiunea parametrilor a fost aleasă știind că punctul central e câștigător — deci rezultatul e o **analiză de sensibilitate** a scării, nu o confirmare independentă.
- **Corelație puternică cu referința.** DW3 are exact aceleași armări ca DCA-1H (1383) și aproape aceleași trade-uri (994 vs 996): diferă doar ponderile umplerilor. DW1/DW2 schimbă armarea (0,618 / 0,886), deci și setul de trade-uri, dar pe aceleași picioare și MSS. Cele trei p-valori nu sunt teste independente.
- **Comparația în R presupune același risc pe trade (1R).** R-ul scării e media ponderată pe risc (Σ w·risc·R / Σ w·risc); compararea expectancy/ΣR între ponderări diferite e corectă doar la sizing de 1R pe trade (convenția programului). La sizing pe unități fixe, comparația s-ar schimba.
- Diferențele variantă − DCA-1H nu au test statistic pereche (nepre-înregistrat): comparația e descriptivă, cum cere brief-ul.
- Funding estimat pe toate trade-urile (date spot); σ de antrenare depinde de fereastra mobilă a funding-ului MEXC (notat la loturile 7–8). Paritatea spot–perp nu a fost măsurată în acest lot (doar 1h/4h încărcate).

## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Verdict formal:** DW1, DW2 și DW3 — CÂȘTIGĂTOR (lane exploratoriu) la porțile standard + Holm pe lot (m=3). **Niciuna** nu supraviețuiește sensibilității cumulative (m=78: pragul cel mai strict 0,05/78 ≈ 0,00064; cea mai mică p = 0,00076, DW3).

**Comparația decisivă (criteriu pre-înregistrat: expectancy > DCA-1H ȘI R/lună ≥ DCA-1H):**

- *Fapt:* **DW3 (ponderi 1/2/5)** e singura variantă care îndeplinește criteriul: +0,162R vs +0,129R, 5,61 vs 4,48 R/lună, maxDD 17,38 vs 17,71 — și îl îndeplinește în **toate cele 4 fold-uri**, pe ambele condiții. Aceleași armări și umpleri ca DCA-1H: diferența vine doar din mutarea greutății spre 0,786.
- *Fapt:* **DW2 (patru niveluri, armare 0,886)** are expectancy mai mare (+0,176R) dar R/lună mai mic (4,26 vs 4,48), maxDD 19,18 — **nu** îndeplinește criteriul agregat (condiția 2 cade); pe fold-uri: ambele condiții în 1–2, nu în 3–4. Armează mai rar (927 vs 1383 armări OOS): fiecare trade e mai bun, dar sunt mai puține.
- *Fapt:* **DW1 (scară mai puțin adâncă)** e sub DCA-1H pe ambele condiții agregat (+0,061R, 3,69 R/lună, maxDD 20,86); expectancy sub referință în toate fold-urile. Mai multe trade-uri (1738), fiecare mai slab: costurile mănâncă o parte mai mare (brut +0,098R).
- *Fapt:* ordinea DW1 < DCA-1H < DW3/DW2 pe expectancy e consistentă cu mecanismul declarat: cu cât greutatea stă mai adânc (aproape de stop, departe de țintă), cu atât R-ul pe trade e mai mare; cu cât armarea e mai adâncă, cu atât sunt mai puține trade-uri.
- *Avertisment onest:* toate trei sunt deformări ale lui DCA-1H pe date pe care DCA-1H era deja cunoscut câștigător; cu 78 de variante încercate, ~1,95 fals-pozitive sunt așteptate sub ipoteza nulă, iar niciuna nu trece m=78. Ce arată lotul e că rezultatul DCA-1H nu e un vârf îngust al geometriei scării (vecinii lui sunt și ei pozitivi) și că ponderarea spre 0,786 îl îmbunătățește pe aceste date — nu că DW3 are edge confirmat.

**Implicații (decide Mihai):** DW3 e candidatul natural pentru un lane exploratoriu nou, separat, pe hârtie (sizing 0, jurnal propriu, porți n≥50 + P(edge>0)≥0,90), alături de DCA1H — **nu** în locul lui și fără a se amesteca în verdictul DCA1H. Pentru că DW3 are aceleași armări ca DCA1H, un lane paralel ar produce o comparație directă forward pe aceleași setup-uri (diferă doar ponderile). DW2 nu trece criteriul comparativ; DW1 nu e mai bun decât DCA-1H. Nicio cifră de aici nu justifică bani reali.

## Jurnale de semnale (necomise, ca la loturile anterioare)

sha256 pe conținutul CSV necomprimat (antet + rânduri; independent de gzip), din `--stage oos --lot 8`:

| id | rânduri | sha256 |
|---|---|---|
| DW1 | 11598 | `fd5575fd1314ea03990639614b834720d9ae820be30678d2707f66d45a26e3ad` |
| DW2 | 11598 | `670e8e02a6af37408b4327197ebbab9f3a3c2e5483d54986efaa3b24e7339c17` |
| DW3 | 11599 | `c5ac884691055e19922e087fe08ab5324cd5d663e50405cf73c4e6cc58e8e3e7` |
