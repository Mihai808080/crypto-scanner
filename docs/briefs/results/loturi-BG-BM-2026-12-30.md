# Loturile BG–BM (30 dec. 2026): rezultate în bani

**Unitatea:** % din notional pe tranzacție, net de comision 2×0,05%, slippage după lichiditate și funding real
Binance. O singură intrare, deci riscul alocat e egal cu cel umplut. Null-urile sunt în aceeași unitate. Fiecare
lot a fost preînregistrat și publicat înainte de etapa cu semn. Puterea s-a calculat întâi, doar din numărători
nesemnate. Regula: se rulează doar dacă MDE ≤ 2%.

| Lot | Ideea (date noi) | Putere | Rezultat la 72h |
|---|---|---|---|
| BG | Fluxuri TVL DeFi (DeFiLlama) → token | 507 ev., MDE 3,9%/3,6% | **sărit** |
| BH | Mărimea medie a tranzacției pe Binance (număr de tranzacții) | 3.104 / 4.309 ev., MDE 1,2%/1,9% | **respins**: H1 −0,40%, H2 −0,85% (cât null B) |
| BI | Ponderea volumului Bybit (mecanismul BC) → short | 2.440 ev., MDE 1,45% | **respins**: −0,08% (p = 0,82) |
| BK | Decalajul față de cele 10 monede cele mai corelate | H1 sărit (MDE 2,15%); H2 4.649 ev. | **respins**: H2 −0,27%, brut 0,00% |
| BL | Funding Bybit − Binance pe aceeași monedă | 4.761 / 3.977 ev., MDE 1,1%/1,3% | **respins**: H1 short −1,11% (p = 0,002, **semn opus**), H2 long +0,30% din coadă |
| BM | Deblocări cliff echipă/investitori (DeFiLlama) | 306 ev., MDE 5,4%/3,6% | **sărit** |
| BJ | Funding Hyperliquid − Binance (+ H3 = confirmarea BL) | 1.443 / 932 ev., MDE 1,87% / 2,21% (m = 3) | **respins**: H1 short −1,04%; H3 long +0,51% (p = 0,32), bate null B/C, dar mediana −0,68% și −1,33% fără top 5%; H2 sărit |

## Ce reiese
- **Mecanismul BC (val coreean → scădere) nu se transferă.** Pe Bybit (BI) și pe orele asiatice de pe Binance (BS)
  nu dă nimic, iar pe Coinbase (BF) și pe weekend (BP) nu are putere. Ce a găsit BC rămâne specific pieței coreene și **neconfirmat**.
  - Încercările ulterioare de confirmare pe alte piețe de retail cu monedă locală:
    - **BtcTurk (CE):** cât controlul;
    - **Indodax (EG)** și **bitbank (EI):** fără putere, cu 41 și 12 evenimente. Pe aceste burse volumul e concentrat pe
      monedele mari, care sunt în afara universului „nevăzut”.
  - Pe date istorice nu mai există o piață independentă pe care BC să poată fi confirmat. **Confirmarea poate fi doar
    înainte (forward)**, pe zilele de după 26 nov. 2026, cu regula înghețată.
- **BL a produs singura observație nouă:** după zilele cu funding Bybit mult peste Binance (față de celelalte
  monede și de propria istorie), prețul **urcă**. Un short pierde 1,11% net. În toți anii rezultatul e negativ,
  sub null B și sub null C.
  - Direcția nu a fost declarată, deci nu se poate numi câștigătoare pe aceleași date.
  - Testul curat a fost **BJ H3**: același semnal, LONG, pe Hyperliquid, cu date nevăzute, declarat înainte.
  - **Rezultatul BJ H3:** direcția se repetă față de null-uri (+1,37% peste null B, p = 0,007), dar în bani
    media e doar +0,51% (p = 0,32), cu mediana negativă. E negativă fără cele mai bune 5% din cazuri.
  - **Nu e o strategie și nu se păstrează pentru 4 ianuarie.**
- BH și BK confirmă lecția veche: după zilele mari pe altcoin-uri, prețul revine ușor, indiferent de semnal.
  Semnalele nu adaugă nimic peste null B.

## Loturi noi (31 dec.)
| Lot | Ideea | Putere | Rezultat la 72h |
|---|---|---|---|
| BN | Șocul de volum (prima de volum mare de pe acțiuni) | 6.104 / 1.137 ev., MDE 1,25%/1,54% | **respins**: H1 long −0,41%, H2 short −0,38% |
| BO | Primul record pe 365 de zile (continuare) | 848 ev., MDE 6,3%/2,7% | **sărit** |
| BP | Ponderea volumului din weekend (val de retail) | 1.825 ev. în 297 de luni, MDE 2,3%/2,8% | **sărit** |
| BQ | Retragerea retailului coreean (coada de jos a BC) → long | 615 ev., MDE 2,21% | **sărit** |
| BR | Momentum săptămânal transversal (613 monede) | 302 săptămâni-cluster, MDE 2,9% / 2,08% | **sărit** |
| BS | Ponderea volumului din orele asiatice (00–08 UTC) | 2.906 / 6.243 ev., MDE 1,08%/1,45% | **respins**: H1 short +0,13% (p = 0,66), H2 long −0,53%, ambele cât null B |

## Cele trei idei ale lui Mihai (31 dec.)
| Lot | Ideea | Putere | Rezultat |
|---|---|---|---|
| BT | Congestie on-chain: comision mediu pe tranzacție ≥ percentila 90 pe 90 de zile (Coin Metrics) → long ETH / BTC 24h | 372 / 294 ev., MDE 1,49%/1,33% | **respins**: ETH +0,32% (p = 0,26), BTC −0,14%; niciunul nu bate null B sau null C |
| BU | Dispersia de preț spot Binance/Bybit/OKX la nivelul pieței → revenirea coșului în 12h | 174 ev., MDE 1,51% | **respins**: −0,10% (p = 0,74), brutul sub cost; descriptiv, volatilitatea 3,0% față de 2,2% (orele aleatoare) și 2,8% (aceeași mișcare): stresul vine din mișcare, nu din dispersie |
| BV | Adrese active anormale (Coin Metrics, 33 de rețele din universul nevăzut) → long / short 72h | 1.054 / 371 ev., MDE 2,22%/2,46% | **sărit** (idee proprie, nu din lista lui Mihai) |
| BW | Emisiuni nete USDT+USDC anormale (DeFiLlama) → long BTC / ETH 24h | 92 ev., MDE 1,71% (BTC) / 2,71% (ETH) | **respins**: BTC −0,35% (p = 0,29), sub ambele null-uri; ETH sărit |
| — | Fear & Greed zilnic | — | **duplicat, nenumărat**: testat negativ în runda „ochi noi” din 22 dec. |
| — | Volatilitatea implicită Deribit (DVOL) | — | **fără date** la Deribit (API oprit); testată prin BVOL Binance în lotul CB |
| — | RSI(14) zilnic < 20 / > 80 pe universul larg → revenire 3–7 zile | — | **duplicat, nenumărat**: același mecanism ca M1 (RSI14 zilnic extrem, revenire), testat deja pe cele 320 de perpetue nevăzute în loturile A, AO, AQ, AX (în bani +0,03 pe setup) și ca F1/F4 în AM (respinse) |

- BT, descriptiv: ETH pe 168h face +2,2%, dar zilele aleatoare din același regim fac aproape la fel (diferență
  +0,68%, p = 0,31). E deriva ETH din perioadele cu comisioane mari, nu efectul comisionului.
- BU testează doar varianta pe piață. Varianta pe o singură monedă („moneda desincronizată revine”) e mecanismul
  primelor deja testate (AZ Upbit, BA/BB Coinbase), deci nu se numără din nou.

## Idei proprii, după lista lui Mihai (31 dec.)
| Lot | Ideea | Putere | Rezultat |
|---|---|---|---|
| BX | Fluxul net BTC/ETH spre burse (Coin Metrics) ≥ percentila 90 → short; ≤ percentila 10 → long, 24h | 259–271 ev. pe ipoteză, MDE 1,05–1,76% (m = 4) | **respins**, toate patru: net 24h −0,07% / +0,03% / 0,00% / +0,02%; brutul e cât costul |
| BY | Atenția publicului: vizualizări Wikipedia „Bitcoin”/„Ethereum” ≥ percentila 90 pe 90 de zile → short 24h | 329 / 306 ev., MDE 1,05% / 1,44% | **respins**: BTC −0,22% (p = 0,26), ETH −0,56% (semn opus), dar cât null B și null C: e deriva regimului, nu atenția |
| BZ | Efectul zilei de luni (literatura 2013–2017): long luni 00:00 → marți 00:00 UTC, BTC și coșul A∪B | 352 / 302 zile, MDE 1,07% / 1,64% | **respins**: BTC +0,26% (p = 0,19), coș −0,41%; miercurea face cât lunea pe BTC |
| CB | Salt de frică în opțiuni: BVOL Binance (echivalentul DVOL) cu salt zilnic ≥ percentila 90 → long BTC / ETH 24h | 124 / 140 ev., MDE 1,39% / 1,83% | **respins**: BTC +0,30% (p = 0,25), ETH +0,08%; descriptiv BTC 72h +0,75%, peste null C (p = 0,006), dar orizont neprimar, 2026 negativ, doar 3,4 ani |
| CC | Anomalia volatilității idiosincratice (Ang et al. 2006), 613 perpetue, formare la 3 zile: decila IVOL mare → short, decila IVOL mic → long, 72h | 8.054 / 8.688 ev. în 704 formări, MDE 1,57% / 0,54% | **respins**: −0,44% / −0,37%, cât mijlocul pieței din aceeași zi; short-ul are profil de loterie (mediana +1,6%, media negativă) |
| CD | „Betting against beta” (Frazzini–Pedersen 2014), aceeași formare ca CC, sortare după β: β mare → short, β mic → long, 72h | 8.054 / 8.688 ev. în 704 formări, MDE 1,00–1,25% | **respins**: −0,29% / −0,11%, cât mijlocul pieței; suprapunere cu decilele IVOL 33% / 7% |
| CA | Top traderii Binance față de mulțime (arhiva metrics 2023–2026, 40 de monede): divergența ≥ percentila 90 → long, ≤ percentila 10 → short, 24h | 8.870 / 5.854 ev., MDE 0,29% / 0,31% | **respins**: −0,14% / −0,21%, brutul ≈ 0; panoul Smart Money rămâne informativ, nu semnal (testul nu acoperă datele Hyperliquid) |
| CE | **Confirmarea lui BC pe retailul turc**: regula BC neschimbată pe BtcTurk (133 de monede, ≥ 100.000 USD/zi) → short 72h | 793 ev., MDE 1,98% | **respins**: +0,52% (p = 0,29), cât null C (−0,01%); BC rămâne neconfirmat, „specific Upbit” se întărește |
| CF | Prima coreeană la nivelul pieței („kimchi”, Upbit BTC+ETH față de Binance × curs BCE) ≥ percentila 90 → short BTC / coș 24h | 374 / 307 ev., MDE 1,11% / 1,68% | **respins**: −0,14% / −0,25%, brutul 0; mania coreeană de piață nu face ce face BC pe monede |
| — | Gap-ul CME de weekend | — | **duplicat, nenumărat**: testat în lotul O (183 de gap-uri) |
| — | Deblocări prin oferta Coin Metrics | — | **nepotrivit**: oferta totală a tokenilor ERC-20 nu se schimbă la deblocare, doar 36 de monede în univers |
| — | Open interest pe zile (acumulare sau scădere de poziții) | — | **duplicat, nenumărat**: același mecanism ca S (lichidare + OI pe 5m), AA (impuls cu OI în creștere) și „OI bani noi 4h” din runda „ochi noi” |

- BX: istoricul Coin Metrics e revizuit retroactiv (adrese de bursă descoperite mai târziu), ceea ce ar fi trebuit
  să ajute semnalul. Nici așa nu apare nimic, deci tema „intrări pe burse = vânzări” e închisă.

## Runda a doua de idei de la Mihai (31 dec.)
| Lot | Ideea | Putere | Rezultat |
|---|---|---|---|
| CG | Fluxurile nete zilnice ale ETF-urilor spot BTC (TFTC/SoSoValue, din ian. 2024), cu o zi întârziere: intrări ≥ percentila 90 → long, ieșiri ≤ percentila 10 → short, 24h | 90 / 91 ev., MDE 1,11% / 1,27% | **respins**: +0,14% (p 0,49) / +0,02%; intrările mari bat controalele, dar câștigul net e mic și dispare fără primele 5% |
| — | ETF-uri spot ETH | — | **fără date**: nicio sursă gratuită descărcabilă |
| — | Emisiuni mari de stablecoin → long | — | **duplicat, nenumărat**: lotul BW (respins) |
| CH | Arderi de stablecoin (z ≤ −2) → short BTC | 50 ev., MDE 2,07% | **sărit** (fără putere, nenumărat) |
| CH | Soldurile USDT+USDC de pe 9 burse (DeFiLlama, din nov. 2022): cresc ≥ p90 → long / scad ≤ p10 → short BTC 24h | 147 / 162 ev., MDE 1,31% / 0,93% | long **respins** (0,00%); short **neconcludent**: +0,33% (p 0,045), 5 din 6 condiții, pică la Holm |
| CJ | Confirmarea preînregistrată a scăderii soldurilor: semnal **fără Binance** → short BTC (testul); același semnal → short ETH (sprijin) | 164 / 162 ev., MDE 0,88% / 1,25% | **neconfirmat**: fără Binance −0,03% (p 0,88); short ETH +0,54% (p 0,02), câștigător pe lot, dar pe aceleași zile |
| CI | Skew 25-delta din tranzacțiile publice Deribit înainte de expirarea zilnică (din dec. 2024): put-uri scumpe → long, call-uri scumpe → short, 24h | 119 / 84 ev., MDE 1,19% / 1,39% | **respins**: +0,06% (p 0,80) / −0,44% (semn opus, p 0,10); doar 2 ani de arhivă |
| — | Pinning la max-pain | — | **fără date**: nu există open interest istoric pe strike (Deribit nu-l dă; arhiva Binance are 5 luni) |

