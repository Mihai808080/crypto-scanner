# Lot M — top traderi vs. toți utilizatorii pe Binance (2026-12-28)

**Contor 104 → 106.**

**Pre-înregistrare:** `backtests/lotM_smart_retail_20261228/preinregistrare-lotM.md`,
publicată în commit `4674a4d` (20:13 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotM_A.json`.

## Verdict: RESPINS (M-24 și M-72)

| | n | brut | net | CI net (G=1.457 zile) | p | bate null-ul | ani + | fără top 5% |
|---|---:|---:|---:|---|---:|---|---|---:|
| M-24 | 11.563 | +0,01% | **−0,27%** | [−0,46%; −0,08%] | 0,005 | nu (52%) | 2/6 | −1,23% |
| M-72 | 11.563 | +0,08% | **−0,20%** | [−0,51%; +0,11%] | 0,21 | nu (73%) | 3/6 | −1,86% |

- **Brutul e zero:** când poziționarea top traderilor se desparte mult de a
  tuturor conturilor, prețul nu merge în direcția top traderilor.
  - Rezultatul e la mijlocul nullului cu direcție aleatorie, adică nicio
    informație de direcție.
- **Pe direcții (M-24):** long −0,36%, short −0,16% net; niciuna nu ajută.

**Concluzie:** pe 5 ani de date Binance, „urmează marii jucători când se
despart de mulțime” nu prezice prețul. Contează și pentru secțiunea Smart Money
din CryptoIntel: e informație de context, nu semnal de intrare. Nu se păstrează.
