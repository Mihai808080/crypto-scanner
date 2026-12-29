# Pre-înregistrare — Lot AQ: robustețea M1 pe intervalele vecine 4h, 12h, 1D (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn** pe aceste
intervale. S-au calculat doar numărătorile și dispersia R fără semn
(`mde.json`).

## De ce
M1 e confirmat pe 8h:
- **lotul A:** +0,189R;
- **seiful, lotul Z:** +0,176R;
- **null-ul de regim, lotul AO:** setup-ul adaugă +0,17R.

Pe 1h, mecanismul înrudit S2 a eșuat (lot AN, −0,115%). **Întrebarea pentru
4 ian.:** e M1 un efect real al mecanismului, care ar trebui să se vadă și
pe intervalele vecine, sau o potrivire îngustă pe 8h?
- Un efect robust trebuie să apară măcar pe 4h și 12h.
- Dacă apare doar pe 8h, e un semnal de fragilitate (raportat ca atare).

## Regulile (fixe)
- **Motorul M1** (`backtests/m1mm2`, `VARIANTS["M1"]`) e **neschimbat, cu
  aceiași parametri în BARE:**
  - pivoți k=3;
  - niveluri 0,382 / 0,5 / 0,618 cu ponderi 0,3 / 0,3 / 0,4;
  - stop la baza − 0,3 ATR;
  - țintă la extensia 1,0;
  - expirare după 30 de bare;
  - ieșire de timp după 100 de bare;
  - filtrul EMA200 pe același interval.
- **Se schimbă doar agregarea barelor:** bare complete, aliniate UTC, la fel
  ca `to_8h` (verificat: `to_tf(8) == to_8h`).
- **Costurile** sunt cele din lotul A: comision 0,05%, slippage după
  lichiditate pe stop și pe ieșirea la timp, funding real. Lichiditatea minimă
  e de $2 mil.
- **Null-ul B** e identic cu lotul AO: 200 de replici, aceeași direcție și
  geometrie, intrare aleatorie în același regim EMA200 și același an, pe
  intervalul respectiv.
- **Datele:** jumătatea A (primar) și seiful B, 2020 → 2026-11.
  - Seiful e „ars” pentru M1 pe 8h, dar tranzacțiile pe 4h/12h/1D n-au fost
    calculate nicăieri.
  - Corelația cu 8h există (aceleași monede, aceeași perioadă) și e declarată.

## Puterea (înainte de rezultate)
Se completează din `mde.json`, înainte de rulare:
- **Calibrare:** ICC-ul lunar se ia din eroarea standard publicată a lotului
  A pe 8h (0,058R) și se aplică la celelalte intervale.

| | n | luni | σ R fără semn | MDE lot (Holm m=3) | MDE cumulat m=151 |
|---|---:|---:|---:|---:|---:|
| (8h, referință) | 11.546 | 81 | 1,55R | (eroarea standard publicată 0,058R → deff 15,9, ICC 0,106) | |
| 4h | 23.839 | 82 | 1,54R | 0,18R | 0,25R |
| 12h | 7.309 | 79 | 1,53R | 0,19R | 0,26R |
| 1D | 3.148 | 76 | 1,51R | 0,20R | 0,27R |

- **Costul mediu** e mic: 0,01–0,03R, pentru că stopurile sunt largi.
- **Puterea:** corelația în cadrul lunii (ICC ≈ 0,11) domină, așa că mai multe
  tranzacții pe lună aproape nu scad eroarea standard.
- **MDE-ul (0,18–0,20R) e cât efectul M1 pe 8h (0,18–0,19R)**, deci puterea e
  de ~80% pe fiecare interval și jumătate, dacă efectul e la fel de mare.
- Un eșec poate fi deci și lipsă de putere. De aceea se raportează și
  diferența față de null-ul B și CI-urile, nu doar verdictul.
- 1D are aceeași putere ca celelalte, deci contează la fel.

## Criteriile (pentru fiecare interval, pe A și separat pe B; toate obligatorii)
1. p < 0,05 Holm m=3 (clusterizat pe lună), cu media > 0.
2. Bate ≥ 95% din null-ul B.
3. > 0 în ≥ 2/3 din ani (anii cu cel puțin 30 de tranzacții).
4. > 0 fără top 5%.
5. Media > 0 înainte de 2024.

**Raportat:**
- Holm cumulat m=151;
- diferența pereche față de null-ul B;
- long și short.

## Ce înseamnă (decis acum)
- **ROBUST pe un interval** = trece toate criteriile pe A **și** pe B.
- **M1 se consideră robust** dacă e ROBUST pe cel puțin unul dintre 4h și 12h.
- **1D** are, după MDE, aceeași putere ca 4h și 12h. Se raportează la fel,
  dar regula „robust” rămâne pe 4h/12h, cum a fost scrisă.
- **Dacă niciun interval vecin nu trece,** M1 rămâne confirmat pe 8h, dar se
  raportează pentru 4 ian. ca **fragil pe interval**, cu recomandarea ca
  plafonul de risc să țină cont de asta.
- **Nu se alege intervalul „cel mai bun”** pentru tranzacționare din acest
  lot. Intervalul rămâne 8h.

**Contor 148 → 151** (după lotul AR, #105).
