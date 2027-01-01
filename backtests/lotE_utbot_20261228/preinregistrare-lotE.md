# Pre-înregistrare — Lot E: UT Bot pe daily (2026-12-28)

**De unde vine ideea:** Mihai, 28 dec. 2026, ca idee opțională dintr-un video
UT Bot (AlgoTrade Pro). E inclusă în planul de cercetare (PR #69) doar în
versiunea simplă și doar pe daily.

**Contor cumulat: 91 → 92** (o variantă, E1).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` doar numără trade-urile.
- Niciun parametru nu se schimbă după rezultate.

## Ipoteza și raționamentul
Pe daily, un trailing stop pe ATR prinde trendurile lungi din crypto, iar
câștigurile depășesc costurile.
- În video, varianta daily era singura solidă: PF 1,50 pe 231 de trade-uri.
- Pe intraday, PF-ul era 1,06–1,19, adică zero după costuri. Aceeași
  familie e deja respinsă la noi: Supertrend, Donchian/PB6.
- **Filtrele ADX, volum și distanță între semnale nu se testează:** sunt
  adăugiri alese după rezultate.

## Date
- **Univers:** jumătatea A (320 de contracte perpetue nevăzute), cu seiful
  neatins.
- **Bare:** daily UTC construite din klines 1h; contează doar zilele cu ≥ 20
  de ore.
- **Perioada:** până la 2026-12-01.

## Regula (E1), din formula publică „UT Bot Alerts”
- **Linia UT:** ATR Wilder pe 14 zile; nLoss = 2 × ATR; sursa e close-ul.
  - Dacă close-ul și close-ul anterior sunt peste linia veche: linia nouă e
    max(linia veche, close − nLoss).
  - Dacă amândouă sunt sub ea: linia nouă e min(linia veche, close + nLoss).
  - Altfel, linia se resetează la close ∓ nLoss.
- **Semnal la închiderea zilei:**
  - long când close-ul trece peste linie și e peste EMA200 daily;
  - short când trece sub linie și e sub EMA200.
- **Intrare:** la deschiderea zilei următoare. O singură poziție pe monedă.
- **Stop:** intrarea ∓ 2 × ATR, adică riscul de 1R.
- **Ieșiri:**
  - **jumătate din poziție la +1R;**
  - restul iese la semnalul opus (close-ul trece înapoi linia UT), la
    deschiderea zilei următoare;
  - stopul inițial rămâne valabil pentru întreaga poziție.
- **Reintrare:** se poate intra invers la aceeași deschidere, dacă semnalul
  opus trece filtrul EMA200.
- **Lichiditate:** volumul mediu zilnic pe 30 de zile trebuie să fie ≥ $2 mil.
- **Costuri:**
  - comision 0,05% pe parte;
  - slippage pe intrare și pe ieșire, după benzile de lichiditate ale
    planului;
  - funding real pe toată durata trade-ului.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** R net mediu > 0.
   - CI 95% grupat pe luna semnalului, t cu G−1 grade de libertate, p
     bilateral.
   - Holm m=1 (în lot); se raportează și m=92 cumulat.
2. **Control null:** 200 de rulări cu direcție aleatorie, pe aceleași zile
   de semnal care au trecut filtrul EMA, cu costuri identice. E1 trebuie să
   depășească **≥ 95%** din mediile null.
3. **Robustețe pe ani:** R net mediu > 0 în ≥ 2/3 din anii cu ≥ 30 de
   trade-uri.
4. **Coada:** R net mediu > 0 și fără cele mai bune 5% din trade-uri.

**Raportat fără vot:**
- long și short separat;
- PF, win rate, componentele costului;
- stres cu costuri dublate;
- motivele ieșirilor;
- cota trade-urilor în care s-a luat jumătatea la +1R.

## MDE (`mde.json`, înainte de rulare)
σ R = 1,6, presupus dinainte.

| n trade-uri | monede | luni G | MDE cu efect de design 3 (α=0,05) | MDE Holm cumulat |
|---:|---:|---:|---:|---:|
| 3.960 | 288 | 76 | **0,123R** | 0,189R |

Puterea e sub ținta de 0,15R, deci suficientă.
