# Preînregistrare — lot FH (31 dec. 2026): lead-lag acțiuni SUA → crypto (idee Mihai)

Scrisă și urcată **înainte** de rularea cu semn. Codul: `lotfh.py` (șablonul `sig2` din lotul DU).

## Verificare în registru
- Nou. ET (yen/HYG → short BTC) și DU (șoc S&P → direcția aurului) erau semnale macro; CN (macro/VIX) sărit.
  Nicio ipoteză din registru nu folosește mișcarea unei acțiuni legate de crypto/AI ca semnal.

## Date
- Yahoo `NVDA`, `COIN`, zilnic, închidere ajustată la split-uri. Perpetue Binance orare (cache `perp_univ`), funding real.

## Semnal
- x(D) = închidere D / închiderea zilei anterioare − 1 (D = zi de tranzacționare la New York).
- Eveniment: |x(D)| ≥ percentila 80 a |x| pe cele 252 de zile de tranzacționare anterioare (minimum 120). Direcția = semnul lui x(D) (coșul urmează acțiunea).
- Intrare: ora UTC întreagă de după închiderea SUA + 1h (16:00 New York → 21:00 UTC vara, 22:00 UTC iarna). Ieșire 24h (**primar**), 72h descriptiv.
- Pauză minimă 1 zi între evenimente.

## Ipoteze
- **H1** NVDA → coșul tokenilor AI (FET, AGIX, OCEAN, RNDR, RENDER, TAO, WLD, ARKM, NMR, CTXC, PHB, AI, NFP, IO, AKT, VIRTUAL, AIXBT, AI16Z, GRASS; medie egală, ≥ 3 membri lichizi), din 2023-01-01.
  **Sărit la putere, nenumărat:** 177 ev., MDE 24h 2,30% (deff 3) > 2%.
- **H2** COIN → coșul larg (BTC, ETH, BNB, SOL, XRP, ADA, DOGE, AVAX, DOT, LINK, LTC, BCH, TRX, MATIC, ATOM, ETC, XLM, UNI, FIL, NEAR; medie egală, ≥ 10 membri lichizi), de la listarea COIN (14 apr. 2021).
  286 ev., σ 24h 4,53%, MDE 24h **1,43%** (deff 3) / 0,83% (clustere) → trece.

## Testare
- Net de cost (taxă + slippage pe lichiditate) și funding real. Clustere pe zi.
- Null B: 100 de zile aleatoare din același an, la > 14 zile, aceeași parte a EMA200 a indicelui coșului, aceeași direcție.
- Null C: zile liniștite (|x| < percentila 50) cu același semn al lui x, potrivite pe randamentul coșului în ziua D.
- Holm în lot (m = 1) și cumulat (M_CUM = 400). Câștigător = toate cele șase criterii din `sig2` (Holm lot, bate null B la 95%, diferență față de null B și față de null C cu p < 0,05, ani 2 din 3 pozitivi, fără top 5% tot pozitiv).
- Contor: +1 (361 → 362).
