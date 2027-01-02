# Lot BC — preînregistrare: ponderea volumului coreean (Upbit) → short pe perpetua Binance (29 dec. 2026)

**Unitatea de raportare:** bani reali. O singură intrare, fără stop, deci P&L = % din notional, net de
comision, slippage și funding real (evkit). Null-urile sunt în aceeași unitate.

## De ce e o idee nouă
- **Ce s-a testat înainte:** loturile G, H și AC au folosit volumul **de pe aceeași bursă** (Binance). Lotul AZ
  a folosit **prețul** coreean (prima) și a fost respins.
- **Ce e nou aici:** **cât din tranzacționarea monedei mută în Coreea**. Pompele de retail coreean sunt
  vizibile mai întâi ca volum pe Upbit, uneori fără o primă mare, pentru că arbitrajorii aduc oferta.

**Mecanismul presupus:** un salt al ponderii volumului coreean marchează manie locală de retail. Prețul global
se întoarce în zilele următoare, deci short pe perpetua Binance. Direcția e fixată acum, o singură direcție.

## Semnalul (fără privire în viitor)
- v(i,D) = log(valoarea tranzacționată pe Upbit în ziua D, în KRW / volumul quote al perpetuei Binance în
  aceeași zi UTC, în USDT). Doar zile cu ≥ 1 mld. KRW pe Upbit.
- y(i,D) = v(i,D) − mediana pe monedele zilei (≥ 10). Mediana scoate cursul KRW/USD și activitatea coreeană
  generală.
- z(i,D) = (y(i,D) − media pe 30 de zile anterioare) / abaterea lor standard (≥ 20 de zile valide).
- Verificarea „aceeași monedă” e cea din AZ: media pe 30 de zile a primei de preț față de mediana zilei, în ±20%.
- **Eveniment:** z ≥ 2,5 → **SHORT**.
  - Intrarea e la open-ul barei Binance 1h de la D+1 01:00 UTC.
  - **H1 = ieșire la 24h**, **H2 = ieșire la 72h**, pe aceleași evenimente.
  - Pauză de 3 zile pe aceeași monedă.
  - ZT = 2,5, ca la AZ, BA și BB.
- Fereastra: 1 mar. 2020 – 26 nov. 2026. Lichiditate Binance ≥ 10 mil. USDT/zi.

## Ipoteze și contor
Familia lotului are 2 ipoteze (H1, H2). IC pe clustere (ziua). Holm pe 2 în lot și pe contorul cumulat
164 → **166**.

## Null-uri (aceeași unitate, ambele obligatorii)
- **Null B (regim):** 100 de zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h, la
  ≥ 14 zile de eveniment. Același sens și aceleași costuri.
- **Null C (aceeași mișcare, volum coreean normal):** până la 20 de zile din aceeași monedă cu |z| < 1 și
  randament Binance în ziua D apropiat de al evenimentului (± max(1%, 25%)). Separă mania coreeană de simplul
  „moneda a pompat”, deja respins în lotul AI.

## Criteriul de câștigător (toate, pentru H1 sau H2)
1. Holm pe 2 respins și media netă > 0.
2. Media bate percentila 95 a mediilor null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente au media pozitivă.
6. Media fără primele 5% cele mai bune evenimente e încă > 0.

„Pentru 4 ianuarie” cere și Holm cumulat (166).

## Puterea testului (pragul fixat ACUM, înainte de calculul MDE)
Se rulează doar dacă MDE la orizontul ipotezei (deff 3, lot) ≤ 2%, la H1 și separat la H2. E același prag ca
la AZ și BA, pe aceleași altcoin-uri.

## Limitări declarate dinainte
- Doar piețele Upbit active azi și doar perpetuele vii azi.
- Volumul perpetuei include tranzacționarea cu levier, iar cea de pe Upbit e spot. Raportul nu e o pondere
  „adevărată” din volumul global, dar mediana zilei și standardizarea pe aceeași monedă păstrează doar
  schimbarea relativă.

## Rezultatul etapei MDE (doar numărători și dispersie nesemnată), înainte de rularea cu semn
- 204 perechi, din care 183 de monede cu z; 75.266 de zile-monedă; 2.201 zile cu mediană.
- **1.144 de evenimente** (808 zile; 2021: 140 … 2025: 277). Cost mediu 0,26%.
- **H1 (24h):** σ 7,4%, **MDE 1,17%** (ICC 0,2: 0,70%). **H2 (72h):** σ 10,5%, **MDE 1,65%** (ICC 0,2: 0,99%).
- Ambele sunt sub pragul de 2%, deci se rulează.
