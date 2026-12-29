# Pre-înregistrare — Lot AN: S2 „Fib 1h” din runda 1 „ochi noi” pe universul nevăzut (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn.** S-au calculat doar
numărul de tranzacții și dispersia simetrică, fără semn (`mde.json`). Scrisă
după lotul AM (PR #102): de acolo vin null-ul B și condiția pre-2024. Nu e
selecție după rezultat, pentru că S2 era deja pe lista „pozitivelor de
revăzut” din 22 dec. **Contor 145 → 146.**

## Sursa
Runda 1 „ochi noi” (22 dec. 2026, `trader-lab/lab.py`):
- **S2 Fib 1h:** doar partea short a fost pozitivă, n=428, rata de câștig 46%,
  PF 1,29 („marginal”), pe 10 monede, din sept. 2026.
- **E mecanismul lui M1:** retragere Fibonacci după un impuls, aici pe 1h. M1
  e confirmat pe 8h (PR #71, #74).
- **Întrebarea:** se replică același mecanism pe 1h, pe monede nevăzute?

## Regulile (exact `lab.make_S2` + `lab.run`, cu o corectură)
- **Pivoții:** maxim sau minim local cu 3 bare la stânga și 3 la dreapta.
  Pivotul e cunoscut abia la 3 bare după.
- **Short (testul primar):** apare un pivot minim nou P. Impulsul de la
  ultimul pivot maxim H până la P trebuie să fie > 2 ATR(1h). Închiderea e sub
  EMA200 pe 4h.
- **Ordinul:** limită la P + 0,618·(H − P), valabil 24 de bare; stop la
  H + 0,1 ATR, TP la P. Umplerea se face la atingere, la max(open, limită).
  Dacă stopul cade în bara de umplere, se iese pe stop.
- **Fără ieșire de timp; o singură poziție pe monedă.**
- **Corectura față de `lab.py`:** filtrul de trend folosește **doar bara 4h
  închisă**. În `lab.py`, EMA200 pe 4h era copiată pe toate barele de 1h din
  același interval de 4h, deci vedea închiderea viitoare.
- **Costurile:** cele din `evkit`, cu comision taker și slippage pe ambele
  părți, plus funding real. Pe lângă ele raportez, fără vot, varianta cu
  intrare maker (0,02%, fără slippage la intrare).
- **Datele:** jumătatea A (320 de perpetue nevăzute), 2020 → 2026-11.
  Lichiditatea minimă e de $10 mil.

## Puterea (înainte de rezultate)
| | n | săptămâni G | σ simetric | MDE lot m=1 (ICC 0,1 / 0,2) | MDE cumulat m=146 (ICC 0,2) | cost |
|---|---:|---:|---:|---:|---:|---:|
| S2 short | 49.416 | 349 | 3,7% | ~0,18% / ~0,25% | 0,40% | 0,27% |

- **MDE-ul e sub cost**, deci orice efect care s-ar putea tranzacționa se vede.
- **n înainte de 2024:** 23.189.

**L1 Trend D, SĂRIT fără randamente:**
- **Puterea:** 1.572 de tranzacții, σ 32% (stop care urmărește prețul, fără
  TP), MDE 3,1–3,5%.
- **Coada:** câștigul unei astfel de strategii vine structural din câteva
  tranzacții mari, deci criteriul „> 0 fără top 5%” e aproape imposibil prin
  construcție.

**M2 Pullback 4h, SĂRIT ca duplicat:** e același mecanism ca F1/F4 din lotul
AM (RSI pullback în trend), doar cu alți parametri. Decizia a fost luată
înainte de rezultatele AM.

## Criteriile (toate obligatorii, ca la lotul AM)
1. p < 0,05 (Holm m=1) cu media netă > 0.
2. Bate ≥ 95% din **null-ul A**: același moment, ordinul oglindit față de
   închidere (direcție aleatorie). Ordinele oglindite neumplute nu intră în
   medie.
3. Bate ≥ 95% din **null-ul B**: aceeași direcție, cu stop și TP la aceeași
   distanță în %, intrare la piață pe o bară aleatorie din aceeași monedă și
   același an, sub EMA200 4h.
4. > 0 în ≥ 2/3 din ani (anii cu cel puțin 30 de tranzacții).
5. > 0 fără top 5%.
6. Media netă > 0 înainte de 2024-01-01.

**Se raportează și:**
- Holm cumulat cu m=146.
- Un CÂȘTIGĂTOR se confirmă o singură dată pe seiful B, unde S2 n-a rulat
  niciodată.

**Descriptiv (fără vot):**
- partea long a S2 (ambele direcții);
- varianta cu intrare maker;
- monedele lichide;
- 2024+;
- rata de câștig și PF.
