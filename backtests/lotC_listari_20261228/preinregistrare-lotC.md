# Pre-înregistrare — Lot C: short pe listările noi de perpetue (2026-12-28)

**Mandat:** Mihai, 28 dec. 2026. Planul e în
`docs/briefs/plan-cercetare-2026-12-28.md` (PR #69).

**Contor cumulat:** +1 variantă (C1). E pre-înregistrată după lotul A, deci
**90 → 91**. Numerotarea din plan era orientativă: contorul crește în
ordinea pre-înregistrărilor.

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` doar numără listările.
- Niciun parametru nu se schimbă după rezultate.

## Ipoteza și raționamentul
Un contract perpetuu nou listat pe Binance scade în primele două luni după
listare.
- **De ce:** listarea vine la vârful de atenție; oferta blocată se
  deblochează treptat; market-makerii își descarcă stocul. Echivalentul din
  acțiuni e subperformanța IPO-urilor pe termen lung (Ritter 1991).
- **Ce nu ar trebui să fie:** doar deriva generală negativă a altcoin-urilor.
  De aceea condiția 2 cere ca listările noi să bată un short pe monedele
  vechi, în aceleași ferestre.

## Date
- **Univers:** jumătatea A din `backtests/perp_univ/universe.json` (320 de
  contracte perpetue, inclusiv delistate, fără monedele văzute). Seiful nu se
  atinge.
- **Prețuri și funding:** klines 1h de pe contractele perpetue și funding real,
  din arhiva Binance, doar luni complete până la 2026-12-01.
- **Listarea** = prima bară 1h din arhivă.
  - Se exclud monedele cu prima bară înainte de 2020-03-01: acolo prima bară e
    începutul arhivei, nu listarea.

## Regula (C1)
- **Intrare:** short la deschiderea barei 1h de la listare + 7 zile.
  - Trade-ul se sare dacă bara lipsește (toleranță 2 zile).
- **Ieșire**, după primul eveniment:
  - deschiderea barei de la listare + 60 de zile;
  - **stop de urgență** la +100% față de intrare (ieșire la 2× intrarea, sau
    la deschidere dacă e gap);
  - **delistare** înainte de ziua 60: ieșire la ultimul close.
- **Fără ieșire în fereastră:** trade-ul nu intră dacă fereastra nu se
  termină înainte de 2026-12-01.
- **Lichiditate:** volumul mediu zilnic pe cele 7 zile dinaintea intrării
  trebuie să fie ≥ $2 mil.
- **Costuri:**
  - comision 0,05% pe parte;
  - slippage pe ambele execuții, pe benzile de lichiditate ale planului
    (0,02% / 0,05% / 0,10% / 0,20%);
  - funding real: shortul încasează funding-ul pozitiv și plătește
    funding-ul negativ.
- **Măsura:** randamentul net, ca fracție din notional, pe fiecare listare.
  Ponderile sunt egale.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu > 0.
   - CI 95% grupat pe luna listării, t cu G−1 grade de libertate, p
     bilateral.
   - Holm m=1 cu α=0,05 (în lot); se raportează și m=91 cumulat.
2. **Peste deriva generală:** diferența medie (listare nouă − short pe
   monedele vechi din jumătatea A, în aceeași fereastră) trebuie să fie > 0.
   - **Monede vechi** = listate cu ≥ 365 de zile înainte, cu aceleași reguli,
     pe bare zilnice; contează doar ferestrele cu ≥ 5 monede vechi.
3. **Robustețe pe ani:** randament mediu > 0 în ≥ 2/3 din anii cu ≥ 10
   listări.
4. **Coada:** media rămâne > 0 și după eliminarea celor mai bune 5% din
   trade-uri.

**Raportat fără vot:**
- componentele (brut, funding, costuri);
- câte trade-uri ies pe timp, pe stop sau prin delistare;
- win rate și mediana;
- p cu cluster pe zi.

**CÂȘTIGĂTOR nu înseamnă lane.** Urmează confirmarea în seif (lotul Z) și
decizia lui Mihai.

## MDE (`mde.json`, înainte de rulare)
σ e presupus dinainte: 0,50, cu varianta prudentă 0,70; efect de design 2.

| listări eligibile | luni G | MDE (σ 0,5) | MDE (σ 0,7) | MDE Holm cumulat (σ 0,7) |
|---:|---:|---:|---:|---:|
| 308 | 63 | 11,3% | 15,8% | 24,3% |

**Ce poate vedea testul:** doar un efect de minimum ~11–16% pe 53 de zile.
Literatura și practica sugerează efecte de această mărime la listări, dar
un efect mai mic ar rămâne nedetectat. Limita e declarată dinainte.
