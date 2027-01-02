# Lot BH — preînregistrare: mărimea medie a tranzacției pe perpetua Binance (30 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile
sunt în aceeași unitate.

## De ce e o idee nouă
Niciun lot nu a folosit **numărul de tranzacții**: cache-ul orar nu îl conține. Mărimea medie a unei
tranzacții (volum quote / număr de tranzacții) e un indicator clasic al tipului de participant:
- tranzacțiile mici sunt retail;
- tranzacțiile mari sunt instituționale sau „balene”.

Lotul BC a găsit, pe lot, că un val de retail coreean e urmat de scădere în 72h (neconfirmat). BH testează un
mecanism înrudit cu o măsurătoare **nativă Binance, independentă de datele coreene**, pe tot universul de
613 monede. Nu e o confirmare a lui BC; e o ipoteză nouă, socotită în contor.

## Date și semnal (fără privire în viitor)
- Lumânări zilnice Binance USDT-M din arhiva publică data.binance.vision (`fetch_d1.py`): volum quote și număr
  de tranzacții, ziua 00:00–24:00 UTC.
- s(i,D) = log(volum quote / număr de tranzacții), adică mărimea medie în USDT.
- y(i,D) = s(i,D) − mediana pe monedele zilei (≥ 20 de monede). Mediana scoate schimbările comune (promoții de
  comision, regimul pieței).
- z(i,D) = (y(i,D) − media pe cele 30 de zile anterioare) / abaterea lor standard (≥ 20 de zile valide).
- **H1 (val de retail):** z ≤ −2,5 → **SHORT**.
- **H2 (flux mare):** z ≥ 2,5 și |randamentul zilei D| ≥ 1% → poziție **în direcția randamentului zilei**,
  adică continuare.
- Intrarea e la open-ul barei 1h de la D+1 01:00 UTC. **Ieșirea e după 72h (primar)**; 24h și 168h sunt
  descriptive. Pauză de 3 zile pe monedă și ipoteză.
- Universul A ∪ seif, lichiditate ≥ 10 mil. USDT/zi (evkit), fereastra 1 mar. 2020 – 23 nov. 2026, costurile
  din evkit.

## Ipoteze și contor
Familia lotului are 2 ipoteze (H1, H2 la 72h). IC pe clustere (ziua). Holm pe 2 în lot și pe contorul cumulat
166 → **168**.

## Null-uri (aceeași unitate, ambele obligatorii)
- **Null B (regim):** 100 de zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h,
  același sens și aceeași oră de intrare.
- **Null C (aceeași mișcare, mărime normală):** până la 20 de zile din aceeași monedă cu |z| < 1 și randament
  apropiat în ziua D (± max(1%, 25%)), cu același sens.

## Criteriul de câștigător (toate, pentru H1 sau H2)
1. Holm pe 2 respins și media netă > 0.
2. Media bate percentila 95 a null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente sunt pozitivi.
6. Media fără primele 5% cele mai bune evenimente e > 0.

„Pentru 4 ianuarie” cere și Holm cumulat (168). Altfel rezultatul e „de confirmat”.

## Puterea testului
MDE la 72h (deff 3, lot), doar din numărători și dispersie nesemnată, înainte de rularea cu semn. **Se rulează o
ipoteză doar dacă MDE ≤ 2%.**

## Limitări
- Mărimea tranzacției depinde și de schimbările de contract (redenominări 1000X), de pasul de preț și de
  algoritmii care sparg ordinele. Standardizarea pe 30 de zile și mediana zilei atenuează efectul, dar nu îl
  elimină.
- Doar perpetuele vii azi.

## Etapa MDE (doar numărători și dispersie nesemnată), înainte de rularea cu semn: CU PUTERE
- 610 monede (609 cu z), 512.908 zile-monedă, 7.413 evenimente.
- **H1 (val de retail → SHORT):** 3.104 evenimente în 1.376 de zile-cluster, σ 72h 12,4%, **MDE 1,19%** ≤ 2%,
  deci se rulează.
- **H2 (flux mare → continuare):** 4.309 evenimente în 1.770 de zile-cluster, σ 72h 23,3%, **MDE 1,90%** ≤ 2%,
  deci se rulează.
- Contorul cumulat: 166 → 168.
