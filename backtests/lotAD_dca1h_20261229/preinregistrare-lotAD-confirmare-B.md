# Addendum — Lot AD: confirmare pe seiful B + sensibilități (2026-12-29)

**Scris și publicat după rezultatul pe jumătatea A și înainte de orice rulare
pe seif.** Contorul nu crește: confirmarea și sensibilitățile nu sunt
variante noi.

## Rezultatul pe A (publicat în `results_lotAD_A.json`)
| | n | net | p | null | ani + | fără top 5% | verdict |
|---|---:|---:|---:|---|---|---:|---|
| AD1 DCA-1H | 14.526 | +0,100R | < 0,00001 | 100% | 7/7 | −0,017R | **pică la coadă** |
| AD2 DW3 | 14.524 | +0,127R | < 0,00001 | 100% | 7/7 | +0,001R | **CÂȘTIGĂTOR pe lot** |

Ambele trec și Holm cumulat m=125.

## Confirmarea pe seif (votează doar pentru DW3)
- `run_lot.py B 125`, o singură dată, cu codul și parametrii de pe A,
  neschimbați. Seiful: 293 de perpetue, aceleași reguli de lichiditate.
- **DW3 e CONFIRMAT** dacă pe B trec aceleași patru criterii: Holm cu medie
  > 0, bate ≥ 95% din null, > 0 în ≥ 2/3 din ani, > 0 fără top 5%.
  - Dacă media e > 0, dar unul din criterii pică, verdictul e
    „neconfirmat”.
- DCA-1H se raportează pe B fără vot (a picat deja pe A).

## Sensibilități fără vot (pe A și pe B, pentru ambele variante)
Definite acum, înainte de seif. Motorul rămâne neschimbat pe disc; funcțiile
se înlocuiesc doar în memorie, prin `AD_SENS`:
1. **`fill` — umplere pesimistă:** ordinul limită se umple doar dacă prețul
   trece de nivel cu ≥ 0,1% (ca Z2 la M1). Prețul de umplere rămâne nivelul.
2. **`bar` — aceeași bară:** dacă o bară atinge și TP-ul, și stopul, cu
   umpleri deja făcute, se ia **stopul**. Motorul ia TP-ul.
3. **`both`:** amândouă deodată.

Fiecare se raportează ca medie netă, CI și p. Ele nu schimbă verdictul, dar
arată dacă rezultatul depinde de presupunerile optimiste ale motorului.
