# Lot AT — numere rotunde (Osler) pe perpetuele nevăzute — preînregistrare, 29 dec. 2026

Scrisă și urcată înainte de orice rezultat cu semn. Până acum am rulat doar numărarea și dispersia fără
semn (`mde_A.json`).

## De ce e o idee nouă
În program, numerele rotunde au apărut o singură dată: ca unul din tipurile de nivel în SFP (PB1X, 12
monede, iulie). Acolo, testul era „sweep și revenire” pe un nivel de lichiditate, nu efectul rotunjimii.
Lotul AT testează direct ipotezele lui Osler (FX, 2003 și 2005), pe 320 de contracte perpetue nevăzute,
cu control încorporat: **aceleași reguli la niveluri care nu sunt rotunde**.

## Mecanismul (cine plătește)
- **R1, respingere (Osler 2003):** ordinele de take-profit și limitele se adună la prețuri rotunde.
  La prima atingere, prețul se oprește și se întoarce. Plătesc cei care cumpără (vând) chiar în zidul de
  ordine.
- **R2, trecere (Osler 2005):** stopurile stau chiar după prețul rotund. După trecere, se declanșează în
  lanț și mișcarea accelerează. Plătesc cei ale căror stopuri sunt executate la piață.

## Definiții (fixe)
- **Date:** bare 1h, contracte perpetue USDT-M, jumătatea A (320), 2020-01 → 2026-11, inclusiv
  delistatele. Lichiditate ≥ 10 mil. USDT/zi (mediana pe 30 de zile).
- **Nivel rotund:** preț cu 2 cifre semnificative, adică multiplu de S = 10^(floor(log10 p) − 1), unde p
  e închiderea barei anterioare. Exemple: 0,43; 1,4; 7,3; 48.000.
- **Nivel placebo:** aceeași grilă deplasată cu 0,3·S și 0,7·S (de exemplu 0,433 și 0,437). Distanța
  dintre niveluri e aceeași; lipsește doar rotunjimea.
- **Eveniment:** prima atingere a unui nivel în ultimele 24 de bare. Cazuri:
  - în sus: high-ul barei trece de maximul ultimelor 24 de bare și există un nivel între ele. Se ia
    nivelul cel mai îndepărtat atins.
  - în jos: simetric.
  - Bara care atinge niveluri în ambele direcții e sărită.
- **Clasificare după închiderea barei de atingere:**
  - **R1:** închide înapoi, de partea de unde a venit → poziție CONTRA atingerii (short după atingere de
    jos, long după atingere de sus).
  - **R2:** închide dincolo de nivel → poziție ÎN direcția trecerii.
- **Execuție:** intrare la open-ul barei următoare. Ieșire la open după h ore, cu h = 1, 4, **8**, 24.
  **Orizontul primar e 8h**; celelalte sunt descriptive.
- **Răcire:** cel mult un eveniment la 8 bare pe monedă și pe flux (rotund-R1, rotund-R2, placebo-R1,
  placebo-R2).
- **Costuri:** comision 0,05% pe parte, slippage după lichiditate, funding real (evkit).

## Ipoteze primare și criterii
Ipotezele primare sunt R1 și R2 la nivelurile rotunde, la 8h. Holm în lot m = 2; contor 152 → **154**.
Un CÂȘTIGĂTOR trebuie să îndeplinească toate condițiile:
1. R net mediu > 0, care trece Holm în lot (p din CI grupat pe zi);
2. bate ≥ 95% din null-ul cu direcție aleatorie (200 de rulări, aceleași evenimente);
3. e pozitiv în ≥ 2/3 din anii cu ≥ 30 de evenimente;
4. rămâne > 0 fără cele mai bune 5% din evenimente;
5. **bate placebo-ul:** diferența zilnică (rotund − placebo) a mediilor nete e > 0, cu p < 0,05 (zile
   grupate pe lună).

Condiția 5 ține locul null-ului de regim: placebo-ul are exact aceeași structură de eveniment (prima
atingere a unui nivel în 24h, aceeași clasificare, aceeași execuție), la aceeași distanță, doar fără
rotunjime.

Descriptiv, fără vot: orizonturile 1/4/24h, nivelurile „de rangul 5” (multiplu de 5·S, de exemplu 0,45 și
1,5), long/short, funding, stres cu costuri dublate.

Dacă un câștigător trece pe A, urmează o confirmare pe seif (B), cu aceleași reguli și fără contor nou.
Dacă nu trece, seiful nu se atinge.

## MDE (din numărare și dispersie fără semn, `mde_A.json`)
| flux | evenimente | zile G | σ 8h | MDE lot (deff 3 / ICC 0,2) |
|---|---:|---:|---:|---|
| rotund R1 | 95.814 | 2.466 | 5,37% | 0,09% / 0,16% |
| rotund R2 | 53.464 | 2.409 | 5,48% | 0,13% / 0,17% |
| placebo R1 | 133.918 | 2.479 | 5,10% | 0,07% / 0,15% |
| placebo R2 | 57.376 | 2.405 | 4,76% | 0,11% / 0,14% |

Costul mediu pe eveniment e 0,27%. Testul poate detecta efecte brute mult mai mici decât costul, deci are
putere. Ca să fie tranzacționabil, brutul trebuie să depășească ~0,27%.

## Ce NU fac
Fără lane, fără merge. Date publice Binance. Nicio variantă suplimentară (alte grile, alte orizonturi
primare) în acest lot.
