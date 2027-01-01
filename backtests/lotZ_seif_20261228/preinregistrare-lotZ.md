# Pre-înregistrare — Lot Z: M1 pe SEIF + execuție limită pesimistă (2026-12-28)

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`. Datele seifului (jumătatea B, 293 de contracte perpetue) sunt
descărcate acum pentru prima dată.
- Nimeni nu le-a văzut.
- Nicio statistică nu s-a calculat pe ele înainte de acest commit.

**Abatere de la plan:** planul (#69) punea seiful la 3–4 ianuarie. Îl folosesc
acum pentru M1, pentru că M1 e prioritatea lui Mihai și a trecut pe lot (#71).
- Fiecare ipoteză se uită în seif **o singură dată**.
- Câștigătorii viitori își vor avea propria rulare pe seif.

**Contor:**
- Z1 e confirmare, deci nu crește contorul.
- **Z2 e o variantă nouă: 92 → 93.**

## Z1 — confirmarea M1 (exact regulile lotului A, cod neschimbat)
- **Motor:** `lotA_m1_20261228/lota.py`, cu aceleași costuri: comision,
  slippage pe benzi de lichiditate, funding real, lichiditate minimă $2 mil.
- **Univers:** `B_seif` din `perp_univ/universe.json`.
- **Null:** 200 de rulări cu direcție aleatorie (seed `seif-null-{s}-{sym}`).
- **CONFIRMAT** dacă toate patru sunt adevărate:
  1. R net mediu > 0, cu p < 0,05 (cluster pe lună, t). E un singur test de
     confirmare, deci fără Holm.
  2. Bate ≥ 95% din null.
  3. Pozitiv în ≥ 2/3 din anii cu ≥ 30 de trade-uri.
  4. > 0 fără cele mai bune 5% din trade-uri.

## Z2 — M1 cu execuție limită pesimistă (pe seif)
- **Ipoteza:** edge-ul nu depinde de presupunerea „umplut la atingere”.
- **Regula:** ordinul limită se umple doar dacă prețul trece de nivel cu
  **≥ 0,1%**:
  - long: low ≤ nivel × 0,999;
  - short: high ≥ nivel × 1,001.
  - Prețul de umplere rămâne nivelul.
- Restul e identic cu Z1.
- **CÂȘTIGĂTOR** dacă toate trei sunt adevărate:
  1. Holm m=1 cu medie > 0 (se raportează și Holm m=93 cumulat).
  2. Pozitiv în ≥ 2/3 din ani.
  3. > 0 fără cele mai bune 5%.
- **Null:** nu se rulează separat pentru Z2; null-ul lui Z1 descrie
  direcția.

## Descriptiv (fără vot)
- **Portofoliu plafonat:** maximum 20, respectiv 10 poziții simultane, primele
  venite; risc 1% pe trade; total, DD, luni negative.
- Long/short; componentele costului; pe ani.

## MDE
- Jumătatea A a avut 11.546 de trade-uri, iar seiful are o mărime
  comparabilă (293 de monede față de 317).
- Cu efectul de design măsurat în lotul A (~16) și σ=1,54, MDE-ul e
  **≈ 0,16R** (α=0,05, putere 80%).
- Efectul estimat pe A (0,19R) e la limita puterii. Dacă Z1 nu confirmă cu
  o medie pozitivă, dar p ≥ 0,05, raportul spune **„neconcludent”**, nu
  „respins”.
