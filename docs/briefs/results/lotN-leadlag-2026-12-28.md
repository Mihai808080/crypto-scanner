# Lot N — lead-lag BTC → altcoin pe 1h (2026-12-28)

**Contor 106 → 108.**

**Pre-înregistrare:** `backtests/lotN_leadlag_20261228/preinregistrare-lotN.md`,
publicată în commit `f61cfb7`, înainte de rulare.
- Rezultatele brute sunt în `results_lotN_A.json`.

## Verdict: RESPINS (N1 și N2)

| | n | brut | net | CI net (G=555 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| N1 (1h) | 37.489 | +0,02% (p=0,85) | **−0,24%** | [−0,43%; −0,06%] | 0,010 | nu (88%) | 1/7 | −0,62% | −0,50% |
| N2 (4h) | 37.489 | −0,17% (p=0,34) | **−0,43%** | [−0,76%; −0,09%] | 0,013 | nu (0%) | 1/7 | −0,99% | −0,69% |

- **Nu există întârziere:** în ora de după o oră BTC de ≥ 2%, altcoin-urile
  nu continuă în direcția BTC (brut +0,02%). Arbitrajul și market-makerii
  aliniază altcoin-urile **în aceeași oră**.
- **Pe 4h** apare chiar o ușoară revenire (brut −0,17%), mai ales după
  căderile BTC: short-urile pierd −0,82% net.
- Doar 2025 e pozitiv din 7 ani.

**Concluzie:** lead-lag-ul BTC → altcoin nu există la rezoluție de 1h pe
perpetue Binance. Nu se păstrează.

## Lot O — fade la gap-ul de weekend CME pe BTC: sare peste (fără putere)
Nerulat; contorul nu crește. Regula pregătită: gap = prețul BTC la
redeschiderea CME (duminică 17:00 Chicago) față de închidere (vineri 16:00),
|gap| ≥ 1% → contra, ieșire după 24h / 72h.
- Din sept. 2019 sunt doar **183** de weekenduri cu |gap| ≥ 1%, câte un
  eveniment pe săptămână.
- σ fără semn 4,5% pe 24h → MDE ≈ **0,94%** pe 24h; cu prag 0,5%
  (248 de weekenduri), MDE ≈ 0,74%.
- Pentru a fi detectat, fade-ul ar trebui să recupereze aproape tot gap-ul
  mediu în fiecare săptămână, ceea ce nu e realist. Pe istoric testul nu
  poate decide; ar rămâne doar ca forward test.
