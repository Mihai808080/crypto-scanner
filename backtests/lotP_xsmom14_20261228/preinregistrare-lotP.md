# Pre-înregistrare — Lot P: momentum cross-sectional 14 zile → 7 zile (2026-12-28)

**Contor cumulat: 108 → 109** (o variantă).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar săptămânile și a măsurat dispersia randamentului
  **fără semn** (rădăcina mediei pătratelor).
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** de la Mihai („momentum cross-sectional 14d→7d”).

## Ipoteza economică
În crypto, atenția și banii noi se concentrează pe monedele care au urcat
recent, iar cele care au căzut sunt evitate. Asta poate face câștigătorii
relativi să continue să-i bată pe perdanți câteva săptămâni.
- Strategia e **neutră față de piață** (long câștigători, short perdanți), deci
  e o sursă de randament diferită de M1.

## Regula — jumătatea A (320 de contracte perpetue nevăzute)
E regula lotului D (nerulat, vezi mai jos), cu fereastra de **14 zile** în loc
de 21.
- **Rebalansare:** în fiecare luni la 00:00 UTC, din iunie 2020 până în
  noiembrie 2026.
- **Eligibile:** cel puțin 60 de zile de istoric, volum zilnic mediu pe
  30 de zile ≥ **$5 mil**. Săptămâna intră doar dacă sunt cel puțin
  **25** de monede eligibile.
- **Clasament:** după randamentul pe ultimele 14 zile.
  - **Long:** cele mai bune 20%. **Short:** cele mai slabe 20%.
  - Ponderi egale, notional brut 1 (jumătate pe fiecare parte).
- **Ținere:** 7 zile, până la rebalansarea următoare. La delistare, ieșire la
  ultimul close cunoscut.
- **Costuri:** comision + slippage dus-întors pentru fiecare monedă intrată
  nou în portofoliu (cele care rămân nu plătesc din nou); funding real pe
  ambele părți.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net săptămânal mediu > 0.
   - Săptămânile nu se suprapun; t simplu pe 307 săptămâni.
   - Holm m=1 în lot; se raportează și Holm m=109 cumulat.
2. **Null:** 200 de rulări cu clasament aleator, pe același univers eligibil.
   Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de săptămâni.
4. **Coada:** > 0 și fără cele mai bune 5% din săptămâni.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** partea long și partea short separat.

## MDE (`mde.json`)
| săptămâni | univers median | σ fără semn / săpt. | MDE lot | MDE cumulat m=109 |
|---:|---:|---:|---:|---:|
| 307 | 85 | 3,9% | 0,62% | 0,97% |

**Despre lotul D:** fusese lăsat nerulat (PR #72) pe un σ **presupus** de
6–9%, care dădea un MDE de ~1%. Dispersia măsurată fără semn e 3,9%, deci
presupunerea fusese prea pesimistă. Se rulează doar varianta de 14 zile cerută
de Mihai; varianta de 21 de zile din D rămâne nerulată și nu intră în contor.

## Confirmare
Dacă P câștigă, se rulează o dată pe seiful B (`run_lot.py B`) înainte să fie
păstrat pentru discuția din 4 ianuarie.
