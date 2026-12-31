# Preînregistrare — lot FX (31 dec. 2026): confirmarea lui FS-H1 pe 2016–2020 — **SĂRIT (fără putere)**

Cod: `lotfx.py`. Doar etapa fără semn a fost rulată.

## Ce ar fi testat
- FS-H1 a fost aproape: lichiditate TGA + RRP injectată (X ≤ p20) → LONG BTC/ETH 72h, **+0,76%** (p 0,068), 4 din 6 criterii.
- Planul: același semnal pe istoric nevăzut, iunie 2016 – mai 2020, cu prețuri spot Coinbase (cache-ul lotFN).
- Date noi descărcate:
  - TGA din 2014 (fiscaldata, „Federal Reserve Account");
  - RRP din 2014 (NY Fed, propositions).

## MDE (`mde_FX.json`)
| Evenimente (BTC + ETH) | Zile-cluster | MDE 24h | MDE 72h (deff 3) |
|---|---|---|---|
| 164 | 82 | 1,91% | **3,15%** |

**Concluzie:** volatilitatea din 2016–2020 e prea mare pentru 164 de evenimente. Confirmarea pe 72h nu are putere, deci e **sărită, nenumărată**. FS-H1 rămâne respins (nu e candidat).
