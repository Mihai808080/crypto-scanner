# Lot EF — preînregistrare: „regula 80%” din Market Profile, pe volume profile, 5m (31 dec. 2026, idee proprie)

Regulile au fost fixate în cod (`lotef.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_EF.json`). Fișierul `.cache/lotEF/events.json` conține tranzacțiile; nu s-a citit nicio medie cu semn din el.

**Unitatea:** bani, % din notional, net de comision 2 × 0,05%, slippage după lichiditate și funding real între intrare și
ieșire, o singură intrare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- „volume profile”, „POC” și „value area” nu apar în niciun lot: zero rezultate.
- Familiile intraday testate sunt ORB (AR), momentumul intraday (DM), Judas swing (DT) și SMC (FVG, MSS, OB).
- Regula 80% folosește zona de valoare a zilei precedente, un concept diferit. EF e nou și se socotește (1 ipoteză).

## Regula (Dalton, „Mind over Markets”, adaptată la piața 24/7 și la volum)
- **Profilul zilei D−1 (UTC):**
  - 100 de intervale egale pe [minim, maxim];
  - volumul quote al fiecărei bare de 5m se împarte egal pe intervalele atinse de bară;
  - POC = intervalul cu volumul maxim;
  - zona de valoare (VA) = extindere din POC spre vecinul cu volum mai mare, până la ≥ 70% din volum.
- **Condiția:** deschiderea zilei D (00:00 UTC) e peste VAH (sau sub VAL). Apoi două închideri consecutive de 30 de minute
  sunt în interiorul VA.
- **Intrarea** e la open-ul barei de 5m de după a doua închidere, cel târziu la 18:00 UTC. Sensul e spre partea opusă:
  deschidere peste VAH → SHORT, sub VAL → LONG.
- **Ținta** e marginea opusă a VA (VAL la short, VAH la long).
- **Stopul** e extrema zilei de dinaintea intrării (maximul la short, minimul la long). Dacă ținta și stopul sunt atinse în
  aceeași bară, se ia stopul.
- Dacă nu se atinge nimic, ieșirea e la close-ul ultimei bare a zilei D.
- **Date:** cache-ul de bare de 5m (`k5_*`, 323 de perpetue A, dec. 2021 – nov. 2026). Se iau doar zilele complete (288 de
  bare), cu lichiditate ≥ 10 mil. USDT/zi.

## Null-uri, criterii, contor
- **Null B (regim / geometrie):** 100 de zile aleatoare ale aceleiași monede, același an, la > 14 zile, cu aceeași oră de
  intrare, același sens și aceleași distanțe relative de țintă și stop.
- **Null C (fără condiție):** până la 20 de zile ale aceleiași monede, același an, în care deschiderea a fost **în** VA, cu
  aceeași oră, sens și geometrie. Testează dacă „deschiderea în afară + reintrarea” adaugă ceva peste geometria simplă.
- Câștigător = toate cele 6 criterii (Holm m = 1; ani pozitivi doar cei cu ≥ 20 de evenimente). Holm cumulat pe 320
  (contorul e 307 înainte de EF).

## Poarta de putere
Ținerea e sub o zi, deci se folosește poarta fixată pentru ținerile scurte: **MDE ≤ 0,15%** (deff 3 și pe clustere-zile),
nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- **32.360 de tranzacții** pe 314 monede și 1.786 de zile, 49% short.
- Mediana distanței până la țintă e 2,84%, iar până la stop 2,75%. Costul mediu e 0,27%.
- Pe ani: 2021: 190, 2022: 6.392, 2023: 5.991, 2024: 8.673, 2025: 8.191, 2026: 2.923.
- σ 3,16%, **MDE 0,085%** (deff 3) și **0,11%** (pe clustere-zile). Trece, deci **rulează**. Contorul urcă de la 307 la
  308.
