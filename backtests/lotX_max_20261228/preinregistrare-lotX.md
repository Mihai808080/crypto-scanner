# Pre-înregistrare — Lot X: efectul „loterie” (MAX), cross-sectional (2026-12-28)

**Contor cumulat: 114 → 115** (o variantă).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar săptămânile și a măsurat dispersia randamentului
  **fără semn** (rădăcina mediei pătratelor).
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** nouă, cu raționament economic (mandatul lui Mihai: „inventează altele
cu raționament economic”).

## Ipoteza economică
Mulți cumpărători caută „bilete de loterie”: monede care au avut recent o zi de
creștere extremă. Plătesc prea mult pentru șansa unui nou salt, așa că acele
monede sunt supraevaluate și rămân apoi în urmă față de cele „plictisitoare”.
Efectul (MAX) e documentat pe acțiuni; aici se testează pe perpetue crypto.

## Regula — jumătatea A (320 de contracte perpetue nevăzute)
Aceeași construcție de portofoliu ca loturile P și D; se schimbă doar
clasamentul.
- **Rebalansare:** în fiecare luni la 00:00 UTC, din iunie 2020 până în
  noiembrie 2026.
- **Eligibile:** cel puțin 60 de zile de istoric, volum zilnic mediu pe
  30 de zile ≥ **$5 mil**. Săptămâna intră doar dacă sunt cel puțin **25** de
  monede eligibile.
- **Clasament:** MAX = cel mai mare randament zilnic (00:00 → 00:00 UTC) din
  ultimele **28** de zile.
  - **Long:** cele mai mici 20% MAX. **Short:** cele mai mari 20% MAX.
  - Ponderi egale, notional brut 1 (jumătate pe fiecare parte).
- **Ținere:** 7 zile. La delistare, ieșire la ultimul close cunoscut.
- **Costuri:** comision + slippage dus-întors pentru fiecare monedă intrată nou
  în portofoliu; funding real pe ambele părți.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net săptămânal mediu > 0.
   - Săptămânile nu se suprapun; t simplu pe 307 săptămâni.
   - Holm m=1 în lot; se raportează și Holm m=115 cumulat.
2. **Null:** 200 de rulări cu clasament aleator, pe același univers eligibil.
   Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de săptămâni.
4. **Coada:** > 0 și fără cele mai bune 5% din săptămâni.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** partea long și partea short separat.

## MDE (`mde.json`)
| săptămâni | univers median | σ fără semn / săpt. | MDE lot | MDE cumulat m=115 |
|---:|---:|---:|---:|---:|
| 307 | 85 | 4,0% | 0,63% | 0,98% |

**Atenție la semn:** în crypto, unele studii găsesc efectul MAX invers
(continuare). Lotul testează doar direcția pre-înregistrată mai sus.

## Confirmare
Dacă X câștigă, se rulează o dată pe seiful B (`run_lot.py B 115`) înainte să
fie păstrat pentru discuția din 4 ianuarie.
