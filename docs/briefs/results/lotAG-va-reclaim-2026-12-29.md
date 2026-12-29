# Lot AG — reclaim de Value Area, cu țintă POC (regula 2 Casper) (2026-12-29)

**Contor 130 → 132.**

**Pre-înregistrare:** `backtests/lotAG_vareclaim_20261229/preinregistrare-lotAG.md`,
commit `3c479af`.
- A fost publicată înainte de rulare și înainte de citirea lotului AF.
- Rezultatele brute sunt în `results_lotAG_A.json`.
- **Datele:** jumătatea A (320 de perpetue), 1h, 2020–2026.

## Verdict: RESPINS (AG1 și AG2)

| | n | brut | net | CI net (G=2.465 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AG1 țintă POC / 24h | 84.882 | +0,02% (p=0,55) | **−0,24%** | [−0,32%; −0,17%] | < 0,0001 | formal da* | 0/7 | −0,57% | −0,51% |
| AG2 + stop la extrem | 84.882 | +0,02% (p=0,31) | **−0,25%** | [−0,29%; −0,20%] | < 0,0001 | formal da* | 0/7 | −0,54% | −0,51% |

\* Null-ul cu direcție aleatorie dă aproximativ −costul. Brutul de +0,02% e
ușor peste el, dar fără valoare economică.

- **„Regula de 80%” arată bine doar ca rată de reușită.**
  - După reclaim, POC-ul e atins în 24h în **74%** din cazuri.
  - Câștigul mediu e însă zero: drumul până la POC e scurt, iar în celelalte
    26% din cazuri pierderile sunt mari și anulează tot.
  - E capcana clasică a unei rate mari de reușită fără valoare medie.
- **Rezultatul e negativ peste tot:**
  - toți cei 7 ani sunt negativi;
  - ambele direcții sunt negative;
  - monedele lichide (≥ $50 mil) dau −0,12…−0,14% net.
- **Stopul la extrem (AG2)** nu schimbă media. Doar îngustează dispersia.

**Concluzie:** reclaim-ul zonei de valoare a zilei anterioare nu dă un avantaj.
Nu se păstrează.

## Ce rămâne pentru 4 ianuarie
- **M1** (PR #71, confirmat pe seif în PR #74);
- **DW3** doar ca informație (lotul AD, PR #95).
