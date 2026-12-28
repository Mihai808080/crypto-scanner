# Pre-înregistrare — lot lunar P1 + P2 (2026-12-28)

**Aprobare:** Mihai, 28 dec. 2026: „rulează P1 și P2 pe istoricul nevăzut, ca
prim lot, contorul 84 → 86”.

**Context:** propunerile sunt în `docs/briefs/propuneri-2026-12-28.md` (PR #62).
Testul-sursă e `backtests/calendar20261228/` (V2: n=201, +0,445R pe OOS lot 6).

**Momentul scrierii:** fișierul e scris și publicat (commit + push) **înainte**
de rularea `run_lot.py`.
- MDE-ul din `mde.json` e calculat înainte de orice R sau randament legat de
  lună: `mde.py` nu calculează niciunul.
- Niciun parametru nu se ajustează după rezultate.

**Contor cumulat: 84 → 86**, exact 2 variante.

## Perioade
- **Fereastra lot 6 (văzută):** începe la `LOT6_START` = 2023-12-14 00:00 UTC (1702512000000),
  valoarea exactă e în `mde.json`.
- **Istoric nevăzut:** totul înainte de `LOT6_START`.
  - Nicio variantă DCA nu a fost rulată vreodată pe această perioadă.
  - Ipoteza lunii nu a fost testată niciodată aici.

## P1 — V2 identic pe istoric nevăzut
- **Regulă:** DCA-1H înghețat (`H.BY_ID_LOT6["DCA-1H"]`), cu același motor,
  aceleași costuri și aceeași regulă de funding ca lotul 6:
  - funding real MEXC unde există;
  - altfel, estimarea declarată din `pb3.sim.funding_r`, adică mediana
    istoricului MEXC.
  - Practic, toată perioada P1 folosește estimarea, fiindcă MEXC are istoric
    doar de la 2025-07.
- **Filtrul V2** e importat direct din `backtest_calendar.py`, fără nicio
  modificare: ±3 zile de lună plină pentru long, de lună nouă pentru short,
  pe `sig_ts`, UTC.
- **Monede și interval:**
  - aceleași 12 monede, pe date 1h și context 4h;
  - evaluare de la max(2020-01-01, prima bară 1h + 800, prima bară 4h + 800);
  - sfârșit la `LOT6_START` (semnalele de după nu se evaluează).
  - Monedele listate mai târziu (de exemplu ARB) intră de la data lor;
    perioadele de start pe monedă sunt în `mde.json`.
- **Excluderi:** trade-urile cu ieșire după `LOT6_START` sau încheiate la
  capătul datelor (`period_end`) se exclud. Numărul lor se raportează.
- **Statistica primară:** diferența de expectancy V2 − complement (trade-urile
  P1 din afara ferestrei).
  - CI 95% cluster pe **ciclu lunar**, cu aceeași cheie de ciclu ca
    `diag_v2.py`.
  - t cu G−1 grade de libertate, p bilateral.
- **P1 trece dacă:**
  - Holm m=2 o respinge;
  - diferența > 0;
  - media V2 > 0.
- **Descriptiv, fără vot:**
  - baza DCA-1H pe istoricul nevăzut, cu CI cluster pe zi; e o replicare
    informativă a lotului 6, nu o variantă;
  - CI pe zi;
  - V2 separat pe long și short, pe ani și pe monede;
  - placebo cu faza decalată (ca `diag_v2.py`).
- **MDE:** σ = 1,106R (antrenare lot 6), n așteptat din rata lotului 6
  (1002 / 12 / 28,81 luni pe lună-monedă), 20% în V2.
  - Diferența detectabilă e calculată la α=0,05, la Holm în lot (0,05/2) și
    la Holm cumulat (0,05/86).
  - Valorile sunt în `mde.json` și în tabelul de mai jos.

## P2 — luna testată direct pe preț, fără DCA
- **Pentru fiecare ciclu**, cu luna nouă N și luna plină F = N + 29,530588853/2
  zile (aceeași formulă medie):
  - r(t) = media pe monede a ln(open[d+7z] / open[d]), cu d = prima zi UTC
    care începe la sau după t;
  - **D = r(F) − r(N).**
  - Direcția din videoclip (plină = minim, nouă = maxim) prezice D > 0.
- **Coș:** cele 12 monede, daily Binance (sau MEXC, prin același loader).
  - În fiecare ciclu intră monedele care au toate cele 4 prețuri.
  - Coșul crește în timp: 2 monede în 2017, aproape 12 în 2023.
- **Perioada primară:** cicluri cu N ≥ 2017-08-17 și F + 8 zile < `LOT6_START`.
- **Statistica primară:** test t pe D, pe un eșantion, bilateral, df = n−1.
  Ferestrele nu se suprapun.
- **P2 trece dacă:** Holm m=2 o respinge și media D > 0.
- **Descriptiv, fără vot:**
  - r(F) și r(N) separat, cota de cicluri cu D > 0, pe ani;
  - perioada secundară 2024–2026, care e văzută;
  - placebo cu decalaje de 4–25 de zile.
- **MDE:**
  - σ_D = √2 · σ al randamentului de 7 zile **necondiționat** al coșului
    (toate ferestrele de 7 zile fără suprapunere, 7 decalaje), pe perioada
    primară;
  - n = numărul de cicluri.
  - Valorile sunt în `mde.json` și în tabelul de mai jos.

## Holm și verdict
- p-uri: P1 (diferența primară) și P2 (media D).
- Holm m=2 în lot și Holm m=86 cumulat; ambele se raportează.
- Verdictul de lot folosește Holm m=2, după convenția loturilor.
- Cumulatul se raportează ca sensibilitate.

**Interpretare declarată dinainte:**
- **P1 trece:** V2 se replică în timp. P6 (luna ca sizing) devine eligibil,
  doar la decizia lui Mihai.
- **P1 trece, P2 nu:** efectul ține de interacțiunea lunii cu setup-ul MSS,
  nu de „luna mișcă prețul”.
- **P1 nu trece:** V2 nu se replică. Recomandarea va fi oprirea DCA1HM;
  decizia e a lui Mihai.
- **Semnificativ, dar cu semn opus:** se raportează ca atare; nu e câștigător.

Câștigătorul devine doar lane pe hârtie, sizing 0, la decizia lui Mihai.
Niciun merge fără Mihai.

## MDE (completat din `mde.json`, înainte de rulare)
| | n așteptat | MDE α=0,05 | MDE Holm în lot (0,025) | MDE Holm cumulat (0,05/86) |
|---|---|---|---|---|
| P1 diferență V2 − complement | ~1.377 trade-uri, V2 ~275 | 0,209R | **0,230R** | 0,319R |
| P1 media V2 (descriptiv) | ~275 | 0,187R | — | — |
| P2 media D pe ciclu | 78 cicluri (σ_D 0,173) | 0,055 | **0,060** (≈6% pe ciclu) | 0,084 |

**Putere:**
- **P1** detectează în lot o diferență de 0,23R. În 2024–2026 diferența a fost
  0,40R, deci P1 are putere suficientă pentru un efect de mărimea celui văzut.
- **P2** detectează doar efecte mari, de ~6% pe ciclu, în coș. Dacă nu trece,
  un efect mic nu e exclus.

**Monede:**
- Start de evaluare P1: 2020-01-01 pentru BTC, ETH, DOGE, XRP, ADA, LINK și LTC;
  SOL 2020-12-22, DOT 2020-12-30, AVAX 2021-02-02, NEAR 2021-02-24,
  ARB 2023-08-03.
- Sursa datelor e Binance spot; ARB are completare MEXC înainte de listare.
