# SEARCH lotul 5 — intrare limit la 0,786 după MSS (designul lui Mihai) — rezultate

**Data:** 14 decembrie 2026 · **Contor variante:** 66 → 69 · **Raport complet:** `docs/search/results/lot-5.md`

## Verdict pe scurt

**Intrarea la 0,786 nu salvează strategia — pe 15m e chiar mai rea decât intrarea la MSS.** Variantele pe 1h și 4h n-au produs destule trade-uri pentru un verdict (sub-powered anticipat, OOS neconsumat).

| variantă | n OOS | expectancy net | CI95 | brut | win | verdict |
|---|---|---|---|---|---|---|
| MSS-L15 (15m, limit 0,786) | 1602 | −0,123R | [−0,245; −0,002] | −0,034R | 20,4% | RESPINS |
| MSS-L1H (1h, limit 0,786) | — | proiecție 612 vs 1141 necesare | — | — | — | SUB-POWERED ANTICIPAT |
| MSS-L4H (4h, limit 0,786) | — | 0 trade-uri în antrenare | — | — | — | SUB-POWERED ANTICIPAT |

## Design testat (al lui Mihai)

Armare la 0,786 → MSS declanșează setup-ul → intrare limit doar când prețul se întoarce la 0,786 → stop dincolo de originea piciorului → țintă extremul piciorului → fără expirare, fără time-stop (timpul nu contează, contează zona). Costuri maker.

## De ce pierde

- **Selecție adversă:** 946 de semnale nu s-au umplut niciodată; cele umplute sunt cele în care prețul cade înapoi prin zonă — adică MSS-ul eșuează. Limitul cumpără eșecul confirmării.
- **Geometrie:** ținta la ~3,7R se atinge rar (324 TP vs 1275 STOP); win-rate 20,4% nu acoperă pierderile de −1R.
- Brut −0,034R: nici prețul mai bun nu creează avantaj.

## Consecință

Nicio intrare în lane-ul forward. Următorul pas propus de Mihai: scara DCA (intrări la 0,5 / 0,618 / 0,786) — lot nou, pre-înregistrat, după confirmarea designului (imagine trimisă lui Mihai la 14 decembrie 2026).

Verificare independentă: expectancy recalculată din jurnalul de semnale reproduce −0,123R.
