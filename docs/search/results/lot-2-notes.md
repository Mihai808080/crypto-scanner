## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* ambele variante MSS sunt **negative chiar înainte de costuri** (brut ≈ −0,02R/trade); costurile (fees ≈ −0,055R, slippage ≈ −0,022R) adâncesc pierderea la −0,098R net. Nu e un efect de cost: semnalul însuși nu are avantaj brut pe aceste date.
- *Fapt:* toate cele 4 fold-uri OOS sunt negative pentru ambele variante, iar per simbol niciunul nu e pozitiv (cel mai bun: DOT 0,00R la MSS1, ARB 0,00R la MSS2). Zona mai adâncă (MSS2, 0,68–0,70) nu îmbunătățește nimic față de 50% (MSS1): expectancy identică (−0,098R), mai puține trade-uri.
- *Fapt:* ieșirile sunt dominate de stop (MSS1: 2046 STOP vs 1709 TP) — după MSS, prețul revine sub minimul retragerii mai des decât ajunge la maximul piciorului. Win-rate ~45% cu TP la ~1–1,5R tipic nu acoperă pierderile.
- *Presupunere (de verificat, nu concluzie):* MSS-ul pe 15m după retragere prinde mai degrabă continuarea corecției decât reversarea — structura mică se schimbă des în zgomot. O variantă cu MSS pe 1h sau cu confirmare de deplasare ar fi o ipoteză nouă (contor +1), nu o reparație a acesteia.

**Recomandare (decide Mihai):** familia MSS+retragere pe 15m se închide cu dovadă negativă tare (n≈3900/3000, CI integral sub zero). Nu intră în lane-ul forward. Dacă se mai încearcă ceva din familia SMC, doar ca ipoteză nouă pre-înregistrată, cu mecanism diferit declarat.