- **Retragerile de stablecoin de pe Binance** (CH-H3 / CJ-H2) devin al doilea candidat pentru 4 ianuarie, **secundar și
  NECONFIRMAT**. Semnalul vine doar din soldul Binance (~70% din total). Pe celelalte burse nu apare nimic, deci poate
  fi un efect al operațiunilor interne ale Binance, nu al pieței. Nu e regulă, nu e lane.

## Runda a treia de idei de la Mihai (31 dec.)
| Lot | Ideea | Putere | Rezultat |
|---|---|---|---|
| CK | Basis-ul anualizat CME BTC (Yahoo `BTC=F` = decontarea de la 15:00 Chicago, verificat empiric, vs spot la aceeași oră; dte ≥ 7), abaterea de la mediana pe 30 de zile: umflat ≥ p90 → short, comprimat ≤ p10 → long; intrare D+1 01:00 UTC, 24h | 142 / 146 ev., MDE 1,34% / 1,47% | **respins**: −0,21% (p 0,40) / −0,15% (p 0,59); brut ≈ 0. Descriptiv: pe 72h, după basis umflat BTC a **urcat** (−1,55% pentru short, p 0,001), semn opus, nepromovat |
| CL | Dominanța BTC (aproximare Coin Metrics, 18 active, fără SOL/BNB) Δ7 ≥ p80 + lățime top 50 alts peste SMA20 ≤ 40% → long BTC / short coș alts; oglinda → invers; 48h | 138 / 115 ev., MDE 1,26% / 1,41% | **respins**: −0,40% (p 0,09, semn opus) / +0,16% (p 0,55, venit din 2021) |
| CM | Scădere mare de hashrate pe 7 zile (≤ p10) → long 1 săptămână; ajustare de dificultate ≤ −5% → long | 80 / 13 ev., MDE 4,77% / 7,43% | **sărit** (fără putere, nenumărat) |

## Runda a patra de idei de la Mihai (31 dec.)
| Lot | Ideea | Putere | Rezultat |
|---|---|---|---|
| — | Gap-ul CME de weekend (umplere vs continuare 24–48h) | — | **duplicat, nenumărat**: lotul O |
| — | Salt de vizualizări Wikipedia „Bitcoin” → 3–7 zile | — | **duplicat, nenumărat**: lotul BY |
| CN-H1 | DXY și randamentul 10 ani (Yahoo `DX-Y.NYB`, `^TNX`; FRED nu a răspuns) urcă împreună pe 2 zile (ambele ≥ p80) → short BTC 48h | 112 ev., MDE 3,15% | **sărit** |
| CN-H2 | Oglinda: ambele ≤ p20 → long BTC 48h | 102 ev., MDE 2,50% | **sărit** |
| CN-H3 | Înlocuitor: salt de VIX pe o zi ≥ p90 → short BTC 24h (contagiune) | 183 ev., MDE 2,07% | **sărit** (la limită) |
| CN-H4 | Înlocuitor: deriva dinaintea anunțului Fed (Lucca–Moench), long BTC 14:00 → 14:00 New York, 24h, doar ședințele programate | 54 ev., MDE 2,56% | **sărit** |

- Lotul CN nu s-a rulat cu semn și nu se numără. Preînregistrarea și puterea sunt în
  `backtests/lotCN_macro_fed_20261231/`.
- Istoricul nu a fost extins pe spot 2017–2019 ca să salvez H3: ar fi fost o alegere făcută după ce am văzut puterea.
- Lecția: un semnal zilnic doar pe BTC, cu istoricul perpetuului din 2020, are nevoie de cel puțin ~250 de evenimente
  independente ca să treacă de 2% la 24h. Șocurile macro și ședințele Fed nu ajung la atâtea.

## Runda a cincea de idei de la Mihai (31 dec.) — lotul CO
| Lot | Ideea | Putere | Rezultat |
|---|---|---|---|
| CO-H1 | Rotație sectorială: la 3 zile, long sectorul cu cel mai bun randament pe 7 zile, short cel mai slab (Meme/AI/DeFi/L1 după CoinGecko, perpetue ≥ 10 mil. $/zi), 72h | 699 formări, MDE 0,72% | **respins**: −0,22% (p 0,06); brutul ≈ 0 (+0,01%), costul 0,24% mănâncă tot; nu bate nici perechile aleatoare, nici clasamentul vechi |
| CO-H2 | Prima de varianță: BVOL minus volatilitatea realizată pe 30 de zile ≥ p80 → long BTC 24h | 257 ev., MDE 0,96% | **respins / neconcludent**: +0,23% (p 0,16, nu trece Holm), bate null B (pct 0,98) și null C (p 0,01), 4/4 ani pozitivi, dar negativ fără primele 5%. Descriptiv: 72h +0,64% (p 0,02), 168h +1,21% (p 0,005), însă 2025–2026 negative pe 168h; nepromovat (orizont neprimar) |
| CO-H3 | Registrul de ordine BTC (bookDepth ±1%, media zilei): bid dominant ≥ p90 → long 24h | 143 ev., MDE 1,10% | **respins**: −0,14%. Descriptiv: pe 168h BTC **scade** după bid dominant (−1,21%, sub null B p < 0,001), semn opus, nepromovat |
| CO-H4 | BTC ask dominant ≤ p10 → short 24h | 151 ev., MDE 1,03% | **respins**: −0,30% |
| CO-H5 | ETH bid dominant ≥ p90 → long 24h | 156 ev., MDE 1,48% | **respins**: −0,22% |
| CO-H6 | ETH ask dominant ≤ p10 → short 24h | 151 ev., MDE 1,64% | **respins**: −0,15% |

- Duplicate verificate înainte: niciuna. Rotația e înrudită cu BR (momentum pe monede, sărit), VRP cu CB (doar saltul de BVOL),
  registrul de ordine cu AW (taker, nu lichiditate) — mecanisme diferite.
- Limitări: categoriile CoinGecko sunt cele de azi, câteva simboluri cad în sectorul greșit; BVOL și bookDepth au doar 3–4 ani.
- Preînregistrarea (commit 798fa6b) a fost publicată pe PR înainte de rularea cu semn.

## Runda a șasea de idei de la Mihai (31 dec.) — lotul CP
| Lot | Ideea | Putere | Rezultat (net, primar) |
|---|---|---|---|
| CP-H1 | Divergență CVD spot 4h bearish: maxim pe 20 de bare cu flux taker net spot < 0 → short perpetuul 24h (406 monede) | 22.651 ev., MDE 0,28% | **respins**: −0,18% (brut +0,08%, cost 0,27%); mai slab decât extremele fără divergență (−0,27%, p 0,05) |
| CP-H2 | Divergență CVD spot bullish: minim pe 20 de bare cu flux net > 0 → long 24h | 10.638 ev., MDE 0,41% | **respins**: −0,19%, cât null B și null C |
| CP-H3 | Retest long: spargere a maximului pe 20 de bare 4h cu volum ≥ 2× mediana, retest ținut în ≤ 6 bare → long 24h | 8.980 ev., MDE 0,60% | **respins**: −0,30% (brut −0,03%); nu bate intrarea imediată după spargere |
| CP-H4 | Retest short (oglinda) → short 24h | 5.179 ev., MDE 0,68% | **respins**: −0,02% (brut +0,25%, cost 0,27%) |
| CP-H5 | BTC long la ora 21 UTC (aleasă pe 2020–2023), 1h, cost maker | 1.057 zile (2024–2026), MDE 0,09% | **respins**: −0,01%. Ora e reală (brut +0,03%, bate celelalte 23 de ore, p 0,04), dar mai mică decât costul maker de 0,04% |
| CP-H6 | BTC short la ora 02 UTC | 1.057, MDE 0,09% | **respins**: −0,05% (brut −0,01%) |
| CP-H7 | ETH long la ora 13 UTC | 1.057, MDE 0,16% | **respins**: −0,09%, ora s-a inversat pe nevăzut |
| CP-H8 | ETH short la ora 02 UTC | 1.057, MDE 0,12% | **respins**: −0,05% |

- Duplicate verificate înainte: niciuna (PB2 folosea CVD doar ca filtru; spargerile anterioare intrau la spargere, nu la retest;
  BZ era ziua săptămânii, nu ora).
- Sezonalitatea pe ore a BTC la 21 UTC e singurul efect care bate controalele, dar e de 0,03% pe oră brut: nu acoperă nici
  costul maker (și umplerea la open e presupusă optimist).
- Preînregistrarea (commit 0f90a84) a fost publicată înainte de rularea cu semn.

## Lista de divergențe de la Mihai — lotul CQ (21 rulate, 5 sărite)
- Reguli mecanice: swing fractal 3+3, două swing-uri consecutive la 5–60 de bare, confirmare la închiderea barei P2+3,
  intrare la deschiderea următoare, stop dincolo de extrem ± 0,1·ATR, țintă 2R, ieșire de timp 48 de bare, univers
  larg (A ∪ seif), costuri reale, bani pe risc alocat (R).
- RSI clasică 4h sărită ca duplicat (lotul AH). Fără putere: CVD spot contra futures 4h, OI 4h, BTC contra ETH 1h și 4h.

| Familia | 1h (net) | 4h (net) | Verdict |
|---|---|---|---|
| RSI clasică / ascunsă | −0,09R / −0,11R | — / −0,02R | respinse |
| MACD histogramă clasică / ascunsă | −0,10R / −0,13R | −0,00R / +0,01R | respinse |
| Stochastic RSI clasică / ascunsă | −0,09R / −0,13R | +0,03R / −0,01R | respinse |
| OBV clasică / ascunsă | −0,07R / −0,12R | −0,01R / +0,03R | respinse |
| Linia A/D clasică / ascunsă | −0,08R / −0,11R | +0,00R / +0,02R | respinse |
| Funding contra preț | — | −0,05R | respinsă |
| Spargere pe volum mic, contra | −0,56R | −0,42R | respinse |

- Pe 1h costul (0,14–0,17R) mănâncă tot; pe 4h brutul de +0,06 … +0,11R apare și la intrările la întâmplare cu același
  stop și aceeași țintă, deci nu vine din divergență. Nicio ipoteză nu bate null B sau null C cu p < 0,05 în sensul bun.
- Corecție făcută înainte de rularea cu semn: OI și BTC-ETH aveau 0 evenimente (universul exclude monedele mari); am
  rulat acele trei ipoteze pe cele 12 majore. Nici așa nu au avut putere.
- Contor: +21. Detalii: `backtests/lotCQ_divergente_20261231/`.

## Runda a șaptea (idei noi proprii, 31 dec.) — loturile CS–CX
| Lot | Ideea | Putere | Rezultat (net, 72h / primar) |
|---|---|---|---|
| CS-H1 | Iliciditate Amihud: cele mai ilichide 10% (dintre cele ≥ 10 mil./zi) → long | 8.043 ev., 704 formări, MDE 1,0–1,3% | **respins**: +0,25% (p 0,50); bate mijlocul pieței cu +0,75% (p 0,00002), dar fără top 5% −1,95% |
| CS-H2 | Cele mai lichide 10% → short | 8.675, MDE 1,1% | **respins**: +0,19% (p 0,61) |
| CS-H3 | Asimetrie mare a randamentelor zilnice (30 de zile) → short | 8.043, MDE 1,2–1,3% | **respins**: −0,20%, cât mijlocul pieței |
| CS-H4 | Asimetrie mică → long | 8.675, MDE 0,8–1,1% | **respins**: −0,41% |
| CT-H1/H2 | Short după listarea unui perpetuu nou pe Binance, 7 / 30 de zile | 574 de listări, MDE 9% / 38% | **sărit** fără putere (σ 41% pe 7 zile) |

- Verificare registru: transversalele anterioare au fost momentum (BR), MAX (X), IVOL (CC), beta (CD), record 365 (BO),
  șoc de volum (BN); listările testate au fost Upbit/Coinbase. Nimic despre Amihud, asimetrie sau listările Binance.
| CU-H1 | Pump orar: lumânare 1h ≥ +8% pe volum ≥ 5× mediana pe 24h → short 24h | 4.522 ev., MDE 1,57% | **respins**: +0,29% (p 0,38); mediana +3,3%, dar pump-urile care continuă anulează tot |
| CU-H2 | Prăbușire orară ≥ −8% pe volum ≥ 5× → long 24h | 3.597 ev., MDE 1,51% | **respins**: +1,92% (p 0,065, nesemnificativ după Holm), negativ fără top 5%; prăbușirile pe volum normal revin și mai mult (−3,50% față de null C) |

| CV-H1 | Raport volum perpetuu / volum spot (aceeași monedă, Binance) cu z ≥ 2,5 față de 30 de zile → short 72h | 3.985 ev., 335 monede, MDE 1,08% | **respins**: −0,25% (brut 0) |
| CV-H2 | Același raport cu z ≤ −2,5 → long 72h | 2.822 ev., MDE 1,07% | **respins**: −0,68% |

| CW-H1/H2 | Serie de 7 zile verzi la rând → short / 7 zile roșii → long, 72h | 582 / 747 serii, MDE 3,5% / 2,6% | **sărit** fără putere |

| CX-H1 | Ichimoku 4h, regula clasică publică (9/26/52; preț peste nor, Tenkan > Kijun, Chikou; ieșire sub Kijun), long-only | 23.705 / 19.832 tranz. (A / seif), MDE 0,39% / 0,56% | **respins**: −0,32% (p 0,009) / −0,20% per tranzacție |
| CX-H2 | Ichimoku contra filtrul EMA200 pe 4h, diferență zilnică | MDE 0,11%/zi-monedă > 0,03% | **sărit** fără putere |
| CX-H3 | Ichimoku long + short | 50.005 / 42.321 tranz., MDE 0,24% / 0,31% | **respins**: −0,14% / −0,10% (brut +0,16%, cost 0,27%) |

- **Observație descriptivă, nepromovată:** prima de iliciditate există relativ la piață (crește la +1,83% pe 168h,
  p < 10⁻⁸), dar long-ul simplu nu se încasează în bani, iar o pereche hedge-uită ar fi o regulă nouă, aleasă după
  cifre: se poate confirma doar pe date viitoare.

