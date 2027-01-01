# Pre-înregistrare — Lot AI: inversare după o zi extremă pe altcoin-uri (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn.** S-au calculat doar
numărul de evenimente și dispersia fără semn (`mde.json`). **Contor 134 → 136.**

## Ideea și raționamentul
- **Ipoteza:** după o zi extremă (pompă sau prăbușire), prețul se întoarce
  parțial în zilele următoare.
- **Raționamentul economic:** zilele extreme pe altcoin-uri sunt împinse de
  FOMO, de panică și de lichidări forțate. Când presiunea se termină, cei
  care dau lichiditate (market-makerii, cei care cumpără ieftin) sunt plătiți
  printr-o revenire.
- **Ce știm deja:** după orele mari, revenirea e de ~0,1–0,2% în 24h, sub cost
  (loturile J, L, V, W). Lotul acesta întreabă dacă după o **zi** extremă,
  ținută **3 zile**, revenirea e destul de mare încât să acopere costul.
- **Diferența față de lotul X:** X a testat efectul MAX cross-sectional
  săptămânal, cu ranguri. AI e un studiu de eveniment, pe direcția ambelor
  extreme.

## Definiții (jumătatea A, 1h Binance, până la 2026-12-01, fără BTC și ETH)
- **Randamentul zilei D** = închiderea ultimei bare 1h din D / închiderea
  ultimei bare din D−1 − 1. Ambele zile trebuie să aibă 24 de bare.
- **AI1 — fade la pompă:** r ≥ +10% → short.
- **AI2 — revenire după prăbușire:** r ≤ −10% → long.
- **Intrarea** e la open-ul primei bare din D+1 (00:00 UTC), cu ieșire fixă
  după 72h. Nu există stop.
- **Pauza:** aceeași monedă și direcție nu mai dau semnal până la ieșire.
- **Costuri și funding:** cele din `evkit`, adică comision 0,05% pe parte,
  slippage pe benzi și funding real. Lichiditatea minimă e de $10 mil.

## Relaxarea pragului (doar după numărul de evenimente, declarată)
Pragul inițial era ±20%. L-am relaxat doar după numărul de evenimente și
dispersia fără semn, fără nicio medie cu semn:

| prag | AI1 n (zile) | AI2 n (zile) | MDE lot AI1 / AI2 (ICC 0,2) |
|---|---|---|---|
| ±20% | 1.488 (842) | 853 (304) | 2,5% / 4,1% |
| ±15% | 2.803 (1.165) | 2.018 (549) | 1,6% / 2,1% |
| **±10% (ales)** | **6.225 (1.586)** | **6.035 (1.004)** | **1,0% / 1,0%** |

## Puterea, la ±10%
| | n | zile G | σ 72h | MDE lot m=2 | MDE cumulat m=136 | cost |
|---|---:|---:|---:|---:|---:|---:|
| AI1 | 6.225 | 1.586 | 19,9% | 0,98% | 1,40% | 0,26% |
| AI2 | 6.035 | 1.004 | 18,3% | 1,03% | 1,47% | 0,26% |

**Puterea e la limită:** testul vede doar o revenire de ≥ ~1% în 3 zile. Un
efect mai mic nu poate fi distins de zgomot.

## Criteriile
Aceleași patru, toate obligatorii:
1. Holm m=2 cu media > 0 (se raportează și Holm cumulat, cu m=136);
2. bate ≥ 95% din null-ul cu direcție aleatorie;
3. > 0 în ≥ 2/3 din ani;
4. > 0 fără top 5%.

Un câștigător se confirmă o singură dată pe seiful B. Semnul opus nu se adoptă
după rezultat.

**Descriptiv (fără vot):**
- brutul;
- randamentul față de BTC pe aceeași fereastră (scoate mișcarea pieței);
- doar zilele de ≥ ±20%;
- doar monedele lichide (≥ $50 mil).

## Lotul AJ (maxim/minim pe 365 de zile) — SĂRIT, fără putere
Folderul `backtests/lotAJ_maxim365_20261229/` conține doar numărarea
(`mde.json`). Nu s-a calculat niciun randament cu semn.
- **AJ1 (long la maxim pe 365 de zile, 7 zile):** 293 de evenimente, MDE de
  5,2% pe săptămână, deci testul nu are putere.
  - Cu fereastră de 180 de zile, MDE e 3,0%; cu 90 de zile, 2,35%.
  - La 90 de zile ideea devine breakout, iar breakout-ul a fost deja testat
    (loturile H și AC).
- **AJ2 (short la minim pe 365 de zile):** 902 evenimente, MDE de ~2% pe
  săptămână.
  - E aproape cât deriva generală în jos a altcoin-urilor (~1% pe săptămână).
  - Un rezultat pozitiv ar fi confundat cu „doar short câștigă”, care e deja
    cunoscut.
  - Un design curățat de derivă ar avea și mai puțină putere.
- **Contorul nu crește pentru AJ.**
