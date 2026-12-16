# SEARCH — lotul 7 — raport

## Rezumat

- **Variante încercate:** 3 în lotul 7; contor cumulativ al programului **75** (pornit de la 21).
- **Au trecut screening-ul MDE** (proiecție OOS ≥ 0.8× n necesar → au consumat OOS): **1 din 3**; 2 sub-powered anticipat, fără nicio cifră OOS calculată.
- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): 0.
- **Verdicte:** RESPINS: 1; SUB-POWERED ANTICIPAT (OOS neconsumat): 2.
- **Acceptate la porțile standard** (înainte de multiplicitate): 0. **Câștigători după Holm–Bonferroni (m=3):** **0**.
- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): 0.03 la 1 ipoteze testate OOS; 0.08 la 3 (lot); 1.88 la 75 (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.
- **Candidat real pentru lane-ul exploratoriu: NU.** Nicio ipoteză nu a trecut porțile standard ȘI corecția de multiplicitate.

## Metodă

- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: `00bc8a2bdedab50d…`. Perioada: sfârșit 2026-12-16 00:00 UTC.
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
| CF1 | 1h | maker | 52 | 1.24 | 535 | 208 | 0.39× | 0.05 | nu | nu |
| CF2 | 1h | maker | 10 | 1.20 | 503 | 40 | 0.08× | 0.05 | nu | nu |
| CF3 | 1h | maker | 135 | 1.11 | 431 | 540 | 1.25× | 0.05 | nu | DA |

## Rezultate OOS (doar ipotezele care au consumat OOS)

| id | tf | model | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) | MDE_R(n) | p (bilateral) | CI jos Bonferroni (α/3) | Holm m=3 | Holm m=75 | verdict standard | verdict final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CF3 | 1h | maker | 500 | 0.067 | [-0.058; 0.192] | 1.15 | 47.8% | 30.29 | 0.139 | 0.2940 | -0.086 | nu | nu | RESPINS | **RESPINS** |

Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).

## Ipoteze fără OOS (sub-powered anticipat)

Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.

| id | nume | proiecție OOS | n necesar | raport | motiv principal |
|---|---|---|---|---|---|
| CF1 | Confluență de stare: DCA-1H doar cu poziție PB6 deschisă în aceeași direcție | 208 | 535 | 0.39× | frecvență de semnal prea mică pentru +0,15R |
| CF2 | Confluență de eveniment 24h: DCA-1H doar după breakout PB6 (ema_ok) în aceeași direcție | 40 | 503 | 0.08× | frecvență de semnal prea mică pentru +0,15R |

## Detaliu CF3 — Confluență de eveniment 7 zile: DCA-1H doar după breakout PB6 (ema_ok) în aceeași direcție [MAKER]

Proiecție 540 vs realizat 500 (necesar 431); purge 1, embargo 1.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 500 | 0.067 | [-0.058; 0.192] | 1.15 | 47.8% | 30.29 |
| fold 1 (2024-07-22 → 2025-02-26) | 132 | -0.058 | [-0.319; 0.203] | 0.89 | 43.9% | 30.29 |
| fold 2 (2025-02-26 → 2025-10-03) | 116 | 0.034 | [-0.201; 0.270] | 1.08 | 49.1% | 11.09 |
| fold 3 (2025-10-03 → 2026-05-10) | 140 | 0.242 | [-0.019; 0.502] | 1.60 | 50.7% | 7.06 |
| fold 4 (2026-05-10 → 2026-12-16) | 112 | 0.029 | [-0.217; 0.274] | 1.06 | 47.3% | 13.10 |

- Costuri medii/trade (R): brut 0.123; fees −0.043; slippage −0.012; funding -0.001 (+ = încasat); net 0.067. Funding estimat (nu real) la 500 din 500 trade-uri.
- Top-5 trade-uri = 47.0% din ΣR; expectancy fără top-5: 0.036 R. Ieșiri: INVALID 2, STOP 185, SUPERSEDED 156, TP 157. Durata mediană de deținere: 11.0 h.
- Maker: semnale OOS fără fill 184; fill-uri: ladder 500.
- Semnale OOS: 9203, tranzacționate 502; suprimări: bad_geometry 7820, confluence_gate 696, cost 1, filter 7820, no_entry_bar 1, no_fill 184.
- Per simbol (n / expectancy): BTC 45/-0.02, ETH 47/0.18, SOL 44/0.50, DOGE 42/0.11, XRP 45/-0.17, ADA 39/-0.15, LINK 32/0.04, AVAX 42/0.09, DOT 40/0.07, NEAR 45/0.04, ARB 37/0.19, LTC 42/-0.08.

