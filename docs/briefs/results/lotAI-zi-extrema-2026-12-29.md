# Lot AI — inversare după o zi extremă pe altcoin-uri (2026-12-29) + lotul AJ sărit

**Contor 134 → 136.**

**Pre-înregistrare:** `backtests/lotAI_extreme_zi_20261229/preinregistrare-lotAI.md`,
commit `696d664`, publicată înainte de rulare.
- Rezultatele brute sunt în `results_lotAI_A.json`.
- **Pragul:** ±10%, relaxat de la ±20% doar după numărul de evenimente.
  Relaxarea e declarată în pre-înregistrare.
- **Datele:** jumătatea A, fără BTC și ETH, 2020–2026. Ținere 72h, fără stop.

## Verdict: AI1 RESPINS, AI2 NECONCLUDENT — nu se păstrează nimic

| | n | brut | net | CI net (G zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AI1 short după pompă ≥ +10% | 6.225 | 0,00% (p=1,0) | −0,26% | [−1,23%; +0,71%] (1.586) | 0,60 | nu (51%) | 2/7 | −1,98% | −0,52% |
| AI2 long după prăbușire ≤ −10% | 6.035 | +0,96% (p=0,20) | +0,70% | [−0,77%; +2,18%] (1.004) | 0,35 | da (100%) | 5/7 | **−1,86%** ✗ | +0,45% |

- **După o pompă de ≥ 10% într-o zi, prețul nu se întoarce în următoarele 3
  zile:** brutul e exact zero. Nici pompele de ≥ 20% nu se întorc (−1,0% net,
  nesemnificativ).
- **După o prăbușire de ≥ 10%, există o revenire medie de +1% brut, dar e
  nesemnificativă.**
  - Vine mai ales din 2020–2021 (+5,0% și +3,7%). În 2022 și 2024 e negativă.
  - Fără cele mai bune 5% din tranzacții, ajunge la −1,9%.
  - Față de BTC, pe aceeași fereastră, rămâne doar +0,43% (p=0,47). Mare parte
    din „revenire” e revenirea întregii piețe.
  - Include și +0,14% funding încasat.
- **Concluzie:** zilele extreme pe altcoin-uri nu dau un avantaj de inversare
  tranzacționabil. Nu se păstrează.

## Lotul AJ (maxim/minim pe 365 de zile) — sărit, fără putere
Decizia e documentată în aceeași pre-înregistrare, înainte de orice rezultat.
Folderul `backtests/lotAJ_maxim365_20261229/` conține doar numărarea.
- **AJ1 (long la maxim):** 293 de evenimente, MDE de 5,2% pe săptămână.
  - La 90 de zile, MDE ar fi 2,35%, dar ideea devine breakout, testat deja în
    loturile H și AC.
- **AJ2 (short la minim):** MDE de ~2% pe săptămână, aproape cât deriva
  generală în jos a altcoin-urilor (~1% pe săptămână). Rezultatul ar fi
  confundat cu „doar short câștigă”.
- **Contorul nu crește pentru AJ.**

## Ce rămâne pentru 4 ianuarie
- **M1** (PR #71, confirmat pe seif în PR #74);
- **DW3** doar ca informație (lotul AD, PR #95).
