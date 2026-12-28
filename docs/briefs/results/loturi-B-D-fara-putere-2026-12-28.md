# Loturile B și D — FĂRĂ PUTERE DINAINTE, nerulate (2026-12-28)

**Contorul nu crește:** rămâne la 92 după lotul E. Niciun rezultat nu a fost
calculat pentru aceste ipoteze. Scripturile au numărat doar trade-urile,
respectiv săptămânile.

## Lot D: momentum cross-secțional neutru față de piață
- **Ipoteza:** în fiecare săptămână, long pe cea mai bună cincime și short pe
  cea mai slabă, după randamentul pe 3 săptămâni, pe jumătatea A.
- **Numărare** (`lotD_xsmom_20261228/mde.json`):
  - 307 săptămâni eligibile;
  - un univers median de 85 de monede, minimum 28.
- **MDE:** **0,96–1,44% pe săptămână** (σ presupus 6–9%), adică peste 50% pe
  an, net, pentru portofoliul long/short.
- **De ce nu se rulează:**
  - un efect realist de momentum cross-secțional după costuri ar fi de
    0,2–0,5% pe săptămână, mult sub ce poate vedea testul;
  - puterea e limitată de numărul de săptămâni, iar mai multe monede nu o
    măresc;
  - **SUB-POWERED ANTICIPAT.**

## Lot B: filtre economice pe M1 (B1 flux taker, B2 funding aglomerat, B3 șoc de volatilitate)
- **Numărare** pe aceleași 11.546 de trade-uri M1 din lotul A
  (`lotB_m1filtre_20261228/mde.json`):

| Filtru | păstrate | excluse | MDE (efect de design 3, Holm m=3) | MDE (efect de design 16, măsurat în lotul A) |
|---|---:|---:|---:|---:|
| B1: flux taker în direcția trade-ului | 8.594 | 2.952 | 0,18R | **0,43R** |
| B2: fără funding aglomerat (percentila 90) | 9.748 | 1.798 | 0,22R | **0,51R** |
| B3: fără șoc de volatilitate (top 20%) | 10.018 | 1.528 | 0,24R | **0,55R** |

- **Lecția din lotul A:**
  - Trade-urile M1 sunt puternic corelate în timp: când piața se mișcă,
    zeci de monede dau semnal împreună.
  - Efectul de design măsurat pe gruparea pe lună e **≈ 16**, nu 3, cât
    presupuneam: CI-ul real e de 4 ori mai larg decât cel naiv.
  - Măsurarea s-a făcut pe structura de varianță a bazei M1, deja văzută; nu
    s-a uitat la efectul vreunui filtru.
- **Ce poate vedea testul:** doar o diferență de **≥ 0,4–0,55R** între
  trade-urile păstrate și cele excluse, de două ori cât valorează M1 întreg.
  Puterea e limitată de numărul de luni (81), nu de numărul de trade-uri, iar
  seiful nu adaugă luni.
- **SUB-POWERED ANTICIPAT.** Nu se rulează.

## Ce rămâne în plan
- **Lotul E** (UT Bot pe daily) rulează; e pre-înregistrat în `1ecdf4a`.
- **Lotul Z:** confirmarea lui M1 pe seif, plus a lui E, dacă trece.
- **Ideile noi cu putere reală** trebuie să aibă multe perioade
  independente, nu doar multe trade-uri. Pentru ele propun un lot nou
  separat, cu raționamentul economic, înainte de orice test.
