# Lot AS — M1 cu intrare la piață, întârziată, refăcută pe 5 minute — 2026-12-29

**Preînregistrare:** `backtests/lotAS_m1_executie5m_20261229/preinregistrare-lotAS.md`, commit `db3080d`,
urcat înainte de descărcarea datelor de 5m. Cod: `lotas.py`; rezultate brute: `results_lotAS.json`.
**Contor:** 151 → **152**.

## Verdict
**M1 SUPRAVIEȚUIEȘTE execuției taker** — toate cele cinci condiții pre-fixate sunt îndeplinite.

Întrebarea venea din raportul lotului Z: M1 folosea ordine limită umplute la simpla atingere a nivelului,
iar selecția adversă (se umplu mai des ordinele după care prețul continuă împotriva ta) nu se putea măsura
pe bare de 1h. Aici am eliminat complet ordinul limită: după ce o bară de 5m atinge nivelul, intru **la
piață, la open-ul barei de 5m următoare**, cu slippage de intrare în defavoare. Astfel nu mai contează
nici coada, nici selecția adversă: se plătește prețul real de după atingere.

| | n | M1 (limită, referință) | **E1: taker, 5 min după atingere** | E1b: taker, 15 min după | D = E1 − M1 |
|---|---:|---|---|---|---|
| **A** (320 monede) | 11.545 | +0,189R [0,076; 0,303] | **+0,169R [0,056; 0,282], p=0,003** | +0,158R, p=0,006 | −0,021R [−0,023; −0,018] |
| **Seif B** (293) | 9.682 | +0,176R [0,069; 0,283] | **+0,156R [0,050; 0,263], p=0,004** | +0,144R, p=0,008 | −0,019R [−0,023; −0,016] |
| **Pooled A+B** | 21.227 | +0,183R [0,074; 0,293] | **+0,163R [0,054; 0,272], p=0,003** | +0,151R, p=0,006 | −0,020R [−0,023; −0,017] |

CI 95% cu cluster pe lună (G = 80–81). Acoperire: 21.227 din 21.228 de tranzacții (o tranzacție fără 5m).
Toate cele 58.040 de umpleri au avut o atingere pe 5m (zero nepotriviri cu barele de 1h); 97 de umpleri
(0,2%) au fost sărite pentru că open-ul următor era deja dincolo de stop.

**Costul real al execuției la piață e mic: −0,02R pe tranzacție** (cam 11% din edge). Dacă aștepți
15 minute, costă −0,03R. Efectul nu venea din umplerile „norocoase” ale ordinului limită.

## Detalii E1 (descriptiv)
- Pe direcție (pooled): short +0,209R, long +0,091R. Același tipar ca la M1: edge-ul e mai ales pe short.
- Pe ani (pooled): 2020 +0,21R; 2021 +0,27R; 2022 +0,05R; 2023 +0,22R; 2024 +0,08R; 2025 +0,17R;
  2026 +0,21R. **7/7 ani pozitivi**, pe A și pe seif separat.
- Holm cumulat m = 152 (prag 0,00033): nu trece pe nicio jumătate (p ≈ 0,003). Nu era criteriu
  (confirmare de execuție, ca Z2), dar o spun.

## Avertismente sincere
1. **MDE-ul din preînregistrare era prea optimist pentru pooled.** Am presupus că jumătățile A și B sunt
   independente (SE pooled ≈ 0,040R). Clusterul pe lună le pune în aceleași luni, deci SE pooled real
   e 0,056R, cât al unei singure jumătăți. Criteriul a trecut oricum, pe fiecare jumătate separat chiar
   și cu p < 0,005; dar puterea pooled a fost mai mică decât am scris.
2. **Doar intrarea e refăcută pe 5m.** Ieșirile (stop, țintă, timp) rămân cele din motorul pe 8h, cu
   aceleași reguli conservatoare (stop înainte de țintă în aceeași bară; țintă interzisă în bara primei
   umpleri). Nu am refăcut ieșirile pe 5m.
3. Comisionul folosit e 0,05% pe ambele părți, ca la M1 (deja preț de taker); un ordin limită real ar
   plăti mai puțin la intrare. E1 nu e deci mai ieftin decât M1 la comision, doar mai scump la preț.
4. Corelația și plafonul de poziții rămân la fel ca la M1 (până la 169 de poziții simultane fără plafon).

## Ce înseamnă pentru 4 ianuarie
M1 nu mai depinde de presupunerea „ordinul limită se umple când atinge”. O variantă executabilă la piață
(alertă la atingere → ordin market) păstrează ~89% din edge pe ambele jumătăți. Rămâne de decis de Mihai
dacă vrea lane pe hârtie (sizing 0). Nimic pornit, fără merge.

## Date
Arhive lunare 5m USDT-M publice (data.binance.vision), doar lunile cu umpleri M1 (12.901 luni, 604 monede),
păstrate doar ferestrele barelor de umplere în `backtests/perp_univ/.cache/lotAS/` (nu e în git). Se șterg
împreună cu cache-ul 5m după 4 ianuarie.
