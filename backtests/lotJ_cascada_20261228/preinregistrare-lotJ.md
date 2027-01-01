# Pre-înregistrare — Lot J: lichidare în cascadă + revenire (2026-12-28)

**Contor cumulat: 102 → 104** (două variante: J1 = ieșire după 24h, J2 = după 4h).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** de la Mihai („lichidare în cascadă + revenire”).

## Ipoteza economică
O cascadă de lichidări e vânzare (sau cumpărare) **forțată**, nu informație nouă:
pozițiile cu levier sunt închise de bursă indiferent de preț. Când presiunea
forțată se termină, prețul tinde să revină o parte din drum.
- Binance nu are arhivă publică de lichidări. Cascada se vede indirect: o
  mișcare de preț foarte mare **în aceeași oră** cu o scădere bruscă a open
  interest (pozițiile dispar).

## Regula — bare de 1h, jumătatea A (320 de contracte perpetue nevăzute)
- **Date:** prețuri 1h (deja folosite) + `metrics` din arhiva publică Binance
  (open interest în contracte, instantanee la ora fixă; altcoin-urile au date
  din dec. 2021).
- **Semnal pe bara i (de la ts la ts+1h):**
  - |randamentul barei| ≥ **4 ×** mediana |randamentului 1h| din ultimele
    **168** de bare;
  - **și** open interest scade cu ≥ **3%** între instantaneul de la ts și cel de
    la ts+1h.
- **Direcție:** **contrară mișcării** (long după cascada de vânzare, short după
  short squeeze).
- **Intrare:** la open-ul barei i+2, adică la ts+2h (o oră de siguranță pentru
  momentul în care Binance publică open interest).
- **Ieșire:** J1 după **24h**, J2 după **4h**.
- O singură poziție pe monedă: după un semnal, moneda e ocupată 24h.
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.

Pragurile (4 × și 3%) sunt valorile inițiale din `lotj.py`; nu au fost schimbate.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului**.
   - Holm m=2 în lot (J1, J2); se raportează și Holm m=104 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | evenimente / zi | parte long | cost mediu | σ fără semn 24h / 4h | MDE 24h (efect de design 3) | MDE 4h (efect de design 3) | MDE cumulat m=104, 24h / 4h |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10.257 | 1.625 | 6,3 | 81% | 0,27% | 10,5% / 4,8% | 0,55% | 0,25% | 0,77% / 0,35% |

**Atenție:** 81% din semnale sunt long (cascadele de vânzare sunt mult mai dese).
Rezultatul e deci mai ales o afirmație despre revenirea după căderi forțate; nullul
cu direcție aleatorie și partea pe direcții separă asta de simpla tendință a pieței.

## Confirmare
Dacă J1 sau J2 câștigă, se descarcă `metrics` pentru seiful B și se rulează o
dată (`run_lot.py B`) înainte să fie păstrat pentru discuția din 4 ianuarie.
