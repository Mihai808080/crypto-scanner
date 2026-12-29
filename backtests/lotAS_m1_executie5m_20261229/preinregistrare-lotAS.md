# Lot AS — M1 cu execuție „taker întârziat” pe 5 minute (A + seif) — preînregistrare, 29 dec. 2026

Scris și urcat ÎNAINTE de descărcarea datelor de 5 minute pentru lunile cu umpleri M1. Până la acest
commit nu am niciun rezultat al lui M1 pe 5 minute.

## Întrebarea
M1 (confirmat: lot A #70, seif lot Z #74, null de regim AO #104, intervale AQ #106) presupune ordine
LIMITĂ la nivelurile Fibonacci 0,382 / 0,5 / 0,618, umplute imediat ce bara de 8h atinge nivelul.
Raportul lotului Z scrie: „testul de execuție e slab; selecția adversă la ordinele limită nu se poate
măsura pe bare de 1h”. Lotul AS întreabă: **rămâne M1 pozitiv dacă renunți la ordinul limită și intri
la piață, cu întârziere, după ce prețul a atins nivelul?** E cazul cel mai rău realist pentru umplere:
nu mai există coadă la ordinul limită, nici selecție adversă ascunsă — doar prețul real de după atingere.

## Ce rămâne neschimbat
- Motorul M1 (`backtests/m1mm2/backtest_m1_mm_m2.py`, varianta M1) și costurile din lotul A
  (`backtests/lotA_m1_20261228/lota.py`: comision 0,05% pe parte, slippage pe benzi de lichiditate,
  funding real, MIN_LIQ 2 mil. USDT/zi, END 2026-12-01). Aceleași semnale, aceleași niveluri, aceleași
  ponderi, același stop, aceeași țintă, aceeași bară și același preț de ieșire.
- Universul: jumătatea A (320 de contracte) și seiful B (293), din `backtests/perp_univ/universe.json`.

## Execuția testată (E1 — ipoteza primară)
Pentru FIECARE umplere a fiecărei tranzacții M1 (nivelul li umplut în bara de 8h i, după motor):
1. Iau barele de 5 minute din intervalul barei i de 8h (date publice Binance USDT-M, arhive lunare 5m
   de pe data.binance.vision, descărcate doar pentru lunile care conțin bare de umplere).
2. Găsesc PRIMA bară de 5m care atinge nivelul (long: low ≤ nivel; short: high ≥ nivel).
3. Intrarea E1 = **open-ul barei de 5m URMĂTOARE** (ordin la piață după închiderea barei care a atins),
   plus slippage de intrare `slip_for(lichiditate)` în defavoarea mea, plus comisionul de 0,05% (deja
   folosit și la M1).
4. Dacă acest open e deja dincolo de stop (long: ≤ stop; short: ≥ stop), umplerea NU se face (pondere 0)
   — un trader nu intră după ce stopul e depășit. Raportez numărul.
5. Dacă nicio bară de 5m nu atinge nivelul (nepotrivire între 5m și 1h agregat), păstrez umplerea limită
   a motorului și raportez numărul. Dacă lipsesc datele de 5m pentru luna respectivă, tranzacția iese din
   comparație (din M1 și din E1, pereche) și raportez acoperirea.
6. Ieșirea: aceeași ca la M1 (bară, preț, motiv). Slippage-ul de ieșire: regula lotului A.
7. Normare: același 1R ca la M1 (risc = |intrare medie limită − stop|) și aceleași unități pe nivel
   (ponderile 0,30/0,30/0,40). R_E1 = Σ w·d·(ieșire − e_E1) / (Σw_M1 · risc), minus comision, slippage
   și funding calculate pe umplerile E1 (aceleași formule ca în `costs()` din lotul A).

**Limitare declarată:** ieșirile rămân cele din motorul pe 8h (nu refac stop/țintă pe 5m); lotul măsoară
doar costul intrării.

## Descriptiv (fără contor, fără verdict)
- **E1b:** la fel ca E1, dar intrarea la open-ul celei de-a 4-a bare de 5m după atingere (15 minute).
- Diferența pereche D = R_E1 − R_M1 pe aceleași tranzacții (medie, CI, pe ani, long/short).
- Câte umpleri sunt la piață mai bune decât nivelul (prețul a revenit) și câte mai proaste.

## Criteriu (pre-fixat)
**M1 supraviețuiește execuției taker** dacă, pe tranzacțiile acoperite, POOLED A + seif:
- media R_E1 netă > 0;
- CI 95% cu cluster pe lună (aceeași metodă ca în loturile A/Z) cu capătul de jos > 0;
- p < 0,05 (o singură ipoteză primară în lot, Holm intern m = 1);
- și media R_E1 > 0 pe FIECARE jumătate separat (fără cerință de semnificație pe jumătate).
Altfel verdictul e: „M1 depinde de umplerile limită; pe hârtie trebuie ordine limită reale”.
Holm cumulat m = 152 îl raportez, nu e criteriu (confirmare de execuție, ca Z2).

## MDE (calculat înainte, din erorile standard publicate)
- Lot A: CI [0,075; 0,304] → SE ≈ 0,058R; seif Z: CI [0,068; 0,283] → SE ≈ 0,055R; pooled SE ≈ 0,040R.
- MDE (putere 80%, α = 0,05 bilateral) = 2,8 × SE: **A ≈ 0,16R, seif ≈ 0,15R, pooled ≈ 0,11R**.
- De aceea criteriul e pe POOLED: dacă intrarea taker costă ~0,05R, M1 ar rămâne la ~0,13R — sub MDE pe
  o jumătate (putere ~60%), dar peste MDE pooled (putere ~90%). Acoperirea parțială a datelor de 5m
  (luni lipsă) mărește SE; raportez SE-ul real.

## Contor
151 → **152** (E1).

## Ce NU fac
Fără lane, fără merge, fără postare. Datele sunt publice (data.binance.vision); nu se descarcă nimic
privat. Cache-ul de 5m descărcat aici se șterge împreună cu cel din lotul S după 4 ianuarie.
