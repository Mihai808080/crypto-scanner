# Lot AE — ora de deschidere US pe altcoin-uri (2026-12-29)

**Contor 125 → 127.**

**Pre-înregistrare:** `backtests/lotAE_usopen_20261229/preinregistrare-lotAE.md`,
publicată în commit `89f306a` (06:09 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotAE_A.json`.
- **Fereastra:** 10:00–11:00 ET, prima oră completă după deschiderea bursei
  din New York, cu ora de vară US calculată corect.
- **Datele:** luni–vineri, 318 altcoin-uri (fără BTC și ETH), din jumătatea A
  a perpetuelor Binance.

## Verdict: RESPINS (AE1 și AE2)

| | n | brut | net | CI net (G zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AE1 short fix | 100.798 | +0,03% (p=0,38) | **−0,23%** | [−0,31%; −0,16%] (1.785) | < 0,0001 | formal da* | 0/7 | −0,46% | −0,50% |
| AE2 semn adaptiv | 99.135 | −0,04% (p=0,28) | **−0,31%** | [−0,39%; −0,23%] (1.535) | < 0,0001 | nu | 0/6 | −0,53% | −0,58% |

\* Null-ul cu direcție aleatorie dă exact −costul (−0,27%), iar AE1 e cu
+0,03% deasupra lui. Diferența e brutul nesemnificativ, nu un avantaj.

- **Nu există o „cădere de la ora 10” pe altcoin-uri.** Short-ul în fereastră
  câștigă brut doar +0,03% pe oră, nesemnificativ, mult sub costul mediu de
  0,27%.
- **Ora US nu e specială.** Placebo-ul compară aceeași tranzacție, pe aceeași
  monedă și zi, cu celelalte 23 de ore. Diferența e +0,03%, cu CI
  [−0,05%; +0,11%].
- **Sezonalitatea nu persistă.** AE2 urmează semnul ferestrei din ultimele 250
  de zile și pierde și brut (−0,04%). Ziua de mâine nu repetă semnul trecut.
- **Descriptiv:**
  - vara (EDT) −0,22% și iarna (EST) −0,26% net la AE1;
  - doar monedele lichide (≥ $50 mil): −0,12% net;
  - toți anii sunt negativi.

**Concluzie:** ora de deschidere a bursei americane nu mută altcoin-urile într-o
direcție previzibilă. Testul avea putere: MDE 0,07–0,10% față de un prag
economic de 0,27%. Nu se păstrează.

## Ce rămâne pentru 4 ianuarie
- **M1** (PR #71, confirmat pe seif în PR #74);
- **DW3** doar ca informație: lotul AD, medie pozitivă pe tot universul, dar
  neconfirmat la coadă pe seif.
