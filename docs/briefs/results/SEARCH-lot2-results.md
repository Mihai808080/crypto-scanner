# SEARCH lotul 2 — MSS după retragere (video 100XClub + rafinarea lui Mihai) — rezultate

**Data:** 14 decembrie 2026 · **Contor variante:** 62 → 64 · **Raport complet:** `docs/search/results/lot-2.md`

## Verdict pe scurt

**Ambele variante sunt RESPINSE, cu dovadă negativă tare** (intervalul de încredere integral sub zero):

| variantă | n OOS | expectancy net | CI95 | brut | verdict |
|---|---|---|---|---|---|
| MSS1 — retragere 50% (video) | 3914 | −0,098R | [−0,158; −0,038] | −0,021R | RESPINS |
| MSS2 — zona Fibonacci 0,68–0,70 (Mihai) | 3012 | −0,098R | [−0,160; −0,035] | −0,022R | RESPINS |

## Ce s-a testat

- **MSS1 (video):** picior 4h (pivot low → pivot high confirmat, ≥1×ATR) → retragere 15m până la 50% din picior → market structure shift pe 15m (close peste ultimul swing high confirmat format după minimul retragerii) → long la open-ul următor; stop sub minimul retragerii −0,1×ATR15; țintă = maximul piciorului 4h; oglindă pentru short.
- **MSS2 (Mihai):** identic, dar zona de retragere e 0,68–0,70 Fibonacci (atingere la 0,68).
- Registru înghețat înainte de cifre (commit-uri: registru → MDE → OOS); MDE: ambele bine alimentate (proiecții 7,76× și 6,26× peste necesar), cost_R median 0,067.

## De ce pierde

- **Brut negativ** (−0,02R): semnalul nu are avantaj nici înainte de comisioane; costurile (−0,077R) doar adâncesc.
- Toate cele 4 fold-uri OOS negative; per simbol, niciunul pozitiv.
- Ieșiri: stopurile domină (MSS1: 2046 STOP vs 1709 TP) — după MSS, prețul revine sub minimul retragerii mai des decât atinge maximul piciorului.
- Zona mai adâncă a lui Mihai (0,68–0,70) nu schimbă nimic: expectancy identică, mai puține trade-uri.

## Consecință

Familia MSS+retragere pe 15m se închide. Nicio intrare în lane-ul forward. Orice variantă nouă din familia SMC (alt timeframe de MSS, confirmare de deplasare) ar fi o ipoteză nouă pre-înregistrată, cu contorul +1 — decizia lui Mihai.

Verificare independentă: expectancy recalculată din jurnalele de semnale (`docs/search/results/signals/MSS1.csv.gz`, `MSS2.csv.gz`) reproduce −0,098R pentru ambele.