## Comparație decisivă vs DCA-1H singur (aceleași fold-uri OOS)

Referința = DCA-1H cu regulile lotului 6 (fără poartă), simulată pe aceeași fereastră și aceleași granițe de fold (2024-07-22 → 2026-12-16, 877 zile OOS). Nu e o variantă nouă: nu intră în contor, Holm sau verdict. Criteriu (scris înainte): îmbunătățire reală = expectancy peste referință fără prăbușirea ΣR/lună; doar media mai mare cu ΣR/lună mult mai mic = filtru care taie ocazii, nu edge adăugat.

| set | n | expectancy R net | CI95 cluster-zi | ΣR total | R/lună | maxDD (R) | armări OOS | suprimate de poartă | rata suprimării |
|---|---|---|---|---|---|---|---|---|---|
| DCA-1H singur (referință) | 996 | 0.129 | [0.039; 0.220] | 128.96 | 4.48 | 17.71 | 1383 | 0 | 0.0% |
| CF1 | — | SUB-POWERED ANTICIPAT: nicio cifră OOS calculată | — | — | — | — | — | — | — |
| CF2 | — | SUB-POWERED ANTICIPAT: nicio cifră OOS calculată | — | — | — | — | — | — | — |
| CF3 | 500 | 0.067 | [-0.058; 0.192] | 33.37 | 1.16 | 30.29 | 1383 | 696 | 50.3% |

Pe fold-uri (n / expectancy / ΣR):

| fold | DCA-1H | CF3 |
|---|---|---|
| 1 (2024-07-22 → 2025-02-26) | 249 / 0.105 / 26.02 | 132 / -0.058 / -7.66 |
| 2 (2025-02-26 → 2025-10-03) | 234 / 0.122 / 28.60 | 116 / 0.034 / 3.99 |
| 3 (2025-10-03 → 2026-05-10) | 260 / 0.187 / 48.51 | 140 / 0.242 / 33.85 |
| 4 (2026-05-10 → 2026-12-16) | 253 / 0.102 / 25.82 | 112 / 0.029 / 3.19 |

## Multiplicitate

- N lot = 3; N cumulativ = 75. Familia Holm = lotul (3); ipotezele fără OOS au p = 1.
- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m=3) pentru ipotezele testate:

| rang | id | p | prag Holm | respins |
|---|---|---|---|---|
| 1 | CF3 | 0.29402 | 0.01667 | nu |

- Fals-pozitive așteptate fără corecție: 0.03 (testate OOS), 0.08 (lot), 1.88 (cumulativ, dacă toate cele 75 ar fi fost testate OOS). Observat: 0 acceptate standard.

## Verdict față de porți (scrise în registru înainte de rezultate)

| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |
|---|---|---|---|---|---|---|
| CF1 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.39×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| CF2 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.08×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| CF3 | eșuează | eșuează | trece | da | nu | RESPINS |

## Limitări

- Maker: fee 0,02% e o presupunere neverificată; simularea de fill e conservatoare (trecere strictă) dar nu modelează coada de ordine.
- Funding: istoric MEXC real doar de la 2025-06-21; înainte, estimare marcată (rata mediană a simbolului). Ipotezele funding folosesc fereastra de 17 luni.
- 1m: fereastră de 2 luni (puțină istorie) — chiar dacă ar trece, n ar fi mic; 5m: 12 luni.
- Prețuri: bare spot Binance, execuție pe perp MEXC — paritatea a fost măsurată pe 30 de zile (tabel mai sus), nu pe toată perioada.
- Cele 12 simboluri sunt puternic corelate: CI cluster-zi corectează corelația în aceeași zi, nu pe orizonturi mai lungi.
- Ora sesiunii NY e fixă în UTC (fără DST). VWAP-ul e ancorat la ziua UTC.
- Statistica a fost pe σ din antrenare; ipotezele cu σ mare (trend 1d) cer mii de trade-uri pentru +0,15R — neatingibil cu 12 simboluri în 36 de luni.


## Limitări specifice lotului 7

