# Preînregistrare — lot GJ (31 dec. 2026): momentum pe 30 de zile, mereu în piață, 1x (video Algovibes „ETH momentum", trimis de Mihai)

Cod: `lotgj.py`, `run_gj.py`. **Nu există rulare cu semn:** ipotezele nu trec poarta de putere.

## Verificare în registru
- **FG** (Liu–Tsyvinski) = momentumul **coșului** de altcoin-uri plus factorul transversal de funding. Aici e altceva: o singură monedă, mereu în piață.
- **Rudă directă: T5** (registru, lotul 1) = același semnal (semnul lui close/close cu 30 de zile în urmă, flip pe daily).
  - Diferențe: T5 avea stop 3×ATR, atins în 18 din 861 de tranzacții; 12 monede; doar OOS 2024-07 → 2026-12.
  - Rezultat T5: +0,09R, p 0,18, **respins**.
  - Ce aduce nou GJ: fără stop, 1x în bani, BTC și ETH separat, istoricul complet al perpetuei. Perioada sept. 2019 – nov. 2023 n-a fost văzută de T5.

## Design (fixat înainte de MDE)
- **Semnal:** poziția pentru ziua următoare = semnul lui P(D)/P(D−30) − 1, cu P la 00:00 UTC.
- **Execuție:** la open-ul barei de 1h de la 01:00 UTC.
- **Flip:** 2 picioare taker, fiecare cu 0,05% + slippage pe benzi; funding real pe perpetuă. Fără stop și fără țintă.
- **Unitatea de test:** tranzacția, de la un flip la următorul, cu randamentul net în % din capital.
- **H1:** BTCUSDT. **H2:** ETHUSDT.
- **Criterii de câștigător, care s-ar fi aplicat:** Holm; bate 95% din 1.000 de strategii cu același număr de flip-uri la date aleatoare; bate always-short; ≥ 2/3 ani pozitivi; fără top 5% pozitiv; pozitiv pe perioada dinainte de T5.

## MDE (`mde_GJ.json`)
| Ipoteză | Tranzacții | Zile | Durata mediană | Dispersie (rms) pe tranzacție | MDE (deff 3, m = 2) | MDE (deff 1) |
|---|---|---|---|---|---|---|
| H1 BTC | 203 | 2.495 | 1 zi | 21,3% | **7,97%** | 4,60% |
| H2 ETH | 177 | 2.495 | 2 zile | 17,3% | **6,95%** | 4,01% |

- **Ambele sunt sărite fără putere, nenumărate.** O singură monedă, mereu în piață, face prea puține tranzacții, iar acestea sunt foarte zgomotoase (multe flip-uri de o zi, alternate cu trenduri lungi).
- Nici pe randamente zilnice testul n-ar avea putere: cu σ ≈ 3,5% pe zi și 2.495 de zile, MDE ≈ 0,22% pe zi, adică ~80% pe an.
- Nu am rulat cu semn: nici anii, nici drawdown-ul, nici comparațiile.
