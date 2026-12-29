# Pre-înregistrare — Lot A: testul formal M1 simplu (2026-12-28)

**Aprobare:** Mihai, 28 dec. 2026, prioritatea mandatului extins.
Planul e în `docs/briefs/plan-cercetare-2026-12-28.md` (PR #69).

**Contor cumulat: 89 → 90** (o variantă, A1).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` doar numără trade-urile.
- Niciun parametru nu se schimbă după rezultate.

## Ipoteza
M1 are R net mediu > 0 pe monede pe care nu le-a văzut nimeni în program, cu
costuri reale.
- **Raționament:** continuarea mișcării după o schimbare de structură pe 8h,
  intrată pe retragere (time-series momentum).
- **Indiciul de plecare:** în N1, M1 de bază a dat +0,27R pe 32 de monede
  nevăzute, descriptiv, fără funding.

## Date și univers
- **Univers:** `backtests/perp_univ/universe.json`, jumătatea A, **320 de
  contracte perpetue crypto Binance USDT-M**, inclusiv cele delistate.
  - Scoase: TradFi, stablecoin-uri, indici și **toate monedele deja văzute**
    (12 de bază, grila MSS din 23 dec., DCA1HX de 38).
  - Seiful (293 de monede) nu se atinge.
- **Prețuri:** klines 1h de pe contractele perpetue (`data.binance.vision`),
  agregate pe 8h prin `to_8h`, doar barele complete. Perioada merge de la
  listare până la 2026-12-01; un trade intră doar dacă iese înainte de
  2026-12-01.
- **Funding real:** arhiva lunară Binance. Fiecare decontare cu ts în
  (bara de umplere, bara de ieșire] se aplică pe greutatea umplută, cu
  semnul direcției.

## Regula, neschimbată
Motorul e `backtests/m1mm2/backtest_m1_mm_m2.py`, `run_symbol` cu
`VARIANTS["M1"]`, importat identic:
- swing k=3; filtru EMA200 pe 8h;
- intrări limită la 0,382 / 0,5 / 0,618 (30/30/40);
- stop la bază ∓ 0,3 ATR14; țintă la extensia 1,0;
- ieșire pe timp la 100 de bare; ordinele expiră după 30 de bare;
- o singură poziție pe monedă.

## Costuri (`lota.py`)
- **Comision:** 0,05% pe parte, pe intrare și pe ieșire.
- **Slippage, doar la ieșirile pe piață** (stop, stop în gap, ieșire pe
  timp). Depinde de volumul median zilnic pe cele 30 de zile dinaintea
  semnalului:
  - ≥ $200 mil: 0,02%;
  - ≥ $50 mil: 0,05%;
  - ≥ $10 mil: 0,10%;
  - sub atât: 0,20%.
- **Excluderi:** trade-urile cu volum median sub $2 mil pe zi, sau cu mai
  puțin de 10 zile de istoric.
- **R net** = R brut − comision − slippage + funding, totul în unități de
  risc |intrare medie − stop|.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** R net mediu > 0.
   - CI 95% grupat pe luna semnalului (UTC), t cu G−1 grade de libertate,
     p bilateral.
   - Holm m=1 cu α=0,05 (în lot); se raportează și m=90 cumulat.
2. **Control null:** 200 de rulări cu același motor, pe aceleași bare de
   semnal (după filtrul EMA).
   - Direcția e aleasă aleator 50/50, iar geometria se recalculează pentru
     direcția aleasă.
   - Costuri identice; seed `null-{s}-{simbol}`.
   - M1 trebuie să depășească **≥ 95%** din mediile null.
3. **Robustețe pe ani:** R net mediu > 0 în ≥ 2/3 din anii calendaristici
   cu ≥ 30 de trade-uri.
4. **Coada:** R net mediu > 0 și după eliminarea celor mai bune 5% din
   trade-uri.

**Raportat fără vot:**
- long și short separat;
- win rate, PF;
- componentele costului;
- stres cu comision și slippage dublate;
- clustere pe zi și pe monedă;
- pe benzi de lichiditate;
- cota monedelor pozitive (cele cu ≥ 20 de trade-uri);
- portofoliul la 0,5% risc pe trade: luni negative, cea mai proastă lună,
  DD simplu, maximul de poziții simultane.

**CÂȘTIGĂTOR nu înseamnă lane.** Urmează confirmarea în seif (lotul Z) și
decizia lui Mihai.

## MDE (`mde.json`, înainte de rulare)
σ = 1,540R, din confirmarea N1.

| | monede cu trade-uri | n trade-uri | luni G | MDE naiv | MDE cu efect de design 3 (α=0,05) | MDE Holm cumulat m=90 |
|---|---:|---:|---:|---:|---:|---:|
| A1 | 317 din 320 | 11.546 | 81 | 0,040R | **0,070R** | 0,107R |

Puterea e suficientă: ținta convenției e 0,15R.