- Paritatea spot–perp nu a fost măsurată în acest lot (s-au încărcat doar 1h și 4h, fără M15); ultima măsurare e cea din loturile anterioare.
- Funding: API-ul MEXC păstrează doar ~1.620 de settle-uri (acum de la 2025-06-24); funding-ul estimat din antrenare depinde de momentul descărcării (σ DCA-1H pe fereastra lotului 6: 1,1065825 recalculat vs 1,1063772 comis). Tranzacțiile nu se schimbă. Toate trade-urile OOS au funding estimat (date spot).
- Trunchiere: excepția documentată în registru (18/518.760, CF1, open-ul barei 4h următoare = prețul la T). CF1 nu a consumat OOS; `check_train_parity` a trecut pentru CF3.
- Referința DCA-1H pe fereastra lotului 7 se suprapune aproape integral cu OOS-ul lotului 6 (date deja văzute): e o comparație pe aceleași fold-uri, **nu** o confirmare nouă a DCA-1H.
- Diferența CF3 − DCA-1H nu are un test statistic pereche (nu a fost pre-înregistrat): comparația e descriptivă, cum cere brief-ul.

## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Verdict:** CF1 și CF2 — SUB-POWERED ANTICIPAT (0,39× și 0,08×), fără nicio cifră OOS. CF3 — RESPINS: +0,067R net, CI95 [−0,058; 0,192], n=500, p=0,29 (nici porțile standard, nici Holm). Niciun câștigător; nimic nu intră în lane.

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* pe aceleași fold-uri, DCA-1H singur dă +0,129R (CI95 [0,039; 0,220], n=996), ΣR 128,96, 4,48 R/lună, maxDD 17,71R. CF3: +0,067R, ΣR 33,37, 1,16 R/lună, maxDD 30,29R. Poarta a tăiat 50,3% din armări (696 din 1383) și ~74% din ΣR. CF3 are expectancy sub referință în 3 din 4 fold-uri (peste doar în fold-ul 3: +0,242 vs +0,187).
- *Fapt:* criteriul scris înainte („îmbunătățire reală = expectancy peste DCA-1H fără prăbușirea ΣR/lună”) **nu** e îndeplinit pe niciuna dintre cele două condiții: și media, și ΣR/lună sunt mai mici.
- *Fapt:* ipoteza lotului („armările care coincid cu un breakout PB6 recent în aceeași direcție au expectancy mai mare”) nu e susținută; contra-ipoteza declarată (filtrul nu adaugă informație peste DCA) e compatibilă cu datele. Prin diferență aritmetică (seturile nu sunt exact complementare, din cauza interacțiunii poziție/înlocuire), armările *fără* breakout PB6 recent par să fi purtat cea mai mare parte din rezultatul DCA-1H.
- *Presupunere (netestată):* după un breakout Donchian proaspăt, retragerea Fibonacci adâncă în aceeași direcție poate fi mai des începutul unei reversări decât o pauză; DCA cumpără retragerile, PB6 cumpără extensiile — mecanismele nu se adună. Asta ar fi o ipoteză nouă, nu o concluzie a acestui lot.
- *Fapt:* forma cea mai pură a ideii lui Mihai (CF1, „amândouă dau semnal”) nu poate fi testată cu 12 simboluri × 36 de luni: intersecția e prea rară pentru a detecta +0,15R. Varianta de rezervă din brief (analiză de confluență pe jurnalul forward live, după acumulare) rămâne o decizie separată a lui Mihai.

**Implicații (decide Mihai):** DCA-1H rămâne singur, neatins (verdictul lui și lane-ul DCA1H nu se schimbă). Confluența cu PB6 nu justifică un lane nou. Contorul cumulativ al programului e 75; lotul 8 se decide separat, pe putere și mecanism.

## Jurnale de semnale (necomise, ca la loturile anterioare)

sha256 pe conținutul CSV necomprimat (antet + rânduri; independent de gzip), din `--stage oos --lot 7`:

| id | rânduri | sha256 |
|---|---|---|
| CF1 | 2396 | `7f4cb43c70ecdb7306159287bd35fd4fc8ac4c3ae0409fea7d0e750eda2e3318` |
| CF2 | 2396 | `731f0b0bc1d12b88ca004c0b3feb6d5af1b17a152498ae8abcf5342e455d9519` |
| CF3 | 11599 | `b131200bc34db9cacf6033e9ac4ddb4cab4da8a60df0eec2ae1bd63b42ce1a63` |