## Runda a opta de idei de la Mihai (31 dec.) — loturile CY, CZ, DA
| Lot | Ideea | Putere | Rezultat |
|---|---|---|---|
| CY | Squeeze de volatilitate pe 4h (Bollinger 20/2 în interiorul Keltner 20/1,5), spargere a canalului de 20 de bare; execuția B2 (stop 1,5 ATR, ieșire la SMA20 sau 30 de bare), R în bani; control = spargeri fără squeeze | H2 (short) MDE 0,066R → rulează; H1 (long) MDE 0,122R → **sărit** | **H2 respins**: +0,064R p 0,28 (14.966 tranzacții, 562 de monede), fără primele 5% −0,18R, 4 ani din 7 pozitivi, față de spargerile fără squeeze doar +0,045R p 0,44 |
| CZ | Regim de dispersie transversală (zilele cu σ între monede ≥ p80 pe 365 de zile, 477 de zile): decila de sus/jos, revenire (H1/H2) contra momentum (H3/H4) pe 24h; control = zilele cu dispersie mică | toate 4: MDE ≈ 1% (6.134–6.571 de evenimente) | **toate respinse**: câștigătoare short −0,15%, perdante long +0,09% p 0,74, câștigătoare long −0,38%, perdante short −0,60% (p 0,035, negativ); niciuna nu diferă de zilele cu dispersie mică (p 0,27–0,48) |
| DB | Apropierea de maximul pe 365 de zile, clasament transversal George–Hwang (varianta lui BO, care a fost sărit), formări la 3 zile | ambele: MDE ≈ 1% (4.567 / 5.066 evenimente, 559 de formări) | **ambele respinse**: aproape de maxim long −0,48% (−1,22% la 168h), departe de maxim short +0,12% p 0,76; nimic față de decilele de mijloc |
| DC | Inflația continuă a ofertei (oferta deblocată DeFiLlama, creșterea pe 30 de zile), chintila de sus → short; control = chintila din mijloc | MDE 1,05% / 1,18% (3.264 de evenimente, 483 de formări) | **respins**: +0,32% p 0,47 la 72h, identic cu chintila din mijloc (+0,00%, p 1,00); 168h +1,45%, tot fără diferență față de mijloc |
| DE | Vârsta perpetuei (cele mai noi → short) și tendința volumului 30/90 de zile (în creștere → long), transversal | MDE 1,30% / 1,07% (8.598 / 7.249 de evenimente) | **ambele respinse**: noi short −0,38%; volum în creștere long +0,03% (dar +0,57% față de mijloc, p 0,009, doar descriptiv) |
| DF | Transversal din lumânări orare: randamentul din orele SUA minus cel din orele Asiei („tug of war”), CLV pe 7 zile, sezonalitatea zilei din săptămână | toate 3: MDE 0,57–1,29% | **toate respinse**: −0,15% / +0,02% / −0,14%, brutul sub cost |
| DG | Frog-in-the-pan: momentum cu mișcare lină (puține salturi, multe ore mici în direcția trendului); control = câștigătoarele / perdantele „în salturi” | MDE 1,18% / 0,71% | **ambele respinse**: −0,06% / −0,06% la 72h; la 168h liniile bat salturile cu +1,07% (p 0,004), doar relativ |
| DH | Reziliența în zilele de prăbușire (mediana pieței ≤ −5%, 266 de zile): cele mai rezistente → long; cele mai lovite → long | H1 MDE 1,58% / 1,90%; H2 2,21% pe clustere → **sărită** | **H1 respins**: −0,30% la 72h, sub mijlocul clasamentului |
| DJ | MAX („loterie”, cea mai mare zi din 30) → short; momentumul rezidual (după piață, standardizat) sus → long, jos → short | toate 3: MDE 0,74–1,41% | **toate respinse**: −0,25% / −0,34% / +0,06% la 72h |
| DK | Revenirea după weekend, transversal (randamentul sâmbătă + duminică; intrare luni 01:00, 302 duminici) | H2 MDE 1,54% / 1,78%; H1 2,27% → **sărită** | **H2 respins**: perdantele din weekend long −0,11% la 72h |
| DL | Pairs trading prin metoda distanței (Gatev): cele 20 de perechi cu SSD minim pe 120 de zile, despărțire ≥ 2σ → long ieftin / short scump, 72h | MDE 0,65% / 0,49% (1.965 de semnale) | **respins**: −0,16% net (+0,12% brut, cost 0,28% pe două picioare) |
| DM | Momentumul intraday (Gao et al.): prima ½ h UTC → ultima ½ h; ziua până la 23:30 → ultima ½ h; New York 09:30 → 15:30 ET (5m, 291 de monede) | poarta 0,05%: H1, H2 0,036%; H3 0,054% → **sărită** | **H1, H2 respinse**: brut +0,011% / +0,002% vs cost 0,27% |
| — | Open interest pe 7 zile, transversal | — | **duplicat** (OI pe zile, S, AA), nenumărat |
| DN | Întârzierea prețului (Hou–Moskowitz D1, 60 de zile, 4 decalaje ale pieței): cele mai lente → long, cele mai rapide → short | MDE 0,59–1,27% | **ambele respinse**: −0,32% / −0,16% la 72h |
| DO | Expirarea lunară Deribit (ultima vineri, 08:00 UTC) pe BTC/ETH: short 48h înainte, long 24h după (83 de expirări) | MDE 1,48–1,89% | **ambele respinse**: +0,27% (p 0,58) / +0,04% |
| DP | Lumânări japoneze de inversare pe zilnic (bullish / bearish engulfing, hammer, shooting star, după un trend de 5 zile ≥ 5%) | MDE 0,68–2,00% | **toate 4 respinse**: −0,09% … −0,98% la 72h, sub zilele cu același trend fără tipar |
| DQ | Risc de ordin superior, transversal: vol-of-vol sus → short; coasimetrie negativă → long; beta în scădere sus → long | MDE 0,74–1,26% | **toate 3 respinse**: −0,30% / −0,37% / −0,64% la 72h |
| DS | Order Block ICT pe 4h (deplasare ≥ 1 ATR care rupe structura pe 10 bare; limită la OB, stop la capătul opus, 2R), jumătatea A | MDE 0,086R / 0,062R (luni) | **respins**: −0,087R (p 0,005, negativ), sub null-ul de regim (−0,040R), 7/7 ani negativi |
| DT | „Judas swing” ICT (00:00 → 09:00 UTC jucat invers până la 21:00) | poarta 0,15%: H1 0,206% pe clustere, H2 0,202% → **sărit** | **sărit** fără putere, nenumărat |
| DI | Zilele de raliu (mediana ≥ +5%, 148 de zile): rămase în urmă → long, cele mai urcate → short | MDE pe clustere 2,09% / 2,70% > 2% | **sărit** fără putere |
| — | Raportul ETH/BTC (trend pe pereche) | o singură pereche, MDE ~0,25%/zi ≫ 0,03% | **sărit** fără putere, nenumărat |
| — | Gap-ul CME | — | notat duplicat (lotul O); corectat: O n-a rulat niciodată cu semn, testul complet e **DW** |
| DU | Aurul în zilele de șoc macro (idee Mihai): \|S&P 500\| ≥ 2% în ziua D → BTC + ETH în direcția aurului (Yahoo `GC=F`), intrare D+1 01:00 UTC, 24h | 254 ev. în 127 de zile, MDE 1,85% (deff 3) / 1,48% (clustere) | **respins**: −0,49% net (p 0,36), sub null-ul de regim (−0,31%); nu urmează aurul nici pe 72h (−0,51%) |
| DV | Rotația USDT → USDC (idee Mihai): cota USDC în oferta USDT+USDC (DeFiLlama), Δ7 ≥ p90 → long BTC, ≤ p10 → short BTC, 24h | 114 / 100 ev., MDE 1,77% / 1,58% | **respins**: H1 +0,07% (p 0,84, cât null-ul); H2 short −0,79% (p 0,008, **semn opus**, ca BL: când cota USDC scade, BTC urcă), dar 2026 merge invers și nu trece Holm cumulat (0,05/320) |
| DW | Gap-ul CME de weekend (idee Mihai; regula lotului O, niciodată rulată cu semn): \|gap\| ≥ 1% → contra gap-ului la redeschidere; H1 24h, H2 țintă = prețul de vineri, max. 72h; control = weekenduri cu \|gap\| < 0,25% | 183 de gap-uri, MDE 1,79% / 1,997% | **respins**: H1 −0,68% (p 0,04, **semn opus**: gap-ul continuă), H2 **se umple în 61–67% din cazuri** (mediana +1,19%), dar în bani −0,48% net (p 0,20): gap-urile neumplute pierd mai mult decât câștigă cele umplute |
| DX | Prețul nominal mic („unit bias”): decila cea mai ieftină (preț unitar = perpetua / multiplicatorul din simbol) → short 72h, transversal, A + B | 8.774 ev., MDE 0,74% / 1,02% (clustere) | **respins**: −0,34% net (p 0,35), brut −0,08%: monedele ieftine nu rămân în urmă |
| DY | Raportul CFTC COT pe CME Bitcoin: schimbarea săptămânală a poziției nete a managerilor de active (H1) / fondurilor cu levier (H2), urmată 72h de luni 21:00 UTC | 339 de săptămâni, MDE 1,63% | **respins**: H1 −0,04% (p 0,90), H2 +0,13% (p 0,68), ambele cât null-ul |
| DZ | Prima / discountul GBTC (2020 – ian. 2024), schimbarea pe 5 zile la extreme → BTC 24h | 50 / 45 ev., MDE 2,93% / 2,58% > 2% | **sărit** fără putere, nenumărat |
| EA | Creșterea comisioanelor protocolului (DeFiLlama dailyFees, părinți potriviți mecanic + validare de preț): quintila de sus → long 72h, transversal | 1.528 ev. (2023–2026), MDE 1,51% / 1,37% | **respins**: −0,96% net (p 0,07), cât quintila din mijloc (−0,42%, p 0,19) |
| EB | Stablecoin-ul care intră pe fiecare rețea → tokenul rețelei, transversal | rețelele mari sunt „văzute”; 207 ev., MDE 4,30% | **sărit** fără putere, nenumărat |
| — | Lichiditatea netă a Fed (bilanț − TGA − RRP) | FRED nu răspunde la descărcare, H.4.1 fără sursă deschisă | **fără date**, nenumărat |
| EC | Prima USDT față de dolar pe Coinbase (`USDT-USD` orar, din mai 2021): ≥ p90 → long BTC, ≤ p10 → short BTC, 24h | 90 / 110 ev., MDE 1,30% / 1,54% | **respins**: H1 +0,09% (p 0,73), H2 +0,20% (p 0,48) |
| ED | Dobânda de depunere USDC/USDT pe Aave v3 (levierul DeFi, din feb. 2023): ≥ p90 → short ETH 24h (H2 ≤ p10 → long, sărit: MDE 2,29%) | 101 ev., MDE 1,58% | **respins**: −0,28% (p 0,34), cât null-ul |
| EE | Poziționarea mulțimii (raportul long/short al tuturor conturilor Binance, arhiva metrics), contrarian: ≥ p90 → short, ≤ p10 → long, 24h, 40 de monede | 7.006 / 7.481 ev., MDE 0,31% | **respins**: −0,12% / −0,03% net; brutul (+0,09% / +0,19%) nu acoperă costul de 0,21% |
| EF | „Regula 80%” Market Profile pe volume profile (5m): deschidere în afara zonei de valoare de ieri, reintrare 2 × 30 min → țintă marginea opusă, stop extrema zilei, 323 de perpetue | 32.360 tranz., MDE 0,085% (poarta 0,15%) | **respins**: ținta atinsă doar în **38%** din cazuri (nu 80%); brut −0,01%, net −0,28% = costul, cât intrările aleatoare de aceeași geometrie |
| EH | Volatilitatea volumului (Chordia et al. 2001), transversal: decila de volum neregulat → short, de volum constant → long, 72h | 8.043 / 8.675 ev., MDE 1,27% / 0,60% | **respins**: brut ~0 la ambele, net −0,31% / −0,33% (costul) |
| DR | Pozițiile pe marjă Bitfinex (longuri/shorturi BTC, ΔL7/ΔS7 ≥ p90) | 100 / 128 ev., MDE 72h 2,74% / 2,95% | **sărit** fără putere (descărcare completă 2019–2026) |
| EJ | MVRV on-chain (CoinMetrics community, 37 de monede validate pe preț), transversal: quintila de sus → short, de jos → long, 72h | 2.045 / 2.386 ev., MDE 1,35% / 1,29% | **respins**: −0,09% / −0,10% net, nimic peste null B sau C |
| EG | Regula BC pe Indodax (retail indonezian) | 41 ev., MDE 72h 12% | **sărit** fără putere: puține monede din univers peste 100.000 USD/zi |
| EI | Regula BC pe bitbank (retail japonez) | 12 ev., MDE 72h 12,5% | **sărit** fără putere: 22 de perechi în univers |
| EK | COT CFTC pe CME Ether (regula DY copiată) → ETH 72h | 275 ev., MDE 72h 2,02% | **sărit** fără putere (peste poarta de 2%, fără excepție la limită) |
| EL | Rata de împrumut pe marja Bitfinex (fUSD scump → short BTC; fBTC scump → long BTC), 24h | 154 / 118 ev., MDE 1,25% / 1,88% | **respins**: −0,25% / −0,14% net, brut ~0 |
| EM | Creșterea bazei de deținători on-chain (CoinMetrics AdrBalCnt, 30 de monede), transversal: quintila de sus → long, de jos → short, 72h | 1.224 / 1.455 ev., MDE 1,88% / 1,85% | **respins**: −0,50% / −0,28% net |
| — | Ideea Mihai 1: fluxuri ETF spot BTC → 24–72h | — | **duplicat**, nenumărat: lotul CG (respins) |
| — | Ideea Mihai 1: fluxuri ETF spot ETH | MDE estimat ~2,6% | **fără date gratuite** (TFTC doar BTC, Farside blochează) și fără putere estimată |
| — | Ideea Mihai 2: skew 25-delta Deribit din 2020 | — | **fără istoric gratuit**; lotul CI (arhiva din dec. 2024) a fost respins |
| — | Ideea Mihai 3: deblocări ≥ 1% din oferta în circulație, toate categoriile (regula DA, prag 1%) | 1.673 deblocări, 460 pe perpetue lichide, MDE 72h 3,23% | **sărit** fără putere, nenumărat (`lotDA/putere_prag1pct.py`) |
| EN | Ideea Mihai 2: prima de varianță DVOL Deribit − volatilitatea realizată 30 de zile (formula CO-H2): H1 BTC sus → long doar 2021–iun. 2023 (confirmarea CO-H2 pe date nevăzute); H2 BTC jos → short; H3 ETH sus → long; H4 ETH jos → short; 24h | 147 / 470 / 464 / 462 ev., MDE 1,75% / 0,70% / 1,10% / 0,92% | **respins**: H1 −0,26% (**CO-H2 neconfirmat**); H2 −0,08%; H3 +0,11% (p 0,55; 72h descriptiv +0,61%, p 0,055, peste null B și C, dar orizont neprimar și negativ fără primele 5%); H4 +0,01% |
| EO | Funding Deribit mult peste Binance (z ≥ 2,5) → long BTC / ETH 72h (direcția BL / BJ H3, a treia bursă) | 65 / 49 ev., MDE 3,0% / 5,1% | **sărit** fără putere |
| EP | Confirmarea CB (salt zilnic DVOL ≥ p90 → long 24h) pe DVOL Deribit, mar. 2021 – iun. 2023 (nevăzut) | 78 / 84 ev., MDE 2,8% / 3,2% | **sărit** fără putere |
| EQ | Spread-ul de volatilitate implicită DVOL ETH − BTC (percentilă 180 de zile) → pereche neutră ETH/BTC, contrarian: H1 ≥ p90 → long ETH / short BTC; H2 ≤ p10 → invers; 24h | 366 / 376 ev., MDE 0,34% / 0,22% | **respins**: −0,07% / −0,09% (brut +0,07% / +0,05%, sub costul de 0,14%) |
| — | Lotul F (deriva la decontarea funding-ului) acoperă deja ideea „presiune în ora decontării” | — | **duplicat**, nenumărat |
| ER | Rulajul (volum perp / capitalizare CoinMetrics) și NVM (capitalizare / adrese active², Metcalfe), transversal pe cele 37 de active din EJ, quintile: H1 rulaj sus → short, H2 jos → long, H3 NVM sus → short, H4 jos → long; 72h (NVT fără date gratuite: TxTfrValAdjUSD dă 403) | 2.045 / 2.386 / 1.677 / 1.956 ev., MDE 1,59% / 1,21% / 1,67% / 1,62% | **respins**: −0,18% / −0,22% / −0,07% / +0,09%, niciun null bătut |
| ES | Efectul de mărime (capitalizarea CoinMetrics, factorul din Liu–Tsyvinski–Wu 2022), transversal pe 40 de altcoin-uri validate pe preț, quintile: H1 mici → long, H2 mari → short; 72h | 2.745 / 2.411 ev., MDE 1,19% / 1,15% | **respins**: −0,18% / −0,30%, nicio primă de mărime |
| ET | Șocuri risk-off din alte piețe → short BTC 24h: H1 yenul se apreciază brusc (USD/JPY ≤ p10 din 252 de zile, carry-trade); H2 HYG (credit high-yield, ajustat la dividende) ≤ p10 | 183 / 185 ev., MDE 1,38% / 1,79% | **respins**: −0,22% / −0,44%, contagiunea nu continuă a doua zi |
| EU | Fluxul de opțiuni BTC Deribit (Pan–Poteshman): ponderea put-urilor în cumpărările taker, toate tranzacțiile publice nov. 2024 – nov. 2026; H1 ≥ p90 → short, H2 ≤ p10 → long; 24h | 93 / 84 ev., MDE 1,36% / 1,14% | **respins**: −0,11% / +0,03% |
| — | Surse noi verificate (Coinalyze, Blockmetric, liquidations.dev, Swiss-Quant, CryptoQuant Basic): doar Coinalyze are istoric zilnic complet gratuit (lichidări din toamna 2022, 774 perpetue Binance) | — | cont gratuit făcut de Mihai, cheie locală |
| — | Idei Muse: taker zilnic fade (duplicat AW; rezultatul e cunoscut), contango CME → short (duplicat CK), hash ribbon (CM fără putere, ~15 încrucișări) | — | nenumărate |
| EV | Lichidările zilnice reale Coinalyze (447 de monede, din toamna 2022), decile: H1 lichidări long / volum sus → long; H2 lichidări short sus → short; H3 asimetria long−short pe 7 zile sus → long; H4 jos → short (H3–H4 idee Muse); 72h | 4.976 / 4.976 / 4.769 / 5.222 ev., MDE 1,82% / **2,07%** / 0,88% / 1,93% | **respins**: H1 −0,28%, H3 −0,57%, H4 −0,58%; H2 sărit fără putere |
| EW | OI Binance +7 zile în quintila de sus și funding pe 3 zile în quintila de sus → short 72h (idee Muse) | 2.337 ev., σ 72h 38%, MDE 3,82% | **sărit** fără putere |
| EX | Migrarea OI spre Bybit + Hyperliquid față de Binance (Coinalyze), Δ pondere pe 7 zile, decile: H1 sus → short, H2 jos → long; 72h (analog BC pe derivate, nu confirmă BC) | 4.368 / 4.781 ev., MDE 1,45% / 1,68% | **respins**: H1 −0,67% (semn opus: −0,87% sub null C, p 0,001; observație post-hoc, neconfirmată); H2 −0,14% |
| EY | Lichidări zilnice agregate pe BTC și ETH (Binance + Bybit + OKX + Hyperliquid, Coinalyze), ≥ p90 din 180 de zile → revenire: long după lichidări long, short după lichidări short; 24h | 241 / 226 / 224 / 225 ev., MDE 1,16–1,53% | **respins**: −0,10% / −0,37% / −0,04% / −0,17%; la 72h (descriptiv) squeeze-ul short continuă (BTC −0,94%) |
| EZ | Divergența fluxului taker Hyperliquid − Binance (pondere cumpărări taker pe 3 zile, Coinalyze, 119 monede), quintile: H1 sus → short, H2 jos → long; 72h | 2.228 / 2.349 ev., MDE 1,27% / 1,18% | **respins**: H1 +0,49% = null B (+0,63%, simplă derivă short a monedelor HL în 2025); H2 −0,96% |
| — | Idei Mihai 31 dec.: (1) listări cu volum anormal spot față de perp (fără putere: CT MDE 9% pe 7 zile, AY 51 de evenimente; filtrul micșorează eșantionul), (3) deblocări ca % din oferta în circulație (duplicat DA/BM, sărite fără putere) | — | nenumărate |
| FA | Șocul de volatilitate intraday al fiecărei monede (RV orar / mediana pe 30 de zile, terțila de sus) ca regim pentru revenire (idee Mihai (2)): H1 decila de jos a zilei → long, H2 decila de sus → short; 24h; null C = aceeași mișcare fără șoc | 3.436 / 5.988 ev., MDE 1,10% / 0,76% | **respins**: +0,05% / −0,12%; față de aceeași mișcare fără șoc ≈ 0 (șocul nu schimbă revenirea) |
| FB | „Zilele de acoperire” pe perpetue (Hong et al. 2016): OI Binance / volum zilnic pe 7 zile (Coinalyze, 447 de monede), decile: H1 sus → short, H2 jos → long; 72h | 4.769 / 5.201 ev., MDE 0,92% / 1,85% | **respins**: −0,30% / −0,25%, brutul exact 0 |
| FC | Cadranele preț × OI pe 7 zile, terțile: H1 preț jos + OI sus (short-uri noi) → long; H2 preț sus + OI sus (long-uri noi) → short; 72h; null C = aceeași mișcare cu OI în scădere | 2.183 / 10.341 ev., MDE **3,05%** / 1,00% | **H2 respins**: −0,26% (brut 0); H1 sărit fără putere |
| FD | Raportul de varianță (Lo–MacKinlay, 5 zile pe 60) ca regim pentru momentumul pe 7 zile, terțile: H1 urcă + VR sus → long; H2 scade + VR sus → short; 72h; null C = aceeași mișcare la monedele care oscilează | 8.368 / 9.648 ev., MDE 0,92% / 0,89% | **respins**: −0,38% / −0,34%; față de null C exact 0 (autocorelația trecută nu prezice nimic) |
| FE | Accelerarea momentumului (7 zile minus cele 7 dinainte; H1 sus → long, H2 jos → short) și volatilitatea funding-ului pe 30 de zile (H3 sus → short, H4 jos → long), decile, 72h | 8.050–8.757 ev., MDE 0,69–1,46% | **toate respinse**: −0,15% / −0,15% / −0,37% / −0,40% |
| BP | Ponderea volumului de weekend (reverificată 31 dec.) | — | duplicat, deja sărit; nerefăcut |
| FF | Idei Mihai, transversal, quintile, 72h: H1 creșterea adreselor active pe 30 de zile (CoinMetrics, 37 de active) sus → long, H2 jos → short; H3 comisioane DeFiLlama în scădere (quintila de jos, ca în EA) → short. Partea long a comisioanelor = EA (duplicat, nenumărat). Wikipedia transversal (H4/H5) **sărit fără acoperire**: cel mult 19 monede cu pagină în același timp (< 20) | 1.989 / 2.320 / 1.764 ev., MDE 1,59% / 1,24% / 1,55% | **respins**: H1 −0,31% (p 0,51), H2 −0,03% (p 0,95), H3 +0,60% (p 0,24; bate quintila din mijloc, p 0,05, dar nu null B: pct 0,93; 2023–2024 negativi, 2025–2026 pozitivi). 168h e doar descriptiv (H3 +1,48%), nu se promovează |
| FG | Literatură: H1/H2 momentumul time-series al coșului de altcoin-uri (Liu–Tsyvinski; semnul randamentului pe 1 / 4 săptămâni → coșul long/short); H3/H4 factorul transversal de funding (media pe 7 zile, quintile: mic → long, mare → short); 72h. Duplicate / fără date, nenumărate: mărimea (= ES), momentumul pe monede (= T5/T6), straddle după expirarea Deribit (fără prețuri istorice de opțiuni), fluxuri on-chain SOL/ETH (= BX; SOL fără sursă), max-pain 48h (fără OI pe strike; direcția = DO) | 733 / 733 / 17.537 / 16.909 ev., MDE 1,70% / 1,70% / 0,71% / 0,78% | **respins**: H1 −0,46%, H2 +0,26% (p 0,38; bate null B, p 0,03, dar 2024–2026 negativi), H3 −0,21%, H4 −0,15%. Descriptiv, nepromovat: H2 la 168h +1,25% (p 0,004), dar tot din 2020–2022; după 2023 ≈ 0 |
| FH | Idee Mihai, lead-lag acțiuni SUA → crypto: mișcare mare la închidere (\|r\| ≥ p80 pe 252 de zile) → coșul în aceeași direcție, intrare la închiderea SUA + 1h, 24h. H1 NVDA → coș tokeni AI (19 tokeni, din 2023); H2 COIN → coș larg (20 de monede mari) | H1 177 ev., MDE 2,30% → **sărit**, nenumărat; H2 286 ev., MDE 1,43% | **H2 respins**: +0,05% net (p 0,85), sub zilele liniștite cu același semn (null C −0,69%, p 0,02); 72h +0,11%. Bridge-uri spre L2 (DefiLlama): API-ul gratuit nu mai există → sărit, nenumărat |
| FI | Idee Mihai: activitatea dezvoltatorilor pe GitHub, transversal — creșterea commit-urilor (ultimele 4 săpt. vs. cele 8 dinainte) pe repo-ul oficial (CoinGecko → GitHub), quintile la 3 zile; H1 sus → LONG, H2 jos → SHORT, 72h | 362 de monede, 626 de formări; H1 4.590 ev. (MDE 0,90%), H2 5.074 ev. (MDE 0,86%) | **respins**: H1 net −0,41% la 72h (p 0,25), −null B −0,12%; H2 −0,19% (p 0,58), −null B −0,03%; niciun criteriu |
| FL | Idee proprie, sursă nouă: release-urile GitHub ale repo-ului oficial (17.977 de release-uri, 356 de repo-uri) → LONG la D+1 00:00, 72h; H1 linie nouă X.Y (major/minor), H2 orice release stabil | H1 816 ev. (MDE 1,81%), H2 2.373 ev. (MDE 1,18%) | **respins**: H1 net −0,35% (p 0,35), −null B +0,18% (p 0,63); H2 −0,31% (p 0,30), −null B +0,19% (p 0,53); niciun criteriu |
| FM | Idee proprie, sursă nouă: vremea (efectul de dispoziție, Hirshleifer–Shumway) — nebulozitatea zilnică Open-Meteo desezonalizată (procentila pe 30 de zile) în Seul și New York → BTC+ETH 24h; H1/H3 înnorat (p ≥ 0,8) → SHORT, H2/H4 senin (p ≤ 0,2) → LONG | ~1.030–1.130 ev. fiecare, MDE 0,54–0,62% | **respins** toate 4 (H1 −0,25%, H2 −0,21%, H3 −0,52%, H4 −0,27% la 24h). New York a ieșit cu **semn opus** (înnorat → crypto urcă, p 0,0001) → confirmare în FN |
| FN | Confirmarea semnului opus din FM pe perioada nevăzută iunie 2016 – mai 2020 (spot Coinbase orar, BTC+ETH): H1 New York înnorat → LONG, H2 senin → SHORT, 24h | H1 635 ev. (MDE 1,22%), H2 690 ev. (MDE 0,99%) | **neconfirmat**: H1 +0,08% (p 0,79), −null B −0,16%; H2 −0,21%; semnul opus din FM = zgomot |
| FO | Idee proprie, sursă nouă: fan tokenii Binance (PSG, JUV, ACM, ASR, LAZIO, BAR, ATM, CITY, PORTO, spot) și rezultatele din campionat (openfootball); H1 înfrângere → SHORT 24h, H2 victorie → LONG 24h, H3 LONG de la D−2 până la ziua meciului (48h) | H1 149 ev. (MDE 1,78%), H2 478 (1,40%), H3 785 (1,89%) | **respins**: H1 −0,12%; H2 −1,20% (p 0,0001, „vinde vestea" după victorii, dar short-ul invers câștigă brut +0,60% ≈ costul de 0,59% → fără confirmare); H3 +0,33% (p 0,49), bate null B +1,31% (p 0,007), dar 2023–24 negativi și fără top 5% negativ |
| FP | Idee proprie, surse noi: socurile KOSPI și ale petrolului (Yahoo, |r| ≥ p80 pe 252 de zile) → BTC+ETH 24h; H1 KOSPI → aceeași direcție (intrare 07:00 UTC), H2 petrol în sus → SHORT, H3 petrol în jos → LONG (intrare închiderea SUA + 1h) | H1 718 ev. (MDE 0,76%), H2 324 (1,01%), H3 320 (1,07%) | **respins**: H1 −0,57% (p 0,002, **semn opus**: crypto se întoarce după socul KOSPI, −null B −0,40% p 0,03) → confirmare în FQ; petrolul H2 −0,39%, H3 −0,35% |
| FQ | Confirmarea semnului opus din FP-H1 pe perioada nevăzută iunie 2016 – mai 2020 (spot Coinbase orar): soc KOSPI → crypto contrarian, 24h | 442 ev., MDE 1,54% | **neconfirmat**: −0,29% (p 0,48), 3 din 4 sezoane negative; semnul opus din FP = zgomot |
| FS | Lichiditatea TGA + RRP (Daily Treasury Statement + NY Fed; înainte „fără date” din cauza FRED): schimbarea pe 5 zile lucrătoare, procentila pe 252 de zile; H1 ≤ p20 (injectată) → LONG, H2 ≥ p80 (drenată) → SHORT, BTC+ETH, intrare D+2 00:00 UTC, 72h | H1 302 ev. (MDE 1,69%), H2 276 (1,89%) | **respins**. H1 e aproape: +0,76% (p 0,068), percentila 97 față de null B, −null C +1,04% (p 0,017), 5/7 ani pozitivi, fără top 5% +0,09%, dar pică Holm și −null B (+0,65%, p 0,13) → 4 din 6 criterii; o confirmare pe 2016–20 ar testa alt mecanism (RRP ≈ 0 atunci). H2 −0,10% |
| FT | Idee proprie, sursă nouă: furtunile geomagnetice (indicele Kp, GFZ Potsdam; Krivelyova & Robotti 2003: după furtuni randamentele bursiere scad) — maximul Kp al zilei ≥ 5 → SHORT BTC+ETH, intrare D+1 01:00 UTC, 72h, răcire 3 zile; H2 (Kp ≥ 6) | H1 308 ev. (MDE 1,94%); H2 114 ev. (MDE 2,28%) → sărit | **respins**: H1 −0,29% net (p 0,57), egal cu null B (+0,01%) și null C, 0 din 6 criterii |
| FU | Idee proprie, sursă nouă: cota DEX în volum (DefiLlama, volumul zilnic al tuturor DEX-urilor / volumul Binance futures BTC+ETH), procentila pe 90 de zile; H1 ≥ p90 (speculație on-chain în vârf) → SHORT, H2 ≤ p10 → LONG, 72h | H1 878 ev. (MDE 1,12%), H2 616 (1,44%) | **respins**: H1 −0,28% (p 0,31; prețul urcă după vârfuri, dar nesemnificativ), H2 +0,02% |
| FV | Idee proprie, sursă nouă: hack-urile crypto (lista DefiLlama, 1.479 de hack-uri) — hack ≥ 10 mil. USD → SHORT BTC+ETH 72h; H2: hack ≥ 5 mil. USD → short moneda rețelei atacate (BNB, SOL, ARB…) | H1 316 ev. (MDE 1,76%); H2 184 ev. (MDE 2,80%) → sărit | **respins**: H1 −0,59% net (p 0,17), sub null B (−0,21%), 0 din 6 criterii |
| FW | Idee proprie, sursă nouă: cererea la licitațiile Trezoreriei SUA (fiscaldata, bid-to-cover față de ultimele 12 licitații cu același termen); slabă → SHORT, puternică → LONG, 72h | 204 / 204 ev., MDE 2,25% / 2,06% | **sărit** fără putere, nenumărat |
| FX | Confirmarea lui FS-H1 (lichiditate injectată → long 72h) pe 2016–2020, spot Coinbase (TGA și RRP descărcate din 2014) | 164 ev., MDE 72h 3,15% | **sărit** fără putere, nenumărat; FS-H1 rămâne respins |
| — | Valuri de listări pe Binance futures (câte perpetue noi în 30 de zile → short BTC/ETH) | cache-ul nu are monedele delistate din 2021–22 (supraviețuire) | **sărit**, date incomplete, nenumărat; reluat cu date complete în GH |
| FY | Idee proprie, sursă nouă: șocurile yuanului (Yahoo `CNY=X`, fuga de capital chinez): randamentul zilnic USD/CNY, procentila pe 252 de zile; H1 ≥ p90 (devalorizare) → LONG, H2 ≤ p10 (apreciere) → SHORT, BTC+ETH, 72h | 300 / 298 ev., MDE 1,63% / 1,70% | **respins**: H1 −0,36%, H2 −0,64% (p 0,13; prețul urcă după aprecierea yuanului, dar nesemnificativ) |
| FZ | Idee proprie, sursă nouă: incertitudinea politicii economice (EPU zilnic SUA, Baker–Bloom–Davis; Demir et al. 2018): media pe 7 zile, procentila pe 90 de zile; H1 ≥ p90 → SHORT, H2 ≤ p10 → LONG, intrare D+2, 72h | 258 / 320 ev., MDE 1,995% / 1,97% | **respins**: H1 −0,79% (p 0,12; prețul urcă după vârfurile de incertitudine, nesemnificativ), H2 −0,09% |
| FR | Idee proprie, sursă nouă: tonul știrilor despre bitcoin (GDELT DOC 2.0, `timelinetone` zilnic, descărcat încet din cauza limitei 429), procentila pe 90 de zile; H1 ≤ p10 (știri foarte negative) → LONG contrarian, H2 ≥ p90 → SHORT, 72h | 576 / 570 ev., MDE 1,49% / 1,19% | **respins**: H1 +0,50% (p 0,17), +0,31% față de null B (p 0,39), fără top 5% negativ, 0 din 6 criterii; H2 −0,39% |
| GA | Idee proprie, sursă nouă: riscul geopolitic (GPR zilnic, Caldara–Iacoviello; Aysan et al. 2019), media pe 7 zile, vârf → SHORT, calm → LONG | 268 / 292 ev., MDE 2,16% / 2,29% | **sărit** fără putere, nenumărat |
| GC | Idee proprie, sursă nouă: indicele FEARS din vizualizări Wikipedia (Da–Engelberg–Gao 2015; 12 articole de frică economică fixate înainte: Recession, Unemployment, Bankruptcy, Inflation, Stock market crash…), d7 pe log-vizualizări, z pe 252 de zile; H1 ≥ p90 → LONG (revenire), H2 ≤ p10 → SHORT, intrare D+2, 72h | H1 340 ev. (MDE 2,07%) → sărit; H2 316 ev. (MDE 1,71%) | **respins**: H2 −0,83% (p 0,051, toți 7 ani negativi = semn opus: la frică minimă prețul urcă), dar față de null B doar −0,43% (p 0,32) → regim; confirmarea 2016–20 fără putere (MDE 2,79%) |
| GD | NVT Signal bitcoin (Kalichkin; în ER „fără date”, acum blockchain.com gratuit): capitalizare / media pe 90 de zile a volumului on-chain, procentila pe 365 de zile; H1 ≥ p90 → SHORT, H2 ≤ p10 → LONG, 72h | H1 342 ev. (MDE 1,94%); H2 182 ev. (MDE 2,81%) → sărit | **respins**: H1 −1,19% (p 0,012, semn opus = momentum în piața pe creștere), față de null B −0,60% (p 0,21); confirmarea 2016–20 fără putere (MDE 2,77%) |
| GB | Idee proprie, sursă nouă: vânzările în lipsă pe acțiunile crypto (FINRA Reg SHO zilnic, 1.758 de zile; Diether–Lee–Werner 2009), coș fix COIN/MSTR/MARA/RIOT, procentila raportului short/total; H1 ≥ p90 → SHORT, H2 ≤ p10 → LONG, 72h | H1 228 ev. (MDE 2,23%) → sărit; H2 266 ev. (MDE 1,54%) | **respins**: H2 +0,14% (p 0,71), 1 din 6 criterii |
| GE | Idee Mihai: anunț de delistare pe Binance (spot sau perp, CMS catalogul 161, 235 de perechi monedă–anunț, 2022–2026) → SHORT moneda delistată 72h, pe perpetua ei | doar 18 ev. cu perpetuă lichidă la +72h, σ 21% → MDE 24,1% | **sărit** fără putere, nenumărat |
| GF | Idee Mihai: snapshot de airdrop anunțat public → long înainte, short după; operaționalizat pe BNB (Launchpool/Megadrop/Launchpad, 79 de anunțuri 2020–2026) | H1 76 ev., MDE 4,93%; H2 cel mult la fel | **sărit** fără putere, nenumărat |
| GG | Idee Mihai: mișcări mari ale cotelor Polymarket → BTC 24h; operaționalizat pe probabilitatea de tăiere Fed la următoarea ședință (22 de ședințe, 2024–2026), salt zilnic ≥ 10 pp | H1 16 ev. (MDE 5,03%), H2 20 ev. (MDE 4,22%) | **sărit** fără putere, nenumărat |
| GH | Valuri de listări spot pe Binance (reluare a ideii sărite pe 30 dec. pentru date incomplete; acum CMS catalogul 48, complet 2017–2026, 452 de tokeni): procentila numărului pe 30 de zile; H1 ≥ p90 → SHORT, H2 ≤ p10 → LONG, 72h | H1 148 ev. (MDE 2,59%) → sărit; H2 406 ev. (MDE 1,64%) | **respins**: H2 +0,24% (p 0,56), 0 din 6 criterii |
| GI | Video Algovibes (Nasdaq intraday → crypto): banda de zgomot la deschiderea US (Zarattini–Aziz–Barbon) + breakout 8 bare + SMA16 crescătoare + ER20 > 0,40, 5m, stop 2×ATR, trailing 3,5×ATR, flat la închidere; în R pe riscul alocat | H1 BTC+ETH 942 tr. (MDE 0,29R) → sărit, descriptiv; H2 coș 312 monede 30.684 tr. (MDE 0,068R) | **respins**: H2 −0,25R net (brut +0,01R, cost 0,26R; −0,27% pe tranzacție), negativ în toți anii; peste null-ul cu intrări aleatoare (−0,31R), dar costul îl omoară. Descriptiv: BTC+ETH +0,07R (p 0,53; 2022–23 pozitiv, 2024–26 negativ) |
| GI-V | Varianta Fabio Valentini (contor și Holm separate): range 15 min US, închidere 5m peste range + peste maximul sesiunii anterioare + volum maxim + range sub media pe 10 zile, stop capătul opus, țintă 1R | V1 BTC+ETH 844 tr. (MDE 0,097R); V2 coș 29.371 tr. (MDE 0,037R) | **respinse**: V1 −0,07R (p 0,03, brut +0,05R, cost 0,12R), V2 −0,11R (brut +0,04R, cost 0,15R), negative aproape în toți anii |
| GJ | Video Algovibes „ETH momentum”: semnul randamentului pe 30 de zile, mereu în piață 1x, BTC și ETH separat (rudă directă T5, care avea stop și 36 de luni; FG = coș, altceva) | BTC 203 tr. (MDE 7,97% pe tranzacție), ETH 177 tr. (MDE 6,95%) | **sărit** fără putere, nenumărat |
| GK | Decizia Mihai: strategiile Algovibes pe piața originală — Nasdaq 100 (HistData 1m gratuit, 2010–2026, fără volum; costuri 1,5 bp/picior): K1 bandă de zgomot long (reguli GI); Fabio FA (long, peste range + maximul zilei anterioare), FB (ambele sensuri, range < media 10 zile), FC (range > media), țintă 1R; ORB „survivor” (stop 10% din range-ul zilnic, fără țintă) | K1 MDE 0,118R, FA 0,068R, FB 0,068R, FC 0,078R; ORB 0,193R → sărit | **K1 CÂȘTIGĂTOR în lot (5/5), NECONFIRMAT**: +0,088R net (p 0,009; +0,035% pe tranzacție), 1.520 tr., bate null-ul, 12 din 16 ani pozitivi, înainte de 2019 doar +0,03R; nu trece Holm cumulat (M_CUM 500); dispare la cost ≥ 2,5 bp/picior. **FA/FB/FC respinse** (−0,03…−0,04R). ORB descriptiv +0,04R (p 0,48) |
| GL | Algovibes, piața originală: aur zilnic (GLD 2004–2026), vot 3 din 5 semnale (stivă EMA 20/50/200, Stochastic RSI, Chaikin MF 20, Supertrend 10/3, mijloc Donchian 20), intrare la open-ul următor, stop 2×ATR trailing, țintă 1R, flip pe semnal opus; costuri 2 bp/picior + împrumut | MDE 0,083R (559 tr.) → rulează | **Respins**: −0,034R (p 0,25), brut −0,017R; long +0,03R, short −0,09R; 0/5 criterii. *Notă după revizionarea lui Mihai:* în videoclip, versiunea Algovibes are +4R (2016–18), +13R (2019–22) și +32R (2023–26). Versiunea noastră, cu parametri standard (cei din video nu sunt dați), are −9,9R, −4,9R și +2,6R pe aceleași perioade, deci nu-i reproduce. Parametrii nu se reglează după ce am văzut rezultatele. În plus, 2023–26 e chiar raliul aurului (×2), deci un sistem cu înclinație long câștigă din regim. |
| GM | Algovibes: regula calendaristică Larry Williams pe Nasdaq (QQQ 1999–2026, open→close, flat la închidere; 1,5 bp/picior), filtru sezonier generic învățat doar din trecut: H1 ziua săptămânii, H2 ziua de tranzacționare din lună, H3 turnul de lună | H1 MDE 0,051% (la limită) și H3 0,13% → sărite; H2 0,049% → rulează | **H2 respins**: −0,011%/zi (p 0,48), permutare pct 0,89, 56% ani pozitivi |
| GN | Algovibes „Volatility Edge”: VXX după structura la termen a futures VIX (decontări CBOE 2004–2026, indice sintetic VXX validat: corelație 0,997 în anii normali): H1 short în contango / plat, H2 short / long | MDE 0,165% și 0,197%/zi > poarta 0,15% | **sărit**, fără putere, nenumărat. *Notă după revizionarea lui Mihai:* în videoclip, 2026 −7,6% și +0,1%/an de la publicare; autorul spune că a oprit strategia. Concluzia nu se schimbă: nu e candidat. |
| GO | (corectat) Videoclipul „profesorului” Algovibes: Urquhart 30 min și Liu–Tsyvinski săptămânal sărite la cererea lui Mihai (moarte după 2021/2018); testat **trend-following Zarattini–Pagani–Barbon 2025** pe BTC (Bitstamp 2012–2026), reguli exacte din lucrare: 9 canale Donchian 5–360 de zile, stop care doar urcă pe mijlocul canalului, țintă de volatilitate 25%, 10 bp | MDE 0,036%/zi → rulează | **Aproape câștigător, NU câștigător**: +0,088%/zi (p < 0,0001), CAGR 36%, Sharpe 1,81, DD 19% (BTC pasiv: DD 85%); bate null-ul de expunere (pct 0,997), **trece Holm cumulat**, pozitiv pe zilele nevăzute de lucrare (+0,12%/zi); pică criteriul anilor (9 din 14 pozitivi = 64% < 67%). Pozitivul nevăzut vine din 2012–2014 (CAGR +117%); **după publicare** (20 mar. 2025 – dec. 2026): CAGR −3%, Sharpe −0,26 |
| GP | Corecția lui Mihai: regula Larry Williams din video e un **breakout de volatilitate**, nu una calendaristică: buy stop la open + 0,5 × range-ul de ieri, sell stop la open − 0,5 × range, ieșire la închidere; Nasdaq 100 (HistData 5m, 2010–2026), 1,5 bp/picior | MDE 0,043% → rulează | **Respins (neconcludent)**: +0,0275% pe tranzacție (p 0,076; brut +0,058%, +6,9 puncte față de 10,3 în video), 2.786 tranz.; bate permutarea (pct 1,00), 11 din 16 ani pozitivi, dar nu e semnificativ, iar fără top 1% devine negativ; dispare la ≥ 3 bp/picior |
| GQ | Cererea lui Mihai: MSS „corect” ICT 2022 contra scannerului actual (DCA-1H), pe universul nevăzut (315 perpetue A fără cele 12 SEARCH, dec. 2021 – nov. 2026), motorul scannerului neschimbat, bani pe risc total alocat + slippage după lichiditate: A = DCA-1H + displacement (corp ≥ 1×ATR) + FVG; B15/B1H = ICT complet (bias 4h, sweep în killzone, MSS cu displacement, intrare FVG∩OTE 0,62–0,79, stop dincolo de sweep, țintă lichiditatea opusă); C = A + sweep + killzone cu scara păstrată | A MDE 0,104, B15 0,117 → rulează; B1H 0,191 și C 0,210 → sărite | **Ambele respinse**: A −0,063 (p 0,08), mai rău decât REF; B15 **−0,108** (p 0,009, semnificativ negativ), câștigă 29%. Referința DCA-1H pe aceleași monede: **−0,042** (p 0,006) — reconfirmă AX-b: scannerul actual pierde în bani |
| — | Ideile lui Mihai: (1) gap-ul CME de weekend = **DW**, (2) expirarea Deribit / pin = **DO** | — | duplicate, sărite, nenumărate |
| GS | Ideea lui Mihai #3: turn-of-month pe BTC/ETH (Bitstamp zilnic): ultimele 2 + primele 3 zile, long, minus controlul pe zilele obișnuite din aceeași lună, cost 0,14% | BTC MDE 1,98% → rulează; ETH 2,87% → sărit | **Respins**: BTC +0,62% net (p 0,33), TOM brut +2,1% față de control +1,3%, null pct 0,94, 62% ani pozitivi |
| GR | Strategia MSS a lui Mihai (exemplul ONDO, cu precizările din 31 dec.): sweep la un extrem evident, displacement + FVG, MSS 4h, picior sweep → displacement, activare la 0,5, scară 30/30/40 la 0,618/0,786/0,886, stop dincolo de origine, TP jumătate + trailing (4 variante a–d), simetrică; B fără 0,886, C FVG în OTE, D killzone; core-12 primar, universul A ca extensie declarată | core-12 MDE 0,35–0,68; universul A 0,16–0,31 > 0,15 | **sărit**, fără putere, nenumărat |
| — | Verificarea cerută de Mihai: setup-urile DCA1HX (38 de monede, 15–31 dec., **reconstruite** din date publice; jurnalul live cere cheia CryptoIntel) recalculate cu varianta MSS | — | **NU e dovadă** (aceleași date, 16 zile). Lane: −0,36 pe 47 de tranzacții. Varianta Mihai: +3,3 … +4,5 (trailing a–c) pe 32, dar doar datorită pozițiilor încă deschise; pe cele închise −2,0 … −3,2. Raport: `backtests/verificare_dca1hx_mss_20261231/` |
| GR2 | Strategia MSS a lui Mihai cu DOUĂ intrări (50% la 0,618, 50% la 0,786), restul identic cu GR, trailing a–d (m = 4) | core-12 MDE 0,33–0,34; universul A 0,150–0,156 > 0,15 (B_d 0,1503, la limită) | **sărit**, fără putere, nenumărat; același număr de tranzacții ca la 30/30/40 |
| — | Verificarea DCA1HX cu scara 50/50 (aceleași 71 de setup-uri reconstruite) | — | **NU e dovadă**. Aceleași 32 de umpleri. Totaluri a/b/c/d: +4,8 / +5,9 / +5,2 / +0,4; pe cele închise (26–28): −2,9 / −1,8 / −2,5 / −0,4 (d, 28 închise). Lane: −0,38 pe cele 45 închise. `raport-verificare-dca1hx-mss-50.md` |
| GR3 | Strategia MSS a lui Mihai 50/50 cu timeframe-ul coborât o treaptă (context 1h, execuție 15m; reguli identice în bare), trailing a–d, universul A cu 5m (dec. 2021 – nov. 2026). Notă: bug de lichiditate în GQ (volum × preț) găsit și ocolit | MDE 0,088–0,093, toate 4 rulează | **Respins**: ~3.860 de tranzacții pe 248 de monede; bani +0,005 / +0,008 / +0,019 / +0,005 (p 0,61–0,89); brut +0,05, costurile mănâncă ~0,045; fără top 1% negativ; prima jumătate negativă; 2023 −0,13; câștigătoare 40% |
| GQ (corectat) | Refacerea lotului GQ (MSS ICT 2022) cu filtrul de lichiditate corectat. În v1 se calcula volum × preț, deși coloana 5 din fișierele 5m e deja volum în $; cerut de Mihai | MDE: A 0,082, B15 0,093, **B1H 0,142 (trece acum)**, C 0,151 (sărit) | **Respins, verdict neschimbat**: universul corect are 310 monede (față de 207 în v1). REF DCA-1H −0,043 (p 0,001); A −0,049 (p 0,10); B15 −0,137 (p 0,0001); B1H −0,092 (p 0,09). Rezultatele v1 sunt păstrate în `v1_*` |
| GT | Idee Mihai #1: coada validatorilor Ethereum (validatorqueue.com; beaconcha.in cere cont): coadă ≥ p90 pe ultimele 90 de observații după Merge; H1 coadă de ieșire → SHORT ETH 72h, H2 coadă de intrare → LONG ETH 72h. Istoricul e doar săptămânal până în mai 2025 | H1 135 ev., MDE 2,43%; H2 115 ev., MDE 3,35% | **sărit** fără putere, nenumărat |
| — | Idee Mihai #2: vârfuri Google Trends „bitcoin” → short BTC 7 zile | — | **sărit, aceeași familie** cu BY (atenția publicului din vizualizări Wikipedia → short; respins) și GC (FEARS); Google Trends nu are nici API public stabil (doar extragere cu limite anti-bot). Nenumărat |
| — | Idee Mihai #3: evenimente programate altcoin (upgrade de mainnet / conferință, tip CoinMarketCal) → long 7 zile înainte, short după | rms 7 zile altcoin 14,3% → MDE 2% cere ~1.450 de evenimente (m = 2) | **sărit**: aceeași familie cu GF (snapshot anunțat: long înainte, short după, MDE 4,9%) și DA/BM (deblocări programate); CoinMarketCal cere cont pentru istoric. Nenumărat |
| GU | Idee proprie: periodicitatea intraday Heston–Korajczyk–Sadka (randamentul monedei la aceeași oră UTC în ultimele 20 de zile), long−short decile ținute 1h, universul A (~66 de monede/oră, 48.478 de ore) | MDE 0,032%/oră < 0,05% | **Respins**: brut +0,006%/oră, cât null-ul cu ora opusă (+0,004%; diferență p 0,78); net −0,27%/oră după costul de 0,28%; efectul HKS din acțiuni nu există în crypto |
| GV | Idee Mihai #1: prima Coinbase orară pe BTC (Coinbase BTC-USD / Binance spot), z pe 7 zile, \|z\| ≥ 2; H1 long 4h, H2 short 4h, H3 long 24h, H4 short 24h (BB avusese alt design — z pe 30 de zile, prag 2,5 — și n-a rulat niciodată cu semn) | MDE 0,24% / 0,25% (4h, poarta 0,40%), 0,81% / 0,92% (24h, poarta 1%) → toate rulează | **respins**, 0 din 4: net −0,05% / −0,03% / +0,09% / +0,06% (p ≥ 0,21); H2 are +0,11% brut peste ambele null-uri, dar costul de 0,14% îl mănâncă și din 2023 e negativ în fiecare an |
| GW | Idee Mihai #2: fade după listarea spot pe Binance (direcția SHORT fixată din literatură), 24h / 72h relativ la BTC; ora listării = prima lumânare XXXUSDT, lichid ≥ 1 mil. $ în 24h | 216 listări, σ 21% / 54%, MDE 7,7% / 19,7% | **sărit** fără putere, nenumărat (familia CT, același zgomot al tokenilor noi) |
| GX | Idee Mihai #3: gap-ul de deschidere SPY (ajustat la dividende) → BTC perp 5m, intrare 9:35 NY, 4h; H1 semnul gap-ului toate zilele, H2 doar gap ≥ p80 | H1 1.724 de zile (2020–2026), MDE 0,23% → rulează; H2 MDE 0,62% → sărit | **H1 respins, semn opus puternic**: −0,31% net (brut −0,17%, t ≈ −4), 0 din 7 ani pozitivi; BTC merge **contra** gap-ului, în trepte pe chintile; inversul e descriptiv și cere confirmare (GX2) |
| GY | Idee proprie (explicația lui GX): SPY merge contra propriului gap open → close? Direcția FADE din literatură (Berkman et al. 2012; Lou–Polk–Skouras 2019), feb. 1993 – nov. 2026, 3 bp/zi; H1 toate zilele, H2 gap ≥ p80 | H1 8.508 zile, MDE 0,032% → rulează; H2 0,100% → sărit | **respins**: −0,020%/zi net (brut +0,010%, p 0,06), 9 din 34 ani pozitivi; SPY nu-și inversează gap-ul, deci inversarea lui BTC din GX nu vine din SPY |
| GZ | Idee proprie: este inversarea din GX un tipar general? Gap-ul de deschidere Nikkei (00:00 UTC) și DAX (Xetra 9:00 Berlin) → BTC FADE 4h, direcția fixată din GX | 1.674 / 1.747 zile, MDE 0,17% / 0,17% → ambele rulează | **respins**: −0,17% / −0,20% net (brut −0,03% / −0,06%), 0 din 7 ani; inversarea e doar la New York |
| GX2 | Confirmarea preînregistrată a inversului din GX pe perioada nevăzută 2015–2019 (BTC/USD spot Bitstamp 5m): gap SPY > 0 → SHORT BTC 4h | 1.258 de zile, MDE 0,26% | **neconfirmat**: fade brut −0,03% (p 0,57), fără trepte pe chintile; inversul există doar în 2020–2026, unde a fost văzut |
| HA | Confirmarea lui GK-K1 (banda de zgomot long, reguli neschimbate) pe altă piață: DAX (HistData GRXEUR 1m, Xetra 09:00–17:30, 2010–2026) | 2.010 tranzacții, MDE 0,091R | **neconfirmat**: −0,039R net (p 0,22), brut +0,098R peste null, dar cost 0,138R; 7 din 16 ani; din 2018 −0,106R |
| HB | Mihai: structura la termen a VIX (VIX/VIX3M, Yahoo) → BTC: H1/H2 backwardation (R ≥ 1) → long 24h/72h; H3/H4 contango adânc (p ≤ 0,10) → short 24h/72h | 126 / 68 / 217 / 121 ev., MDE 2,83% / 5,81% / **0,98%** / 2,35% → doar H3 rulează | **respins**: H3 −0,10% net (p 0,57), brut +0,04%; nimic peste null B/C |
| HC | Mihai: spread-ul de credit HYG/LQD (Δ zilnic, percentilă 252z) → BTC: H1/H2 lărgire → short 24h/72h; H3/H4 îngustare → long; duplicat de ET-H2 doar dacă Jaccard ≥ 0,5 (a ieșit 0,21) | 176 / 146 / 159 / 131 ev., MDE **1,25%** / 3,29% / 2,32% / 3,08% → doar H1 rulează | **respins**: H1 −0,41% net (p 0,058), brut −0,27% (BTC urcă ușor după lărgire); față de null B −0,17% (p 0,45) |
| HD | Mihai: trendul DXY față de media de 200 de zile → BTC 72h: H1 spargere în sus → short; H2 spargere în jos → long; H3 regim permanent (short peste medie, long sub) | 31 / 33 / 710 ev., MDE 4,41% / 3,75% / **1,11%** → doar H3 rulează | **respins**: H3 −0,10% net (p 0,62), brut +0,04%; față de null B −0,12% |
| — | Mihai: USD/JPY scade brusc (unwind carry) → short BTC 72h | — | **duplicat exact, nenumărat**: ET-H1 (același semnal; 72h măsurat descriptiv +0,37%, p 0,45); înlocuit cu HG |
| HE | Mihai: raportul put/call pe acțiuni CBOE (fișierele zilnice publice, 2019–2026) ≥ p90 din 252z → long BTC 24h/72h, contrarian | 181 / 125 ev., MDE **1,22%** / 2,54% → doar H1 rulează | **respins**: −0,17% net (p 0,45); descriptiv 72h −0,91% (BTC scade în continuare, mai ales 2022), nu bate null B |
| HF | Mihai: indicele MOVE (Yahoo `^MOVE`) → short BTC: H1/H2 salt zilnic ≥ p90 24h/72h; H3/H4 nivel ≥ p90 24h/72h | 183 / 166 / 289 / 134 ev., MDE **1,38%** / 2,98% / **1,43%** / 3,34% → H1, H3 rulează | **respins**: H1 −0,28%, H3 −0,01% net; nimic peste null B |
| HG | Idee proprie (înlocuiește yenul): raportul cupru/aur (CPER/GLD ajustate) urcă brusc ≥ p90 → long, cade ≤ p10 → short, 24h/72h | 173 / 153 / 187 / 160 ev., MDE **1,49%** / 2,84% / **1,53%** / 3,15% → H1, H3 rulează | **respins**: −0,35% / −0,34% net, ambele direcții pierd |
| — | Mihai: TGA / ON RRP săptămânal → BTC | — | **duplicat exact, nenumărat**: FS (TGA+RRP pe 5 zile, injectare → long / drenare → short, 72h, respins); confirmarea FX sărită; înlocuit cu HI |
| — | Mihai: deriva dinaintea FOMC (long 24h înainte de anunț); CPI peste/sub consens | — | **duplicat exact, nenumărat**: CN-H4 (sărit fără putere); consensul CPI nu e gratuit → varianta de calendar HJ |
| HH | Mihai: creșterea pe 7 zile a ofertei USDT+USDC (DeFiLlama) ≥ p90 din 365z → long, ≤ p10 → short, 72h și 24h (Jaccard cu BW 0,12) | 78 / 155 / 194 / 373 ev., MDE 4,00% / 2,50% / **1,49%** / **1,00%** → doar 24h rulează | **respins**: long +0,14% (p 0,58), short +0,07% (p 0,67) |
| HI | Idee proprie (înlocuiește TGA): anunțurile de cumpărare BTC ale Strategy (registrul strategy.com, ora din EDGAR), ≥ 100 BTC → long 24h/72h | 122 ev., MDE **1,65%** / 2,29% → doar H1 | **respins**: −0,29% net (p 0,35) |
| HJ | Mihai (varianta de calendar): zilele de anunț macro SUA (Savor–Wilson), long 01:00 UTC + 24h; H1 CPI, H2 NFP, H3 FOMC, H4 reuniunea (date BLS + calendarul CN) | 81 / 81 / 54 / 214 ev., MDE 2,40% / **1,86%** / 3,23% / **1,41%** → H2, H4 | **respins**: NFP +0,04%; reuniunea +0,38% (p 0,12), 2 din 6 condiții (pică Holm, diferențele față de null-uri, fără top 5%) |
| HK | Mihai (a): Algovibes pe Nasdaq 100 (HistData 1m, 2010–2026), reguli originale din videoclipuri/lucrări: H1 banda de zgomot originală Zarattini–Aziz–Barbon (ambele sensuri, verificări la :00/:30, fără VWAP); H2 ORB pe prima bară de 5m (stop capătul opus, țintă 10R); H3 fade după NFP (08:35 → 09:30) | 3.047 / 3.683 / 171 tr., MDE **0,033%** / **0,030%** / 0,079% → H1, H2 | **respins**: H1 +0,015% net (p 0,15; brut +0,045% peste permutări, dar 9/16 ani, negativ fără top 1%, −0,015% la 3 bp); H2 +0,003% (p 0,73); H3 sărit fără putere |
| — | Mihai (b): replicarea lui CH-H3 (soldul de stablecoin pe burse scade → short BTC) doar pe date nevăzute | — | **nerulat, nenumărat**: datele DeFiLlama pe burse încep în nov. 2022 și sunt folosite integral; CJ (fără Binance) picase; ~2 zile noi = 0 evenimente |
| — | Mihai (c): replicarea curată a lui BC | — | **nerulat, nenumărat**: toate piețele istorice independente încercate (BD, BE, BF, BI, CE, EG, EI); ~3 zile noi = ~2 semnale; doar o urmărire înainte cu regula înghețată (~2–4 ani) |
| HL | Mihai #1 (1 ian.): dominanța USDT (USDT.D ≈ cap. USDT / 18 active Coin Metrics), schimbarea pe 7 zile, percentila pe 365 de zile: H1 ≥ p90 → SHORT 72h, H2 ≤ p10 → LONG 72h; H3/H4 aceleași pe 24h (declarate înainte de MDE). Jaccard cu HH 0,05–0,10; 61–74% din zile = extremele randamentului BTC pe 7 zile (limitare declarată) | 99 / 92 / 220 / 203 ev., MDE 3,24% / 3,18% / **1,62%** / **1,27%** → H3, H4 rulează | **respins**: H3 −0,17% (p 0,54, brut −0,03%), H4 +0,17% (p 0,44, mediana −0,13%, negativ fără top 5%); H1/H2 sărite |
| — | Mihai #2 (1 ian.): aSOPR sub 1 mai multe zile la rând → long 72h / euforie → short | bitcoin-data.com gratuit doar din 2023 (Coin Metrics community: SOPR interzis); 48 de serii de 3 zile, 29 de vârfuri ≥ p95 → MDE ≈ 3,5% | **sărit** fără putere, nenumărat |
| — | Mihai #3 (1 ian.): funding Binance − media Bybit/OKX la extrem → BTC/ETH 24h | — | **duplicat, nenumărat**: aceeași familie cu BL (funding Bybit − Binance pe aceeași monedă, BTC/ETH incluse, semn opus) și BJ (HL − Binance, H3 = confirmarea BL, picată); datele Bybit pentru BTC/ETH sunt deja văzute, deci nu poate fi nici confirmare curată |
| HM | Mihai #1 (1 ian. seara): raportul ETH/BTC (perpetue Binance) la extrem față de ultimele 365 de zile, pereche neutră, contrarian: H1 ≤ p5 → long ETH / short BTC 72h; H2 ≥ p95 → invers 72h; H3/H4 aceleași pe 24h (declarate înainte de MDE) | 155 / 48 / 428 / 121 ev., MDE **1,02%** / 3,12% / **0,32%** / **1,17%** → H1, H3, H4 rulează | **respins**: H1 −0,11% (p 0,53), H3 −0,15% (brut −0,01%, doar costul), H4 −0,22%; H2 sărit |
| HN | Mihai #2 (1 ian. seara): hashprice BTC = (144 × subvenția + comisioane Coin Metrics) × preț / dificultate (blockchain.info), schimbarea pe 7 zile, percentila pe 365 de zile: H1 ≤ p10 → LONG 72h (capitulare miner), H2 ≥ p90 → SHORT 72h; H3/H4 pe 24h. Ajustarea negativă mare de dificultate = duplicat CM-H2 (13 ev.). Corelația cu randamentul BTC pe 7 zile 0,78 (limitare declarată) | 103 / 99 / 203 / 199 ev., MDE 2,62% / 2,80% / **1,61%** / **1,19%** → H3, H4 rulează | **respins**: H3 +0,02% (p 0,95), H4 −0,22% (p 0,28); H1/H2 sărite |
| — | Mihai #3 (1 ian. seara): persistența fluxurilor ETF BTC spot (mai multe zile la rând de intrări/ieșiri mari) → continuare 24–72h | aceeași sursă TFTC ca CG (din ian. 2024, 759 de zile): 3 zile la rând ≥ p80 / ≤ p20 = 22 / 17 serii; 5 zile cu același semn = 32 / 17 | **duplicat** (familia CG, respins) **și fără putere**, nenumărat |
| HO | Mihai #1 (1 ian. noaptea): dezechilibrul taker orar extrem pe BTCUSDT + ETHUSDT (taker_buy/quote_vol al barei 1h, decila pe ultimele 720 de ore), ambele sensuri: continuare (H1/H3/H5/H7) și revenire (H2/H4/H6/H8), 4h și 24h, pauză = orizontul; Holm m = 8. Diferit de AW (zilnic, jumătatea A) și G (absorbție cu preț plat) | 9.130 / 3.469–3.540 ev., MDE **0,08–0,09%** (4h) / **0,36–0,37%** (24h) → toate 8 rulează | **respins, toate 8**: net −0,12% … −0,28%; brut ±0,02% pe 4h, cel mult +0,14% pe 24h (cât costul); nu bat null B |
| HP | Mihai #2: salt de open interest pe 4h (OI în monede, arhiva metrics, ≥ p90 pe 720 de ore) cu prețul plat (\|mișcare 4h\| ≤ p30), BTC/ETH/SOL 2022–2026; sensul poziționării = semnul fluxului taker din fereastră; H1 breakout / H2 fade, 24h | 1.348 ev., MDE **0,61%** → ambele rulează | **respins**: H1 −0,05% (brut +0,09%), H2 −0,23% (brut −0,09%) |
| HQ | Mihai #3: portofoliu transversal săptămânal pe top 30 perpetue lichide (cu delistate), quintile 6/6, luni 06:00 UTC, cost dus-întors întreg + funding; H1 reversal (long slabi / short tari), H2 momentum; plus verificarea pe jumătăți 2020–22 / 2023–26. BR (613 monede) fusese sărit fără putere | 326 de săptămâni, σ 6,1%, MDE **1,05%**/săpt. → ambele rulează | **respins**: H1 reversal −0,81%/săpt. (p 0,017, sub permutări); H2 momentum **+0,48%/săpt.** (p 0,16), bate 99% din permutări, ambele jumătăți pozitive, 4/6 ani, dar fără cele mai bune 5% din săptămâni −0,38%, mediana −0,06% → pică Holm și criteriul fără vârfuri; nu e candidat |
| HR | Mihai #2 (a doua listă din 1 ian.): cascada de lichidare / capitularea orară pe BTCUSDT + ETHUSDT — bară 1h cu umbră ≥ 50% din range, volum în decila de sus (720h) și scăderea OI în monede în decila de jos în aceeași oră; JOS (umbră jos) / SUS (umbră sus), revenire vs continuare, 4h și 24h, Holm m = 8, din 2022. Diferit de EY (lichidări zilnice), FA, G, HO (fără OI), HP (OI în creștere). Ideea 1 (prima Coinbase extremă, continuare/revenire) = **dup GV** (revenirea = semnul opus al acelorași evenimente, brut deja negativ), ideea 3 (pinning max-pain Deribit) = **fără date** (fără OI istoric pe strike) — ambele nenumărate | 625 / 235 ev. (4h), 514 / 217 (24h), MDE **0,44% / 0,71%** și **0,92% / 1,50%** → toate 8 rulează | **respins, toate 8**: net −0,04% … −0,24%; brut ±0,05% (4h) și ±0,10% (24h), sub costul de 0,14%; nu bat null B sau C |
| HS | Mihai (a), a treia listă din 1 ian.: prima kimchi de piață (seria CF, percentila pe 90 de zile) — partea de **jos** (discount coreean, p ≤ 0,10) → LONG BTC; H1 24h, H2 72h. Partea de sus (revenire după primă mare) = **dup CF** (24h și 72h deja văzute), nenumărată. Idea (b) pinning max-pain = **fără date** (ca în HR), nenumărată | 390 / 173 ev., MDE **0,78%** / 2,07% → H1 rulează, H2 sărit | **respins**: H1 −0,07% net (brut +0,07%), p 0,63; nu bate null B sau C |
| HT | Mihai (c): indicele „altcoin season” (câte din top 50 altcoins perpetue, cu delistate, au bătut BTC pe 90 de zile), pragurile publice 75% / 25% → pereche 50% BTC / 50% coș (din CL), 72h primar, 7 zile descriptiv; H1/H2 altseason revenire/continuare, H3/H4 bitcoin season revenire/continuare, Holm m = 4. Diferit de CL (Δ dominanță 7 zile + lățime SMA20), HM, FG | 73 / 73 / 201 / 201 ev., MDE 2,07% / 2,07% / **0,97%** / **0,97%** → H3, H4 rulează | **respins**: H3 −0,05% (brut +0,11%, p 0,75), H4 −0,27% (p 0,10); 7 zile descriptiv H3 +0,03%, doar din 2021; H1/H2 sărite fără putere |
| HU | Mihai #2 (lista din 2 ian.): expirarea lunară a futures-urilor CME BTC (ultima vineri, 16:00 Londra, cu zilele lucrătoare corectate), mișcarea perpetuei pe cele 112 ore până la decontare → H1 revenire / H2 continuare 24h, H3 / H4 la 72h, Holm m = 4; null C = celelalte vineri cu aceeași mișcare. Legătura cu DO (aceleași vineri, dar derivă necondiționată) declarată. Ideea 1 Google Trends = **fără date gratuite** (doar extragere cu limite anti-bot) și **fără putere** (același design pe Wikipedia zilnic: MDE 72h 3,27%); ideea 3 coada validatorilor ETH = **dup GT** (aceeași sursă săptămânală, GT fără putere, 7 zile e mai rău) — nenumărate | 83 de expirări, MDE 24h **1,42%**, 72h 2,67% → H1, H2 rulează, H3, H4 sărite | **respins**: H1 +0,14% (p 0,57; bate null B la pct. 99 și null C, p 0,009, dar 4/7 ani, negativ fără top 5%), H2 −0,42%. **Descriptiv, nepromovat:** revenirea la 72h (H3, sărită fără putere) +1,19% net, p 0,008, −null C +2,18% (p 4·10⁻⁶), 5/7 ani; confirmare posibilă doar prin observare înainte |
| HV | Mihai #1 (lista a doua din 2 ian.): prima Coinbase BTC orară (Coinbase BTC-USD / Binance spot), z față de ultimele 90 de zile, |z| ≥ 2; H1 z ≥ 2 long, H2 z ≥ 2 short, H3 z ≤ −2 short, H4 z ≤ −2 long, toate la 72h, Holm m = 4. Partea de 24h = **dup GV** (aceeași serie, ambele sensuri, 24h respins), netestată. Ideea 2 skew 25-delta Deribit → revenire 72h/7z = **dup CI** (aceeași arhivă din dec. 2024; 72h deja văzut descriptiv acolo, −0,36%; 7 zile MDE ≈ 2,6%); ideea 3 schimbarea săptămânală RRP + TGA → BTC 7z = **dup FS** (aceeași serie; 7 zile MDE ≈ 2,6%, 72h respins în FS) — nenumărate | 131 / 131 / 158 / 158 ev., MDE 72h 3,34% / 3,34% / 2,58% / 2,58% (σ 72h 5,6–6,6%) | **sărit** fără putere, toate 4, nenumărat; contor neschimbat |
| HW | Mihai #1 (lista a treia din 2 ian.): abaterea DAI de la 1 $ (Coinbase `DAI-USD` orar, apr. 2020 – delistare mai 2026), media zilei − 1, z pe 90 de zile, |z| ≥ 2; H1 peste peg → short BTC 24h, H2 peste peg → long 24h, H3 sub peg → short, H4 sub peg → long, H5–H8 la fel 72h, Holm m = 8. Diferit de EC (USDT; Jaccard 0,03 / 0,07). USDe (istoric din 2024) și USDC (fără piață USD pe Coinbase) fără date | 69 / 86 ev. la 24h, 42 / 46 la 72h; MDE 1,61% (H1, H2), 2,26% (H3, H4), 3,98–5,49% (72h) → doar H1, H2 | **respins**: H1 −0,61% (p 0,02, semn opus), H2 +0,33% (p 0,20; −null B +0,20%, p 0,46; fără top 5% −0,01%). Descriptiv: 212 zile cu DAI > 1,003 $, 3 sub 0,997 $ |
| HX | Mihai #3: comisionul mediu ETH (Coin Metrics FeeTotNtv/TxCnt), z ≥ 2 pe 90 de zile → perechea 0,5 ETH − 0,5 BTC; H1 long ETH / short BTC 72h, H2 invers 72h, H3 / H4 la 168h, Holm m = 4. Diferit de BT (ETH outright; contaminare parțială declarată). Ideea #2 comisionul BTC / mempool → BTC 24–72h = **dup BT-H2** (aceeași serie, 24h respins, 72h văzut descriptiv), nenumărată | 70 ev. la 72h (MDE 1,54%), 49 la 168h (2,82%) → H1, H2 | **respins**: H1 +0,04% (p 0,88), H2 −0,32% (p 0,23); niciunul nu bate null B sau null C |
| FJ | Idee proprie, sursă nouă: activitatea de guvernanță DAO pe Snapshot (1.120 de spații cu id CoinGecko, 36.069 de propuneri) — creșterea voturilor pe 30 de zile, transversal, quintile, 72h | max. 16 monede active pe formare (< 20) | **sărit** fără putere, nenumărat |
| FK | Idee proprie: creșterea TVL pe 30 de zile (DeFiLlama, datele BG), transversal, quintile, 72h (BG testase doar șocuri zilnice) | max. 17 monede pe formare (< 20) | **sărit** fără putere, nenumărat |
| DA | Deblocări mari de tokeni (≥ 2% din oferta în circulație, toate categoriile cliff în afară de „noncirculating”, DeFiLlama) → short 72h de la D−1 | 1.123 de deblocări, doar 309 pe perpetuu lichid; MDE 4,32% > 2% | **sărit** fără putere (ca BM, la pragul de 1%) |

## Zidurile false din registrul de ordine (idee Mihai, evaluare)
- **Nu se poate testa cinstit cu bookDepth**: fotografii la ~30 s, doar sume pe benzi ±1–5% (±0,2% abia din 2026);
  nu se vede zidul la un preț anume, nu se poate deosebi anularea (spoofing) de umplere, iar benzile se mută cu prețul.
- Ar cere colectare live (websocket Binance cu registrul complet la 100 ms + tranzacții, BTC/ETH), 2–3 săptămâni de
  date pentru praguri, preînregistrare, apoi confirmare pe săptămânile următoare. Nepornit: e decizia lui Mihai.
- **30 dec.: aprobat de Mihai și PORNIT pe PC** (`D:\FalseWalls`, codul în `tools/false_walls/`). BTC/ETH, doar
  evenimente (zid apare / dispare, retras sau consumat, plus urmărirea la 1h/4h/24h/72h), ~70 MB memorie, câțiva MB pe zi,
  curățenie automată, butoane de pornire/oprire/stare pe Desktop. Nu face tranzacții și nu are lane. Testul e preînregistrat
  în `backtests/lotDD_ziduri_false_live/`: 14 zile de calibrare doar pe mărimi nesemnate, apoi H1–H4. Contorul nu crește
  până la rularea cu semn.

## Gaussian Channel zilnic (video Michael Automates) — lotul CR: sărit fără putere
- H1 long-only: MDE 4,63% (A) / 4,06% (seif) per tranzacție, peste poarta de 2%; H3 long + short: 2,35% / 2,11%;
  H2 (diferența zilnică față de EMA200): MDE 0,13% / 0,15% pe zi-monedă (≈ 50% pe an), peste poarta de 0,03%.
- Un sistem de trend zilnic pe ~6 ani de perpetue nu poate deosebi Gaussian de EMA200. Nenumărat.
- Videoclipul („Automate Gaussian Channel Strategy with Claude AI”, văzut integral prin transcriere) nu dă reguli în plus:
  numește doar „v3.3”, graficul zilnic și decizia o dată pe zi după închidere; restul e Signum/automatizare și reclamă.
  Strategia „fast re-entry” pe care o declară mai bună e plătită (masterclass), deci netestabilă.
- Reproducere descriptivă pe BTC (1 mar. 2024 – 30 nov. 2026, regula CR, net de costuri): 24 de tranzacții, capital ×1,28
  (+28%), buy & hold −2,6%. Ultima tranzacție (intrare 20 aug. 2026, +16,3% în 64 de zile) corespunde cu cea din video
  (69.200 → 81.200, +17%), deci implementarea e aceeași regulă. El afișează +61% (probabil altă fereastră, fără costuri sau
  cu altă ieșire). Pe o singură monedă cu ~2 tranzacții mari care fac tot câștigul, cifra nu are valoare statistică;
  pe 200 de monede testul nu are putere (vezi mai sus). Nenumărat.
  Preînregistrarea și puterea: `backtests/lotCR_gaussian_channel_20261231/`.

## Candidatul BC (#117), imaginea de portofoliu (post-hoc, descriptiv; `portofoliu_bc.py`)
Fiecare semnal deschide un short pe 72h, cu același notional N. Câștigul se socotește net de costuri și funding.
- **Câștig:** total **+14,4 N** în 6 ani (1.144 de tranzacții). Fiecare an e pozitiv: 2021 +1,2 N, 2022 +1,7,
  2023 +0,9, 2024 +3,1, 2025 +4,8, 2026 +2,6.
- **Scădere maximă:** −2,5 N. **Luni:** 48 din 72 pozitive. Sharpe lunar anualizat **1,15**. Cel mult **11** poziții
  simultane.
- **Risc de coadă:** cea mai rea tranzacție a pierdut **−81% din notional**, un short fără stop pe o monedă care a
  explodat. Cele mai bune 10 tranzacții aduc 3,5 N din cele 14,4 N.
- **Exemplu pe cont:** cu N = 5% din cont, ar fi ~+72% în 6 ani, adică ~9–10% pe an, cu o scădere maximă de ~13% și
  −4% dintr-o singură tranzacție în cel mai rău caz.
- **Stop de siguranță** (post-hoc, descriptiv; `stop_bc.py`; ieșire la nivelul stopului plus 0,5% slippage suplimentar):

  | Variantă | Medie pe tranzacție | Stopuri atinse | Cea mai rea tranzacție |
  |---|---|---|---|
  | fără stop | +1,26% | 0 | −81% |
  | stop 40% | +1,11% | 19 | −42% |
  | stop 25% | +1,02% | 51 | −27% |
  | stop 15% | +0,89% | 153 | −19% |

  Stopul taie coada cu un cost mic. Nivelul e ales după date, deci nu e o regulă validată.
- **CE (31 dec.):** regula BC aplicată neschimbat pe BtcTurk (retailul turc, 793 de evenimente, cu putere) dă +0,52%
  pe 72h, cât controlul: mecanismul nu se generalizează în afara Upbit.
- Statutul rămâne **„câștigător pe lot, NECONFIRMAT”**: nu trece Holm pe contorul cumulat, iar fără primele 5%
  rămâne doar +0,05%.

## Contor
Contorul cumulat (ipoteze rulate efectiv) a urcat de la 166 la **476**: BH +2, BI +1, BK +1, BL +2, BN +2, BS +2, BT +2, BJ +2 (H2 sărit), BW +1 (ETH sărit), BX +4, BY +2, BZ +2, CB +2, CC +2, CD +2, CE +1, BU +1, CA +2, CF +2, CG +2, CH +2 (H1 sărit), CJ +2, CI +2, CK +2, CL +2, CO +6, CP +8, CQ +21, CS +4, CU +2, CV +2, CX +2, CY +1, CZ +4, DB +2, DC +1, DE +2, DF +3, DG +2, DH +1, DJ +3, DK +1, DL +1, DM +2, DN +2, DO +2, DP +4, DQ +3, DS +1, DU +1, DV +2, DW +2, DX +1, DY +2, EA +1, EC +2, ED +1, EE +2, EF +1, EH +2, EJ +2, EL +2, EM +2, EN +4, EQ +2, ER +4, ES +2, ET +2, EU +2, EV +3, EX +2, EY +4, EZ +2, FA +2, FB +2, FC +1, FD +2, FE +4, FF +3, FG +4, FH +1, FI +2, FL +2, FM +4, FN +2, FO +3, FP +3, FQ +1, FS +2, FT +1 (H2 sărit), FU +2, FV +1 (H2 sărit), FY +2, FZ +2, FR +2, GC +1 (H1 sărit), GD +1 (H2 sărit), GB +1 (H1 sărit), GH +1 (H1 sărit), GI +1 (H1 sărit), GI-V +2 (contorul separat al variantei), GK +4 (ORB sărit; de aici M_CUM 500), GL +1, GM +1 (H1, H3 sărite), GO +1 (corectat), GP +1, GQ +2 (B1H, C sărite), GS +1 (ETH sărit), GR3 +4, GQ corectat +1 (B1H), GU +1, GV +4, GX +1 (H2 sărit), GY +1 (H2 sărit), GZ +2, GX2 +1, HA +1, HB +1 (H1, H2, H4 sărite), HC +1 (H2–H4 sărite), HD +1 (H1, H2 sărite), HE +1 (H2 sărit), HF +2 (H2, H4 sărite), HG +2 (H2, H4 sărite), HH +2 (H1, H2 sărite), HI +1 (H2 sărit), HJ +2 (H1, H3 sărite), HK +2 (H3 sărit), HL +2 (H1, H2 sărite), HM +3 (H2 sărit), HN +2 (H1, H2 sărite), HO +8, HP +2, HQ +2, HR +8, HS +1 (H2 sărit), HT +2 (H1, H2 sărite), HU +2 (H3, H4 sărite), HV +0 (toate sărite), HW +2 (H3–H8 sărite), HX +2 (H3, H4 sărite) (GW, GT, GR, GR2, GN, GJ, GE, GF, GG, FW, FX, GA, CM, CN, CR, CT, CW, DA, DI, DT, DZ, EB, DR, EG, EI, EK, EO, EP și EW sărite; CX-H2, CY-H1, DH-H2, DK-H1 și DM-H3 și ED-H2 sărite; CQ: 5 ipoteze sărite). BG, BM, BO, BP, BQ și BR,
sărite fără putere, nu se adună. Preînregistrările au folosit praguri cumulate mai mari, conservatoare.

## Date descărcate (publice, neversionate, de șters după 4 ian.)
Toate sunt în `backtests/perp_univ/.cache/`: `lotBG/` (TVL), `lotBH/` (lumânări zilnice Binance cu numărul de
tranzacții), `bybit/` (zilnic + funding), `hl/` (funding Hyperliquid), `lotBM/` (deblocări), `lotBT/` (comisioane on-chain), `lotBU/` (lumânări orare spot pe 3 burse), `lotBV/` (adrese active), `lotBW/` (stablecoin), `lotBX/` (fluxuri spre burse), `lotBY/` (vizualizări Wikipedia), `lotBZ/` (randamente zilnice pentru zilele săptămânii), `lotCA/` (rapoarte long/short), `lotCB/` (BVOL), `lotCC/` (randamente zilnice și formări IVOL, ~66 MB), `btcturk/` (lumânări zilnice BtcTurk), `lotCF/` (cursuri BCE), `lotCG/` (fluxuri ETF), `lotCH/` (solduri burse DeFiLlama), `lotCI/` (tranzacții Deribit), `lotCK/` (CME Yahoo), `lotCL/` (capitalizări + date zilnice compacte, ~80 MB), `lotCM/` (hashrate, dificultate), `lotCN/` (Yahoo DXY/10 ani/VIX, calendar FOMC), `lotCO/` (categorii CoinGecko, agregate zilnice bookDepth), `lotCP/` (lumânări spot 4h, 638 de perechi), `lotCQ/` (open interest orar, 12 monede), `lotCR/` (rezultate Gaussian), `lotCS/`, `lotCT/` (calcule intermediare), `lotDM/` (5m intraday), `lotDP/`, `lotDT/`, `lotDR/` (Bitfinex, în descărcare), `lotDU/` (Yahoo aur + S&P 500), `lotDY/` (CFTC COT), `lotDZ/` (Yahoo GBTC), `lotEA/` (comisioane DeFiLlama), `lotEB/` (stablecoin pe rețele), `lotEC/` (Coinbase USDT-USD), `lotED/` (dobânzi Aave), `lotEF/` (tranzacții regula 80%), `lotEJ/` (MVRV CoinMetrics), `lotEM/` (deținători), `lotEL/` (dobânzi Bitfinex), `lotEK/` (COT ETH), `lotEN/` (DVOL Deribit), `lotEO/` (funding Deribit), `lotER/`, `lotES/` (capitalizare CoinMetrics), `lotET/` (Yahoo JPY=X, HYG), `lotEU/` (flux opțiuni Deribit), `lotEV/`, `lotEY/` (Coinalyze), `indodax/`, `bitbank/`, plus toate folderele `lotFA/`–`lotFX/` din 31 dec. (GitHub, vreme, fan tokeni, Yahoo, TGA/RRP, GDELT, Kp, DEX, hack-uri, licitații), plus `lotGA/`–`lotGD/` (GPR, FINRA, Wikipedia FEARS, blockchain.com).
