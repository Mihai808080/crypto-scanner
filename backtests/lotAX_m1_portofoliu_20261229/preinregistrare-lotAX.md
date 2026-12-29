# Lot AX — M1 ca portofoliu, cu plafon de poziții simultane — preînregistrare, 29 dec. 2026

Scrisă și urcată înainte de orice rezultat cu semn al portofoliilor plafonate. Până acum am rulat doar
numărarea și dispersia fără semn (`mde.json`).

## De ce
Lotul A a lăsat deschis exact acest avertisment: „Portofoliul e problema reală, nu edge-ul”. Pe tot
universul, M1 ajunge la 169 de poziții simultane, corelate cu piața; la 0,5% risc pe tranzacție, cea mai
proastă lună ar fi −78%. Planul a cerut ca simularea cu plafon de poziții să fie o ipoteză separată,
înainte de orice decizie. Lotul AS a rezolvat partea de execuție (M1 supraviețuiește intrării taker).
Rămâne portofoliul. E informația de care Mihai are nevoie pe 4 ianuarie: **cât risc pe tranzacție, câte
poziții, ce DD**.

## Date
Tranzacțiile M1 reproduse exact în lotul AS (11.546 pe A, 9.682 pe seif), cu costuri și funding real.
Universul e combinat, A + seif (613 contracte), așa cum s-ar tranzacționa. Nu se recalculează niciun
semnal.

## Reguli (fixe)
- **Când ocupă loc o poziție:** de la prima umplere a ordinului limită până la ieșire. Umplerile 2 și 3
  ale aceleiași poziții nu ocupă loc nou.
- **Plafon C:** o tranzacție nouă se ia doar dacă sunt mai puțin de C poziții deschise. La aceeași bară
  se aplică prioritatea după lichiditate (mediana volumului zilnic pe 30 de zile, descrescător). O ieșire
  la același moment eliberează locul înainte.
- **Unități:**
  - R = R net pe partea umplută, ca în lotul A;
  - Rw = R × ponderea umplută, adică P&L în unități de risc **planificat**. O poziție umplută complet
    riscă 1 unitate.
- **Capital:** risc fix pe tranzacție, din capitalul inițial, fără compunere. DD-ul e măsurat pe equity
  realizată, la momentele de ieșire.
- **Plafoane raportate:** 5, 10, **20 (primar)**, 40, fără plafon.

## Ipoteza primară (contor 159 → 160) și criterii pentru „PĂSTRAT pentru 4 ianuarie”
La plafonul 20, M1 rămâne pozitiv. Toate cele trei condiții sunt obligatorii:
1. R net mediu > 0, cu p < 0,05 (o ipoteză; CI grupat pe lună);
2. pozitiv în ≥ 2/3 din anii cu ≥ 30 de tranzacții;
3. > 0 fără cele mai bune 5%.

**Puterea, spusă cinstit.** La plafonul 20 rămân n = 3.742 de tranzacții (18% din total, ~46 pe lună).
Cu ICC ≈ 0,10 (din efectul de design 16 măsurat în lotul A), deff ≈ 5,7, iar **MDE ≈ 0,17R**, cât
edge-ul lui M1. Deci puterea e ~50–80%. Un rezultat nesemnificativ dar pozitiv se raportează
NECONCLUDENT, nu RESPINS: selecția prin plafon nu depinde de rezultat, iar M1 e deja confirmat pe tot
setul. Plafoanele 5/10/40 au MDE 0,20/0,18/0,17R și sunt descriptive.

**Descriptiv** (pentru decizia de mărime):
- pe fiecare plafon: R/an, DD maxim în Rw și perioada lui, cea mai proastă lună, lunile negative, cea mai
  lungă serie de pierderi;
- riscul pe tranzacție la care DD-ul maxim ar fi 20%, și randamentul anual corespunzător;
- A vs. seif, long/short;
- robustețea la regula de prioritate: 100 de departajări aleatorii în loc de lichiditate (min / p5 /
  mediană / max).

## Limitări declarate
- La o tranzacție sărită din cauza plafonului, motorul nu „redeschide” moneda: următoarea tranzacție e
  cea din setul original. În realitate, după un skip ar putea apărea alt setup pe aceeași monedă.
  Efectul probabil e mic.
- DD-ul pe equity realizată nu include pierderile nerealizate din pozițiile deschise. DD-ul intra-lună
  real e mai mare.
- Marja blocată de ordinele limită încă neumplute nu e modelată.

## Ce NU fac
Fără lane, fără merge, fără alte reguli de prioritate după rezultate. Nu e un plan de tranzacționare;
decizia îi aparține lui Mihai.
