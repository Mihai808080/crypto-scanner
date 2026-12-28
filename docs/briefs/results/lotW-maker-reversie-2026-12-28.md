# Lot W — furnizare de lichiditate după șocuri, cu ordin limită (2026-12-28)

**Contor 113 → 114.** Test primar pe **seiful B**.

**Pre-înregistrare:** `backtests/lotW_maker_rev_20261228/preinregistrare-lotW.md`,
publicată în commit `bb530f3`, înainte de rulare.
- Rezultatele brute sunt în `results_lotW_B.json`.

## Verdict: RESPINS

| semnale | umplute | brut | cost | net | CI net (G=2.331 zile) | p | bate null-ul | ani + | fără top 5% |
|---:|---:|---:|---:|---:|---|---:|---|---|---:|
| 52.205 | 33.383 (64%) | +0,08% (p=0,57) | 0,15% | **−0,07%** | [−0,35%; +0,21%] | 0,61 | da (100%) | 1/7 | −1,08% |

- **Costul a scăzut de la ~0,27% la 0,15%, dar brutul a scăzut și el:** de la
  ~0,15–0,2% (intrare la piață, loturile J și V) la +0,08%.
- **Selecție adversă:** ordinul limită se umple exact când prețul continuă
  împotrivă (64% din semnale). Revenirile rapide, cele care ar fi câștigat, nu
  ajung la ordin și rămân neumplute.
- **Pe direcții:** long după căderi +0,16% (nesemnificativ); short după
  creșteri −0,30%.
- Doar 2021 e pozitiv. Bate null-ul doar pentru că nullul plătește costul fără
  informație.

**Concluzie:** revenirea după orele mari pe altcoin-uri nu devine
tranzacționabilă nici cu ordine limită: ce câștigi la cost pierzi la selecția
umplerilor. Familia „revenire după oră mare” (J, L, V, W) se închide. Nu se
păstrează.
