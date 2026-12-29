# Pre-înregistrare — Lot AK: întoarcerea funding-ului (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn și înainte de a citi
rezultatele lotului AI.** S-au calculat doar numărul de evenimente și dispersia
fără semn (`mde.json`). **Contor 136 → 138.**

## Ideea și raționamentul
- **Ipoteza:** când funding-ul unei monede trece din pozitiv în negativ după
  un șir lung de valori pozitive, short-urile noi au devenit aglomerate.
  Prețul urcă apoi, prin strângerea lor (squeeze).
- **Raționamentul economic:** short-urile aglomerate și cu levier plătesc
  funding. Orice urcare le forțează să închidă, iar închiderea împinge prețul
  și mai sus.
- **Diferența față de loturile anterioare:**
  - lotul F a testat deriva de 2h în jurul decontărilor extreme;
  - lotul L, prima spot-perp;
  - AK e un eveniment de **schimbare de regim** (primul negativ după cel puțin
    9 pozitive), ținut 3 zile.
- **Carry-ul e exclus (P5).** Primarul e **doar prețul**, fără funding-ul
  încasat sau plătit. Funding-ul se raportează separat.

## Definiții (jumătatea A, până la 2026-12-01, fără BTC și ETH)
- **AK1 — squeeze:** prima decontare cu funding < 0, după ≥ 9 decontări
  consecutive cu funding ≥ 0 → long.
- **AK2 — oglinda:** prima decontare cu funding > 0, după ≥ 9 decontări
  consecutive cu funding ≤ 0 → short.
- **Intrarea** e la open-ul barei 1h de după ora decontării, cu ieșire fixă
  după 72h. Nu există stop.
- **Pauza:** aceeași monedă și direcție nu mai dau semnal până la ieșire.
- **Costuri:** cele din `evkit`, adică comision 0,05% pe parte și slippage pe
  benzi. Lichiditatea minimă e de $10 mil.

## Puterea (înainte de rezultate)
| | n | zile G | σ 72h (preț) | MDE lot m=2 (ICC 0,2) | MDE cumulat m=138 | cost |
|---|---:|---:|---:|---:|---:|---:|
| AK1 | 7.835 | 1.732 | 18,7% | 0,85% | 1,21% | 0,27% |
| AK2 | 1.909 | 947 | 14,8% | 1,14% | 1,64% | 0,27% |

**Puterea e la limită:** testul vede doar efecte de ≥ ~1% în 3 zile.

## Criteriile
Aceleași patru, pe preț net de costuri:
1. Holm m=2 cu media > 0 (se raportează și Holm cumulat, cu m=138);
2. bate ≥ 95% din null-ul cu direcție aleatorie;
3. > 0 în ≥ 2/3 din ani;
4. > 0 fără top 5%.

Un câștigător se confirmă o singură dată pe seiful B. Semnul opus nu se adoptă.

**Descriptiv (fără vot):**
- rezultatul net cu funding inclus;
- funding-ul mediu în direcția tranzacției;
- funding extrem (|rată| ≥ 0,03%);
- doar monedele lichide (≥ $50 mil).
