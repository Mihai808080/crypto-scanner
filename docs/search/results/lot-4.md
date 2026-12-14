# SEARCH — lotul 4 — raport

## Rezumat

- **Variante încercate:** 1 în lotul 4; contor cumulativ al programului **66** (pornit de la 21).
- **Au trecut screening-ul MDE** (proiecție OOS ≥ 0.8× n necesar → au consumat OOS): **0 din 1**; 1 sub-powered anticipat, fără nicio cifră OOS calculată.
- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): 0.
- **Verdicte:** SUB-POWERED ANTICIPAT (OOS neconsumat): 1.
- **Acceptate la porțile standard** (înainte de multiplicitate): 0. **Câștigători după Holm–Bonferroni (m=1):** **0**.
- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): 0.00 la 0 ipoteze testate OOS; 0.03 la 1 (lot); 1.65 la 66 (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.
- **Candidat real pentru lane-ul exploratoriu: NU.** Nicio ipoteză nu a trecut porțile standard ȘI corecția de multiplicitate.

## Metodă

- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: `dd9e5c02dc8dd5b3…`. Perioada: sfârșit 2026-12-14 00:00 UTC.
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
| MSS4 | 4h | taker | 5 | 1.20 | 503 | 20 | 0.04× | 0.02 | nu | nu |

## Rezultate OOS (doar ipotezele care au consumat OOS)

Nicio ipoteză nu a consumat OOS.

Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).

## Ipoteze fără OOS (sub-powered anticipat)

Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.

| id | nume | proiecție OOS | n necesar | raport | motiv principal |
|---|---|---|---|---|---|
| MSS4 | MSS pe 4h din zona Fibonacci 0,68–0,70: picior 4h, MSS 4h | 20 | 503 | 0.04× | frecvență de semnal prea mică pentru +0,15R |

## Multiplicitate

- N lot = 1; N cumulativ = 66. Familia Holm = lotul (1); ipotezele fără OOS au p = 1.
- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m=1) pentru ipotezele testate:

| rang | id | p | prag Holm | respins |
|---|---|---|---|---|

- Fals-pozitive așteptate fără corecție: 0.00 (testate OOS), 0.03 (lot), 1.65 (cumulativ, dacă toate cele 66 ar fi fost testate OOS). Observat: 0 acceptate standard.

## Verdict față de porți (scrise în registru înainte de rezultate)

| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |
|---|---|---|---|---|---|---|
| MSS4 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.04×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |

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

- *Fapt:* MSS4 produce aproape zero trade-uri: **5 trade-uri în blocul de antrenare** (12 simboluri, ~7 luni) din 2404 evenimente de setup. Proiecția OOS e 20 de trade-uri față de 503 necesare pentru a detecta +0,15R (raport 0,04×). Conform regulii pre-angajate, OOS nu a fost consumat — nu există nicio cifră OOS pentru MSS4 și nu trebuie inventată una.
- *Fapt:* cauza e mecanică, nu de piață: pe 4h, piciorul e cunoscut abia la 3 bare după extrem, retragerea la 0,68 + un pivot confirmat k=2 + close peste el trebuie să încapă în 18 bare, iar fiecare picior nou anulează setup-ul în curs. Setup-urile mor (expirate/înlocuite/invalidate) înainte să declanșeze.
- *Fapt:* nici lărgirea universului nu rezolvă: la 50 de monede, proiecția ar fi ~80–100 de trade-uri, tot sub pragul de consum OOS (0,8×503 ≈ 400). Varianta 4h e netestabilă la +0,15R cu datele disponibile.
- *Presupunere (de verificat, nu concluzie):* scara 15m → 1h a mișcat brutul de la −0,02R la 0,00R; chiar dacă 4h ar fi ușor pozitiv brut, nu poate fi dovedit aici. Un jurnal forward la sizing 0 ar acumula ~7 trade-uri/lună pe univers — n=50 în ~7 luni — dar intrarea în lane-ul forward cere porți trecute, nu curiozitate.

**Recomandare (decide Mihai):** familia MSS+retragere se închide pe toate timeframe-urile testate (15m: respins cu dovadă negativă; 1h: respins, brut zero; 4h: sub-powered anticipat, netestabil). Efortul merge spre dovada forward Donchian (PB6/PB6X), singura direcție cu puls.

