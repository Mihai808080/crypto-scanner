# Lot T — momentum intraday față de VWAP pe altcoin-uri (2026-12-28)

**Contor 110 → 111.**

**Pre-înregistrare:** `backtests/lotT_vwap_mom_20261228/preinregistrare-lotT.md`,
publicată în commit `f300d84`, înainte de rulare.
- Rezultatele brute sunt în `results_lotT_A.json`.

## Verdict: RESPINS

| n | brut | net | CI net (G=2.402 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---:|---:|---:|---|---:|---|---|---:|---:|
| 70.800 | +0,05% (p=0,50) | **−0,22%** | [−0,36%; −0,08%] | 0,002 | da (99%) | 2/7 | −1,01% | −0,49% |

- **Momentumul observat pe BTC/ETH (lotul R) nu se confirmă pe altcoin-uri:**
  brutul e +0,05%, nesemnificativ și mult sub costul de 0,27%.
  - Bate null-ul doar pentru că nullul plătește costul fără nicio informație.
- **Ieșirile:**
  - revenire la VWAP (32.553): −3,12% net fiecare;
  - ținute până la sfârșitul zilei (38.247): +2,24% fiecare.
  - Cele două aproape se anulează.
- Ambele direcții pierd net (long −0,19%, short −0,25%); doar 2022 și 2025 sunt
  ușor pozitivi.

**Concluzie:** pe altcoin-urile perpetue, abaterile intraday de la VWAP nu au
direcție exploatabilă: nici revenire (lotul R, pe BTC/ETH), nici continuare
(aici). Nu se păstrează.
