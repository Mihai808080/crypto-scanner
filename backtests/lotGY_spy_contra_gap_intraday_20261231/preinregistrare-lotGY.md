# Lot GY — preînregistrare: SPY merge contra propriului gap în timpul zilei? (idee proprie, 31 dec. 2026)

**De ce acum:** în GX, BTC a mers contra gap-ului SPY în primele ore ale sesiunii. O explicație simplă e că **SPY însuși**
își inversează gap-ul în timpul zilei, iar BTC, corelat cu acțiunile din 2020, doar îl urmează. Testul de aici e pe SPY,
pe toată istoria (1993–2026). Pe SPY nu s-a uitat nimeni din registru: GM a testat calendarul pe QQQ, iar GK banda de
zgomot pe QQQ. Gap-ul și randamentul open → close al lui SPY nu au fost calculate niciodată.

**Direcția, din literatură, fixată înainte de date: FADE.** Studiile despre „overnight vs intraday” găsesc o inversare a
randamentului de peste noapte în timpul zilei: cumpărătorii atenți intră la deschidere, apoi prețul revine (Berkman,
Koch, Tuttle și Zhang 2012; Lou, Polk și Skouras 2019, „tug of war”).

**Ce nu dovedește:** nimic despre BTC. Dacă trece, explică GX; nu-l confirmă.

## Regula
- Date: SPY zilnic de pe Yahoo, feb. 1993 – nov. 2026, ajustat la dividende la fel ca în GX:
  gap(D) = open(D)·f(D) / (close(D−1)·f(D−1)) − 1.
- Poziția: gap > 0 → SHORT SPY de la open la close în ziua D; gap < 0 → LONG. Flat peste noapte.
- Cost: 1,5 bp pe picior (3 bp pe zi), ca la GM.
- **H1:** toate zilele. **H2:** doar |gap| ≥ percentila 80 din cele 252 de zile anterioare (min. 200).

## Criteriul de câștigător (toate, ca la GM)
1. Holm în lot respins și media netă > 0.
2. Peste percentila 95 a 1.000 de permutări (direcțiile amestecate între zile, ponderea long păstrată).
3. ≥ 2/3 dintre anii cu ≥ 30 de zile sunt pozitivi.
4. Fără primele 1% zile, media e încă pozitivă.
5. Pozitiv și înainte de 2014, și din 2014 încoace.

Holm cumulat cu M_CUM = 500.

## Poarta de putere (fixată ACUM)
MDE ≤ **0,05%** pe tranzacție (ca GM și DM), m = 2 planificat, deff 1 (o tranzacție pe zi, fără suprapunere).
O ipoteză care nu trece nu rulează și nu se numără.

## MDE (31 dec. 2026)
| Ipoteză | Zile | Long | rms | MDE (m = 2) | Decizie |
|---|---|---|---|---|---|
| H1 toate zilele | 8.508 (feb. 1993 – nov. 2026) | 44% | 0,96% | **0,032%** | rulează |
| H2 gap ≥ p80 | 1.749 | 44% | 1,35% | 0,100% | **sărit**, nenumărat |

Contor: 420 → **421**.

## Rezultat: H1 **RESPINS**
- Net **−0,020%** pe zi (IC [−0,040%; +0,001%], p 0,06). Brut doar +0,010%, sub costul de 3 bp.
- Permutări: percentila 86, sub 95. Ani pozitivi: 26% (9 din 34). Și înainte de 2014 (−0,013%), și de atunci
  (−0,030%) e negativ; din 2020, −0,023%.
- **Ce înseamnă pentru GX:** SPY nu-și inversează gap-ul în timpul zilei. Deci inversarea lui BTC din GX **nu** se
  explică prin faptul că BTC urmează SPY. Dacă există, e un fenomen al lui BTC la deschiderea SUA.
