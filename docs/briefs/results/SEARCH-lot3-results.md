# SEARCH lotul 3 — MSS pe 1h (decizia lui Mihai) — rezultate

**Data:** 14 decembrie 2026 · **Contor variante:** 64 → 65 · **Raport complet:** `docs/search/results/lot-3.md`

## Verdict pe scurt

**MSS3 e RESPINS, dar e cel mai puțin rău din familie:** triggerul pe 1h a înjumătățit pierderea față de 15m și a dus brutul de la negativ la zero — însă zero brut înseamnă fără avantaj, iar costurile fac restul.

| variantă | n OOS | expectancy net | CI95 | brut | win | verdict |
|---|---|---|---|---|---|---|
| MSS3 — zona 0,68–0,70, MSS 1h | 1434 | −0,051R | [−0,109; +0,007] | +0,001R | 59,1% | RESPINS |
| (comparație) MSS2 — zona 0,68–0,70, MSS 15m | 3012 | −0,098R | [−0,160; −0,035] | −0,022R | 44,9% | RESPINS |

## Ce s-a schimbat față de MSS2

Doar timeframe-ul de trigger/entry: 1h în loc de 15m (aceeași zonă 0,68–0,70, același picior 4h, stop structural, țintă = extremul piciorului, time-stop 72 de bare 1h). MDE: proiecție 5,12× peste necesar, cost_R median 0,039.

## De ce pierde (mai puțin)

- Brut ≈ 0: semnalul nu mai e negativ înainte de costuri, dar nici pozitiv.
- Costuri −0,052R/trade (fees −0,037, slippage −0,015) → net −0,051R.
- Fold-uri instabile: unul pozitiv (+0,101R), trei negative.

## Consecință

Nicio intrare în lane-ul forward. O variantă cu MSS pe 4h ar fi ipoteza 66 — posibilă, dar cu brut zero la 1h, șansele sunt mici și eșantionul ar fi mult mai subțire. Decizia lui Mihai.

Verificare independentă: expectancy recalculată din jurnalul de semnale reproduce −0,051R.
