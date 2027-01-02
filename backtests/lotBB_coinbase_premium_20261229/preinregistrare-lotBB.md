# Lot BB — preînregistrare: indicele „Coinbase premium” pe BTC și ETH, orar (29 dec. 2026)

**Unitatea de raportare:** bani reali. O singură intrare, fără stop, deci P&L = % din notional, net de
comision, slippage și funding real (evkit, perpetue Binance). Null-urile sunt în aceeași unitate.

## De ce e o idee nouă și ce o deosebește de BA
- **Indicatorul:** „Coinbase Premium Index” (CryptoQuant) e unul dintre cele mai citate semnale on-chain și
  de flux. Prima BTC-USD pe Coinbase față de BTC-USDT pe Binance e citită ca „cumpără SUA / instituțiile”.
- **Diferența față de BA:** lotul BA a testat prima **idiosincratică** a altcoin-urilor (după scăderea medianei
  zilei). Aici e prima **la nivel de piață**, pe cele mai mari două active, pe ore.
- **Diferența față de alte loturi:** lotul L a testat perpetua față de spot pe aceeași bursă, iar loturile N
  și AB au testat lead-lag BTC → altcoin. Niciunul nu e un semnal între burse pe BTC/ETH.

**Mecanismul presupus e continuarea:** cererea spot din SUA, vizibilă ca primă, precede prețul global.

## Semnalul (fără privire în viitor)
- Date: lumânări orare Coinbase XXX-USD (API public) și Binance **spot** XXXUSDT (arhiva publică
  data.binance.vision). Orele sunt aliniate: corelația randamentelor orare e 0,996.
- P(h) = log(închiderea Coinbase / închiderea Binance spot în ora h). Prima e luată brută, ca indicatorul
  public, fără ajustare USDT/USD. Deriva lentă USDT/USD e scoasă de standardizare.
- z(h) = (P(h) − media pe cele 720 de ore anterioare) / abaterea lor standard (≥ 500 de ore valide).
- **H1:** z ≥ 2,5 → **LONG**. **H2:** z ≤ −2,5 → **SHORT**. BTC și ETH sunt cumulate.
  - Intrarea e la open-ul barei perpetue Binance de după ora h.
  - Ieșirea e la **24h (primar)**; 8h și 72h sunt descriptive.
  - Pauză de 24h pe același activ și sens.
- Fereastra: 1 mar. 2020 – 27 nov. 2026. ZT = 2,5, același prag ca la AZ și BA, fixat dinainte.

## Ipoteze și contor
Familia lotului are 2 ipoteze (H1, H2 la 24h). IC pe clustere (ziua). BTC și ETH în aceeași zi cad în același
cluster. Holm pe 2 în lot și pe contorul cumulat 164 → **166**.

## Null-uri (aceeași unitate, ambele obligatorii)
- **Null B (regim):** 200 de ore aleatorii din același activ și același an, de aceeași parte a EMA200 1h, la
  ≥ 7 zile de eveniment. Același sens, aceleași orizonturi, aceleași costuri.
- **Null C (fără primă, același moment de preț):** până la 30 de ore din același activ cu |z| < 1 și randament
  al perpetuei pe 24h anterioare apropiat (± max(0,5%, 25%)). Separă prima de simplul momentum.

## Criteriul de câștigător (toate, pentru H1 sau H2 la 24h)
1. Holm pe 2 respins și media netă > 0.
2. Media bate percentila 95 a mediilor null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente au media pozitivă.
6. Media fără primele 5% cele mai bune evenimente e încă > 0.

„Pentru 4 ianuarie” cere și Holm cumulat (166).

## Puterea testului (pragul fixat ACUM, înainte de calculul MDE)
BTC și ETH sunt mult mai puțin volatile decât altcoin-urile (σ 24h ≈ 3–4% față de 7–8%), iar costul e ~0,14%.
**Regula:** se rulează o ipoteză doar dacă MDE 24h (deff 3, lot) ≤ 1%. Altfel e subdimensionată.

## Limitări declarate dinainte
- Doar două active, deci evenimentele din aceeași zi sunt corelate. Clusterul pe zi tratează asta.
- Prima brută include deviații USDT/USD (de exemplu depeg-ul USDC din mar. 2023 sau stresul din mai 2022). Nu
  le scot, ca să testez indicatorul așa cum e folosit public. Le raportez descriptiv dacă domină.

## Rezultatul etapei MDE (doar numărători și dispersie nesemnată): SĂRIT, fără putere
- 59.053 de ore candidate pe activ. **H1 LONG: 342** de evenimente (242 de zile), σ 24h 4,1%,
  **MDE 24h 1,18%**. **H2 SHORT: 446** (299 de zile), σ 5,2%, **MDE 1,31%**. Cost 0,14%.
- Ambele sunt peste pragul de 1% fixat mai sus, înainte de calcul. Etapa cu semn **nu se rulează**, iar contorul
  rămâne 164.
- Nu cobor pragul z după ce am văzut numărătorile: preînregistrarea l-a fixat la 2,5, iar un prag mai mic ar fi
  alt semnal, mai slab. Concret: testul ar vedea doar efecte de peste ~1% pe zi pe BTC/ETH, mult peste orice
  efect plauzibil al unui indicator public.
