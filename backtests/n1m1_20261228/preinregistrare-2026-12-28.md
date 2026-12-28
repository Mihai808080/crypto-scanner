# Pre-înregistrare — N1: M1 filtrat cu lățimea pieței (2026-12-28)

**Aprobări:**
- Mihai, 28 dec. 2026: N1 = aceleași filtre de direcție aplicate pe M1, o
  variantă, test decisiv pe date nevăzute.
- Mihai, aceeași zi: varianta B, adică eșantion mărit cu monedele din
  universul de 38 nevăzute pentru M1, breadth tot pe cele 12. Testul rulează
  doar dacă MDE-ul iese aproape de 0,15–0,2R.

**Contor cumulat: 88 → 89** (o variantă), pentru că rulează: MDE = 0,187R.

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
rularea `run_lot.py`.
- `mde.py` și `mde_b.py` numără doar trade-urile păstrate și excluse; nu
  citesc niciun R al filtrului.
- σ e luat din perioada de confirmare, deja văzută; nu e statistica testată.
- Niciun parametru nu se ajustează după rezultate.

## Regula
- **M1 neschimbat** (`backtests/m1mm2/backtest_m1_mm_m2.py`, `VARIANTS["M1"]`):
  - MSS 8h cu swing 3 și filtru EMA200;
  - intrări la 0,382 / 0,5 / 0,618, cu ponderi 30/30/40;
  - stop la bază ∓ 0,3 ATR, țintă la extensia 1, ieșire pe timp la 100 de
    bare;
  - cost 0,07% pe parte, fără funding.
- **Filtrul de lățime e identic cu P3** (`backtests/regime20261228/`):
  - cota din cele 12 monede DCA cu închiderea daily peste EMA50 (seed SMA50);
  - se folosește ultima bară daily închisă la `known_ts` = `signal_ts` + 8h,
    adică la închiderea barei de semnal; fără lookahead;
  - long păstrat dacă lățimea > 0,5, short păstrat dacă < 0,5; la exact 0,5
    sau fără date, trade-ul e exclus.
- **Filtrul MSS 8h din P4 nu se aplică:** pentru M1 e tautologic, fiindcă M1
  intră chiar pe MSS-ul 8h.

## Eșantioane
- **Decisiv** (n = 2.870; 2.165 păstrate / 705 excluse):
  - cele 12 monede, semnal și ieșire în 2020-01-01 → 2023-12-14
    (n = 750; 4 trade-uri peste graniță excluse);
  - plus cele **32 de monede** din universul DCA1HX care nu au fost în grila
    MSS din laboratorul din 23 dec., 2020-01-01 → 2026-12-24 (n = 2.120).
  - Cele 32 de monede: AAVE, ASTER, BCH, DASH, ENA, FET, FIL, GRAM, HBAR, ICP,
    INIT, JST, MARSCOIN, MMT, NIGHT, ONDO, PENGU, PUMP, QNT, RENDER, SKY,
    STRK, TAO, TRUMP, TRX, UNI, WLD, WLFI, XLM, XPL, ZEC, ZRO. Toate au date
    1h pe Binance spot (prima bară e în `mde_b.json`).
  - Excluse ca văzute: BTC, ETH, SOL, XRP, DOGE, BNB, ADA, LINK, AVAX, SUI,
    LTC, DOT, NEAR, APT, ARB, OP, INJ, TIA, WIF, PEPE.
- **Limită declarată:**
  - Parametrii M1 au fost aleși pe 2020–2024, pe 20 de monede, cu tot cu cele
    12. Pentru cele 12 monede, baza M1 din 2020–2023 e deci în eșantionul de
    selecție.
  - Filtrul de lățime nu a fost aplicat niciodată pe M1.
  - Cele 32 de monede sunt complet nevăzute pentru M1.
- **Confirmare de semn:** cele 12 monede, 2024–2026 (n = 663; date văzute
  pentru M1).

## Statistică
- **Primar:** diferența de R mediu păstrate − excluse, pe eșantionul decisiv.
  - CI 95% cluster pe lună calendaristică UTC (`known_ts`).
  - t cu G−1 grade de libertate, p bilateral.
- **Holm:** m=1 în lot (α = 0,05) și m=89 cumulat; ambele se raportează.
- **Câștigător doar dacă îndeplinește toate patru condițiile:**
  1. Holm m=1 respinge (p < 0,05);
  2. diferența > 0;
  3. excluse au ΣR ≤ 0 pe eșantionul decisiv, deci filtrul nu taie profit;
  4. diferența > 0 și pe confirmare.
- **Descriptiv, fără vot:**
  - separat, pe cele 12 monede 2020–2023 și pe cele 32 de monede;
  - long și short; pe ani; pe monede;
  - cu cluster pe zi.
- **Câștigătorul nu devine lane automat.** Decizia e a lui Mihai.

## MDE (`mde_b.json`, înainte de rulare)
| | n decisiv | păstrate / excluse | σ R (confirmare) | MDE α=0,05 (Holm lot m=1) | MDE Holm cumulat (0,05/89) |
|---|---:|---|---:|---:|---:|
| N1 | 2.870 | 2.165 / 705 | 1,540 | **0,187R** | 0,286R |

**Comparație:** pe cele 12 monede singure, MDE-ul era 0,409R (`mde.json`),
motiv pentru care Mihai a ales eșantionul mărit.
