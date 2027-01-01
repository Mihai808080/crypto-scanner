# Pre-înregistrare — lot regim P3 + P4 (2026-12-28)

**Aprobare:** Mihai, 28 dec. 2026: „testează P3 și P4 ca lot, contor 86 → 88”.

**Regula permanentă a lui Mihai, din aceeași zi:** întâi testele, inclusiv pe
istoric nevăzut când selecția e posibilă. Lane sau postare doar după decizia
pe rezultate.

**Sursa propunerilor:** `docs/briefs/propuneri-2026-12-28.md` (PR #62).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
rularea `run_lot.py`. `mde.py` numără doar câte setup-uri păstrează fiecare
filtru; nu citește niciun R. Niciun parametru nu se ajustează după rezultate.

**Contor cumulat: 86 → 88**, exact 2 variante.

## Date și eșantioane
- **Decisiv: istoric nevăzut 2020-01-01 → 2023-12-14** (`LOT6_START`).
  - DCA-1H înghețat; trade-urile sunt exact cele din P1, lotul lunar:
    n = 1.429, unul exclus la graniță.
  - Baza pe acest istoric e deja cunoscută din raportul lunar (+0,057R).
    Filtrele P3/P4 nu au fost aplicate niciodată aici.
- **Confirmare de semn: OOS lot 6**, 2024-07 → 2026-12 (n = 1.002).
  - E date văzute, deci contează doar semnul diferenței.
- **Aceleași costuri, aceeași regulă de funding și același motor ca lotul 6.**

## P3 — DCA-1H doar în direcția lățimii pieței
- **Lățimea** = cota din cele 12 monede cu închiderea daily peste EMA50
  (EMA cu seed SMA50).
  - Se folosește ultima bară daily **închisă** la `sig_ts`, deci fără
    lookahead.
  - O monedă votează doar dacă are bară în ultimele 3 zile și EMA definită.
- **Filtru:**
  - long păstrat dacă lățimea > 0,5;
  - short păstrat dacă lățimea < 0,5;
  - la exact 0,5 sau fără date, setup-ul e exclus.
- **Pragul 0,5** e fixat în propuneri, înainte de orice cifră. Universul de
  vot sunt chiar cele 12 monede DCA, nu cele 10 din laboratorul din 22 dec.
- **Date:** daily Binance spot, aceleași ca P2 din lotul lunar.

## P4 — DCA-1H doar când structura MSS 8h e în aceeași direcție
- **Bare 8h complete** (UTC 00/08/16), agregate din 1h.
- **Swing k = 3**, ca M1: un swing la bara i e confirmat la închiderea barei
  i+3.
- **MSS:** prima închidere 8h dincolo de ultimul swing high (+1) sau swing low
  (−1) neconsumat. Un swing e consumat de prima închidere dincolo de el, ca în
  `backtests/m1mm2`. Fără filtru EMA.
- **Starea la `sig_ts`** = direcția ultimului MSS 8h cunoscut, adică cu bara
  8h închisă ≤ `sig_ts`.
- **Filtru:** setup-ul e păstrat doar dacă starea e egală cu direcția lui;
  fără stare, e exclus.

## Statistică
- **Primar, pe istoricul nevăzut:** diferența de expectancy păstrate − excluse.
  - CI 95% cluster pe **lună calendaristică UTC** (`sig_ts`); un regim
    durează săptămâni, deci gruparea pe zi ar fi prea optimistă.
  - t cu G−1 grade de libertate, p bilateral.
- **Holm:** m=2 în lot și m=88 cumulat; ambele se raportează.
- **Câștigător doar dacă îndeplinește toate patru condițiile:**
  1. Holm m=2 respinge pe istoricul nevăzut;
  2. diferența > 0;
  3. R/lună al celor păstrate ≥ R/lună al bazei pe istoricul nevăzut, adică
     excluse au ΣR ≤ 0;
  4. diferența > 0 și pe OOS lot 6.
- **Descriptiv, fără vot:**
  - diferența cu cluster pe zi;
  - long și short separat;
  - pe ani;
  - R/lună pe ambele perioade.
- **Câștigătorul** nu devine lane automat. Se raportează, iar Mihai decide
  dacă intră pe hârtie (sizing 0).

## MDE (din `mde.json`, înainte de rulare; σ = 1,106R, antrenare lot 6)

| | Păstrate / excluse (nevăzut) | Păstrate OOS | MDE α=0,05 | MDE Holm lot (0,025) | MDE Holm cumulat (0,05/88) |
|---|---|---:|---:|---:|---:|
| P3 | 691 / 738 | 465 | 0,164R | **0,181R** | 0,251R |
| P4 | 758 / 671 | 521 | 0,164R | **0,181R** | 0,251R |

**Putere limitată, declarată dinainte:**
- MDE-ul în lot (0,18R) e peste ținta convenției (0,15R). Diferențele mai mici
  de ~0,18R nu pot fi dovedite.
- Dacă nu trece, un efect mic nu e exclus.
- Mihai a aprobat rularea cu această limită.
