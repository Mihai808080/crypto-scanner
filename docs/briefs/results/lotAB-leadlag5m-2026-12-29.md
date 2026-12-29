# Lot AB — lead-lag BTC → altcoin pe 5 minute (2026-12-29)

**Contor 119 → 121.**

**Pre-înregistrare:** `backtests/lotAB_leadlag5m_20261228/preinregistrare-lotAB.md`,
publicată în commit `a1bdbe1` (00:00 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotAB_A.json` și, pentru sensibilitatea
  cu intrarea întârziată, în `results_lotAB_A_delay1.json`.
- Datele BTCUSDT pe 5 minute vin din aceeași arhivă publică Binance, prin
  `perp_univ/fetch5m.py` (nu sunt în repo, ca toate datele brute).

## Verdict: RESPINS (AB1 și AB2)

| | n | brut | net | CI net (G=423 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AB1 (15m) | 47.366 | −0,11% | **−0,38%** | [−0,52%; −0,24%] | < 0,0001 | nu (0%) | 0/6 | −0,62% | −0,65% |
| AB2 (1h) | 47.366 | −0,01% | **−0,28%** | [−0,48%; −0,08%] | 0,007 | nu (17%) | 1/6 | −0,66% | −0,54% |

- **Nu există întârziere nici pe 5 minute.** După o bară BTC ≥ 1%,
  altcoin-urile nu mai continuă: brutul e zero sau ușor negativ.
  - Ajustarea se face deja **în aceeași bară de 5 minute**, la fel cum lotul
    N a găsit-o în aceeași oră.
  - Netul e practic doar costul de 0,27%.
- **Fără vot:**
  - **Întârziere de o bară** (intrare la ts + 10m): brut −0,04% pe 15m și
    +0,01% pe 1h. Tot nimic.
  - **Altcoin-urile rămase în urmă** în bara BTC (21.725): brut −0,05% pe 15m
    și +0,02% pe 1h. Nici ele nu recuperează.
  - **Pe direcții:** long după urcare −0,26% net pe 15m, short după cădere
    −0,50%.

**Concluzie:** dacă există o întârziere BTC → altcoin, ea durează secunde, nu
minute. E teren de HFT, inaccesibil cu bare de 5 minute și costuri taker. Nu
se păstrează. Familia lead-lag (N pe 1h, AB pe 5m) e închisă.

## Ce rămâne pentru 4 ianuarie
Tot doar **M1** (PR #71, confirmat pe seif în PR #74).
