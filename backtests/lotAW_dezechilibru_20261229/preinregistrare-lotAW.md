# Lot AW — dezechilibrul zilnic al ordinelor taker (Chordia–Subrahmanyam) — preînregistrare, 29 dec. 2026

Scrisă și urcată înainte de orice rezultat cu semn. Până acum am rulat doar numărarea și dispersia fără
semn: `mde_A_z2.json` (prag 2) și `mde_A.json` (prag final 1,5).

## De ce e nou
Fluxul taker a fost folosit în program de două ori:
- în **G**, pe 1h: absorbție, contrarian față de agresiune, cu condiția ca prețul să nu se miște;
- în **PB4**, ca filtru de confirmare la breakout.

Ipoteza de aici e opusă și pe alt orizont: **continuare** după o zi cu dezechilibru neobișnuit.
Chordia și Subrahmanyam (2004, JFE) au arătat pe acțiunile NYSE că dezechilibrul zilnic de ordine e
autocorelat (ordinele mari sunt sparte în bucăți pe mai multe zile) și prezice pozitiv randamentul de a
doua zi, peste randamentul din ziua respectivă.

## Mecanismul (cine plătește)
Un participant informat sau mare își împarte ordinul pe mai multe zile. Ziua cu agresiune neobișnuită
anunță că mai urmează flux în aceeași direcție. Plătesc furnizorii de lichiditate și cei care stau
contra fluxului a doua zi.

## Definiții (fixe)
- **Date:** jumătatea A (320 de contracte perpetue nevăzute), 2020 → 2026-11, inclusiv delistatele.
  Lichiditate ≥ 10 mil. USDT/zi. Doar zilele UTC complete (24 de bare 1h).
- **OIB zilnic:** taker_buy_quote / quote_vol pe ziua UTC.
- **z:** (OIB − media) / abaterea standard, pe cele 60 de zile anterioare. E nevoie de ≥ 40 de zile
  valide.
- **Eveniment:** z ≥ +1,5 → **LONG**; z ≤ −1,5 → **SHORT**. Intrare la open-ul zilei următoare (00:00
  UTC). Răcire: 3 zile pe monedă.
- **Ieșire:** la open, după **24h (H1, primar)** sau **72h (H2)**.
- **Costuri:** comision 0,05% pe parte, slippage după lichiditate, funding real (evkit).

**Notă despre prag:** primul prag (|z| ≥ 2) a dat 7.066 evenimente, cu MDE la 24h de 0,33–0,46%, peste
costul de 0,27%. L-am coborât la 1,5 **doar din numărare**, fără niciun randament calculat.

## Null-uri
- **Null A:** direcție aleatorie pe aceleași evenimente (200 de rulări).
- **Null C, randament potrivit** (ține locul null-ului de regim; e mai strict, pentru că 80% din
  evenimente au randamentul zilei în direcția fluxului). Pentru fiecare eveniment iau zilele de control
  din aceeași monedă și același an:
  - |z| < 1 (flux normal);
  - același semn al randamentului zilei;
  - |r| între 0,75 și 1,33 × |r| al evenimentului (lărgit la 0,5–2 dacă sunt sub 5 zile);
  - același sens d, aceleași costuri.

  Testul e diferența pereche (eveniment − media controalelor), cu CI grupat pe lună. Separă informația
  din flux de simplul moment al zilei.

## Criterii (CÂȘTIGĂTOR = toate), pe H1 și pe H2
1. R net mediu > 0, care trece Holm în lot, m = 2 (CI grupat pe zi);
2. bate ≥ 95% din null-ul A;
3. pozitiv în ≥ 2/3 din anii cu ≥ 30 de evenimente;
4. > 0 fără cele mai bune 5%;
5. **bate null-ul C:** diferența pereche > 0, cu p < 0,05.

Descriptiv: long/short, evenimente „aliniate” (randamentul zilei în direcția fluxului) vs. „divergente”,
stres cu costuri dublate, Holm cumulat m = 159. Contor 157 → **159**. Dacă e CÂȘTIGĂTOR pe A, urmează o
confirmare pe seif B, cu aceleași reguli. Altfel seiful nu se atinge.

## MDE (`mde_A.json`)
- n = 14.562 evenimente, în 2.231 de zile; 48% long.
- 95% din evenimente au cel puțin 3 controale, cu o mediană de 13.
- σ 24h = 7,4%; σ 72h = 12,3%. Cost mediu 0,27%.
- **MDE lot: 24h 0,27–0,33%; 72h 0,46–0,54%** (ICC 0,2 / deff 3).

Puterea e la limită: detectăm un edge net de ~0,3% pe tranzacție la 24h, cât costul. Un efect mai mic
nu ar fi oricum tranzacționabil.

## Ce NU fac
Fără lane, fără merge, fără alte praguri sau ferestre după rezultate. Date publice Binance.
