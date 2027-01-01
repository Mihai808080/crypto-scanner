# Lot A — testul formal M1 simplu pe contracte perpetue nevăzute (2026-12-28)

**Contor 89 → 90.**

**Pre-înregistrare:** `backtests/lotA_m1_20261228/preinregistrare-lotA.md`,
publicată în commit `da026bf` (12:09 CET), înainte de rulare.
- MDE: 0,070R.
- Rezultatele brute sunt în `results_lotA.json` și `null_means.json`.
- Niciun parametru nu a fost schimbat după rezultate.

## Verdict
**CÂȘTIGĂTOR pe lot** (toate cele patru criterii pre-înregistrate).
**Pică la corecția cumulată** (Holm m=90).

| Criteriu | Rezultat | Trece? |
|---|---|---|
| 1. R net mediu > 0, Holm m=1 | **+0,189R**, CI [+0,075; +0,304], G=81 luni, p=0,0015 | da |
| (Holm cumulat m=90, raportat) | p=0,0015 > 0,00056 | nu |
| 2. Bate ≥ 95% din null | null: medie +0,012R, p95 +0,035R, max +0,043R. M1 bate **100%** | da |
| 3. ≥ 2/3 din ani pozitivi | **7 din 7** (2020–2026) | da |
| 4. > 0 fără cele mai bune 5% | +0,052R | da |

**Eșantionul:** 11.546 de trade-uri pe 317 contracte perpetue Binance din
jumătatea A. Toate sunt monede pe care nimeni din program nu le-a văzut,
inclusiv cele delistate. Costurile includ comision, slippage pe lichiditate
și funding real.

## Detalii (descriptiv)
- **Componente pe trade:**
  - brut +0,215R;
  - comision −0,011R;
  - slippage −0,010R;
  - funding −0,005R;
  - **net +0,189R**.
- **Stres cu costuri dublate:** +0,168R.
- **PF net:** 1,32. **Win rate:** 40%. Edge-ul vine din raportul
  câștig/pierdere, nu din frecvență.
- **Pe direcție:**
  - short +0,230R (n=7.003, p=0,008);
  - long +0,127R (n=4.543, p=0,22, nesemnificativ).
- **Pe ani:**
  - 2020: +0,32R (n=176);
  - 2021: +0,26R (963);
  - 2022: +0,08R (1.204);
  - 2023: +0,22R (1.433);
  - 2024: +0,10R (2.427);
  - 2025: +0,21R (3.041);
  - 2026: +0,27R (2.302).
- **Pe lichiditate:** pozitiv în toate benzile.
  - sub $10 mil: +0,21R;
  - $10–50 mil: +0,19R;
  - $50–200 mil: +0,17R.
- **Pe monede:** 151 din 184 (82%) sunt pozitive, dintre cele cu ≥ 20 de
  trade-uri.
- **Alte grupări ale incertitudinii:** p-ul rămâne mic indiferent de cum se
  grupează trade-urile. Cluster pe zi: CI [+0,12; +0,26]. Cluster pe monedă:
  CI [+0,16; +0,22].

## Avertismente importante
1. **Portofoliul e problema reală, nu edge-ul.** Pe 317 monede, M1 ajunge la
   până la **169 de poziții deschise simultan**, toate corelate cu piața.
   - La 0,5% risc pe trade, cea mai proastă lună ar fi −78% și DD-ul simplu
     126%. Asta e de nefolosit.
   - Ca să fie suportabil, riscul pe trade trebuie să fie de ~10 ori mai
     mic, sau numărul de poziții plafonat.
   - Raportul randament/DD rămâne ~8,6 pe 80 de luni, la orice mărime a
     riscului.
2. **Execuția limită e presupusă la atingere.** Intrarea se consideră umplută
   când prețul atinge nivelul, fără slippage la intrare. Pe monedele mici,
   umplerea reală e mai proastă: unele ordine nu s-ar umple, iar cele umplute
   sunt mai des cele care continuă împotriva ta.
   - Testul de stres acoperă doar comisionul și slippage-ul, nu această
     selecție.
3. **Pică la Holm cumulat.** Programul a testat 90 de variante; la acest
   nivel de corecție, p=0,0015 nu ajunge.
4. **Lunile negative:** 30 din 80, la orice mărime a riscului.

## Ce urmează (conform planului)
- **Lotul Z:** M1 rulează o dată pe **seif** (293 de monede neatinse), cu
  aceleași reguli. Ce nu se confirmă acolo nu se propune ca lane.
- **Lotul B:** cele trei filtre economice pe M1 (flux taker, funding
  aglomerat, șoc de volatilitate), pre-înregistrate separat.
- **Simularea de portofoliu cu plafon de poziții și execuție limită
  pesimistă** e o ipoteză separată. O propun pentru decizia lui Mihai,
  înainte de orice lane.

**Niciun lane din acest rezultat.** Decizia e a lui Mihai.
