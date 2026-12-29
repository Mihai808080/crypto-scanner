# Lot BA — preînregistrare: prima idiosincratică pe Coinbase (USD) → perpetua Binance (29 dec. 2026)

**Unitatea de raportare:** bani reali. O singură intrare, fără stop, deci P&L = % din notional, net de
comision, slippage și funding real (evkit). Null-urile sunt în aceeași unitate.

## De ce, și de ce direcția e opusă lotului AZ
Lotul AZ a testat prima pe piața coreeană, unde controlul de capital face arbitrajul lent; a fost respins.
Coinbase e piața spot în USD a SUA. Arbitrajul USD ↔ USDT e liber și rapid, așa că o primă care persistă până la
închiderea zilei arată o cerere din SUA concentrată pe acea monedă. Folclorul „Coinbase premium” o descrie ca
flux informat sau instituțional. **Mecanismul presupus e continuarea:** prețul global urmează cererea americană.

Direcția vine din acest mecanism, nu din rezultatele AZ. AZ nu a avut un brut semnificativ în nicio direcție.

## Semnalul (identic cu AZ, doar sursa diferă; fără privire în viitor)
- Date: `fetch_coinbase_days.py`, lumânări zilnice Coinbase XXX-USD (ziua = 00:00–24:00 UTC), doar zile cu
  volum ≥ 0,7 mil. USD (≈ pragul AZ de 1 mld. KRW). Binance: perpetue 1h din A ∪ seif, potrivite după `base`,
  cu scala 1000/1000000 corectată.
- p(i,D) = log(închiderea Coinbase în ziua D / prețul Binance la D+1 00:00 UTC).
- x(i,D) = p(i,D) − mediana pe monedele zilei (≥ 10). Mediana scoate cursul USDT/USD și prima comună Coinbase.
- z(i,D) = (x(i,D) − media pe 30 de zile anterioare) / abaterea lor standard (≥ 20 de zile valide). Ziua se exclude
  dacă media pe 30 de zile e peste ±20%, adică tickerul nu e aceeași monedă pe cele două burse.
- **H1:** z ≥ 2,5 → **LONG**. **H2:** z ≤ −2,5 → **SHORT**.
  - ZT = 2,5 e pragul final din AZ, folosit ca atare pentru comparabilitate, fără ajustare.
  - Intrarea e la open-ul barei Binance 1h de la D+1 01:00 UTC. Ieșirea e la **24h (primar)**; 72h e descriptiv.
  - După un eveniment, aceeași monedă și același sens se ignoră 3 zile.
  - Fereastra: 1 mar. 2020 – 26 nov. 2026. Lichiditate Binance ≥ 10 mil. USDT/zi.

## Ipoteze și contor
Familia lotului are 2 ipoteze (H1, H2 la 24h). IC pe clustere (ziua). Holm pe 2 în lot și pe contorul cumulat
162 → **164**.

## Null-uri (aceeași unitate, ambele obligatorii)
- **Null B (regim):** 100 de zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h, la
  ≥ 14 zile de eveniment. Aceeași oră de intrare, același sens, aceleași costuri.
- **Null C (aceeași mișcare, fără primă):** până la 20 de zile din aceeași monedă cu |z| < 1 și randament Binance
  în ziua D apropiat de al evenimentului (± max(1%, 25%)).

## Criteriul de câștigător (toate, pentru H1 sau H2 la 24h)
1. Holm pe 2 respins și media netă > 0.
2. Media bate percentila 95 a mediilor null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente au media pozitivă.
6. Media fără primele 5% cele mai bune evenimente e încă > 0.

„Pentru 4 ianuarie” cere și Holm cumulat (164).

## Puterea testului
MDE calculat doar din numărători și dispersia nesemnată (`mde_BA_ZT2.5.json`), înainte de rularea cu semn.
Se rulează o ipoteză doar dacă MDE 24h (deff 3, lot) ≤ 2%. Același prag ca la AZ.

## Limitări declarate dinainte
- Doar produsele Coinbase online azi (bias de supraviețuire). Universul de perpetue e cel de azi.
- Pe monedele mici, cărțile de ordine Coinbase sunt subțiri, deci un z mare poate fi doar un preț vechi. Null C
  și pragul de volum atenuează problema, dar nu o elimină.

## Rezultatul etapei MDE (doar numărători și dispersie nesemnată), înainte de rularea cu semn
- 224 de perechi Coinbase–Binance, din care 194 de monede cu primă calculabilă; 47.648 de zile-monedă cu z;
  2.147 de zile cu mediană.
- **H1 LONG:** 867 de evenimente (611 zile), σ 24h 8,6%, **MDE 24h 1,55%** (ICC 0,2: 0,93%; cumulat 2,24%).
- **H2 SHORT:** 542 (427 de zile), σ 7,5%, **MDE 1,71%** (ICC 0,2: 1,01%). Cost mediu 0,24–0,25%.
- Ambele trec pragul de 2%, deci se rulează. Testul vede doar efecte de peste ~1,5–1,7%.
