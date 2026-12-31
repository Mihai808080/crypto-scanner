# Lot GV — preînregistrare: prima Coinbase orară pe BTC, z pe 7 zile, 4h și 24h (31 dec. 2026, idee Mihai)

**Unitatea de raportare:** bani reali. O singură intrare, fără stop, deci P&L = % din notional = % din riscul total
alocat, net de comision, slippage și funding real (evkit, perpetua Binance BTCUSDT). Null-urile sunt în aceeași unitate.

## Verificarea registrului (înainte de orice calcul)
- **Lotul BB** (29 dec.) a avut același indicator (Coinbase BTC-USD față de Binance spot BTCUSDT, orar), dar alt
  design: z pe **720 de ore**, prag **2,5**, BTC + ETH, ieșire 24h. A fost **sărit fără putere** (MDE 1,18% / 1,31%
  peste pragul de 1%) și **nu a rulat niciodată cu semn**. Familia nu e deci „deja testată”.
- Din BB am văzut doar numărători și dispersii fără semn. Nicio informație despre direcția efectului.
- Lotul de acum e designul lui Mihai, fixat de el înainte de date: **z pe 7 zile (168 de ore)**, doar **BTC**,
  orizonturi **4h și 24h**, simetric. Nu e o relaxare a lui BB aleasă de mine după MDE.
- Alte loturi apropiate: BA (prima idiosincratică pe altcoin-uri, respins), EC (USDT-USD pe Coinbase, respins),
  BF (ponderea volumului Coinbase, sărit). Niciunul nu e prima BTC la 4h.

## Semnalul (fără privire în viitor)
- Date: lumânări orare Coinbase BTC-USD (API public) și Binance **spot** BTCUSDT (data.binance.vision), aceleași
  fișiere descărcate pentru BB (cache `lotBB/`).
- P(h) = log(închiderea Coinbase / închiderea Binance spot în ora h), brută, ca indicatorul public.
- z(h) = (P(h) − media pe cele 168 de ore anterioare) / abaterea lor standard (≥ 120 de ore valide).
- **Prag: |z| ≥ 2,0** („primă mare”), fixat acum, înainte de numărători.
- Intrarea e la open-ul barei perpetue Binance de după ora h; ieșirea la open-ul de după orizont.
- **Ipoteze (4):**
  - H1: z ≥ 2 → LONG 4h;
  - H2: z ≤ −2 → SHORT 4h;
  - H3: z ≥ 2 → LONG 24h;
  - H4: z ≤ −2 → SHORT 24h.
- Pauză pe sens egală cu orizontul (4h pentru H1/H2, 24h pentru H3/H4), deci tranzacțiile unui sens nu se suprapun.
- Fereastra: 15 ian. 2020 – 27 nov. 2026 (limita datelor evkit).

## Ipoteze și contor
4 ipoteze în lot. IC pe clustere (ziua). Holm pe 4 în lot și pe M_CUM = 500 cumulat. Contorul crește cu
numărul de ipoteze care rulează cu semn (cele care trec puterea).

## Null-uri (aceeași unitate, ambele obligatorii)
- **Null B (regim):** 200 de ore aleatorii din același an, de aceeași parte a EMA200 1h, la ≥ 7 zile de
  eveniment. Același sens, același orizont, aceleași costuri.
- **Null C (fără primă, același moment de preț):** până la 30 de ore cu |z| < 1 și randament al perpetuei pe 24h
  anterioare apropiat (± max(0,5%, 25%)), la ≥ 7 zile. Separă prima de simplul momentum.

## Criteriul de câștigător (toate, pe ipoteza respectivă)
1. Holm pe 4 respins și media netă > 0.
2. Media bate percentila 95 a mediilor null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente au media pozitivă.
6. Media fără primele 5% cele mai bune evenimente e încă > 0.

„Pentru 4 ianuarie” cere și Holm cumulat (M_CUM 500).

## Puterea testului (pragurile fixate ACUM, înainte de calculul MDE)
- **24h:** MDE (deff 3, lot) ≤ **1,00%**, același prag ca BB pentru BTC la 24h.
- **4h:** MDE (deff 3, lot) ≤ **0,40%** = 1% × √(4/24), aceeași exigență scalată la orizont.
- O ipoteză care nu trece pragul nu rulează cu semn și nu intră în contor. Pragul z nu se schimbă după MDE.

## Limitări declarate dinainte
- Un singur activ: evenimentele din aceeași zi sunt corelate; clusterul pe zi tratează asta.
- Prima brută include deviații USDT/USD (de exemplu mar. 2023). Nu le scot; le raportez descriptiv dacă domină.
- Costul (~0,14% dus-întors) e mare față de mișcarea pe 4h a lui BTC; un efect brut mic nu va trece în bani.

## Rezultatul etapei MDE (31 dec. 2026): toate 4 trec puterea
| Ipoteză | n (zile) | σ | MDE deff 3, lot | Poartă | Decizie |
|---|---|---|---|---|---|
| H1 long 4h | 1.133 (633) | 1,42% | 0,24% | 0,40% | rulează |
| H2 short 4h | 1.402 (708) | 1,62% | 0,25% | 0,40% | rulează |
| H3 long 24h | 533 (533) | 3,23% | 0,81% | 1,00% | rulează |
| H4 short 24h | 595 (595) | 3,89% | 0,92% | 1,00% | rulează |

Contor: 415 → **419**.

## Rezultatul cu semn (bani pe risc total, net): **RESPINS**, 0 din 4
| Ipoteză | Net | p | Brut | Cost | − null B (p) | − null C (p) | Ani pozitivi |
|---|---|---|---|---|---|---|---|
| H1 long 4h | −0,05% | 0,21 | +0,09% | 0,14% | +0,08% (0,075) | +0,03% (0,43) | 2 din 7 |
| H2 short 4h | −0,03% | 0,52 | +0,11% | 0,14% | +0,12% (0,009) | +0,14% (0,001) | 2 din 7 |
| H3 long 24h | +0,09% | 0,51 | +0,23% | 0,14% | +0,14% (0,32) | +0,11% (0,45) | 4 din 7 |
| H4 short 24h | +0,06% | 0,71 | +0,20% | 0,14% | +0,30% (0,064) | +0,37% (0,02) | 3 din 7 |

- Niciuna nu trece Holm (cea mai mică p brută e 0,21). Fără primele 5% evenimente toate sunt negative.
- H2 (primă foarte negativă → short 4h) are o urmă reală înainte de cost: +0,11% brut, peste ambele null-uri. Dar
  costul de 0,14% o mănâncă, iar urma e din 2020: din 2023 încoace e negativă în fiecare an. Nu e câștigător.
- Concluzie: prima Coinbase pe BTC e informație deja în preț la ora următoare; ce rămâne e sub cost.
