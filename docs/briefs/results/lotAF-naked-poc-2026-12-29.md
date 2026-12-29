# Lot AF — Naked Point of Control, daily și weekly (tema Jayson Casper) (2026-12-29)

**Contor 127 → 130.**

**Pre-înregistrare:** `backtests/lotAF_nakedpoc_20261229/preinregistrare-lotAF.md`,
commit `610874a`, publicată înainte de rulare.
- Rezultatele brute sunt în `results_lotAF_A.json`.
- **Datele:** jumătatea A (320 de perpetue), 1h, 2020–2026.
- **POC-ul** e aproximat dintr-un profil de volum construit din bare 1h.

## Verdict: RESPINS (AF1, AF2, AF3)

| | n | brut | net | CI net (G zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AF1 reacție la POC daily | 129.686 | **+0,19%** (p=0,002) | −0,08% | [−0,20%; +0,04%] (2.486) | 0,19 | formal da* | 2/7 | −0,98% | −0,35% |
| AF2 magnet spre POC daily | 43.983 | −0,10% (p=0,12) | **−0,38%** | [−0,51%; −0,25%] (2.387) | < 0,0001 | nu | 0/7 | −1,07% | −0,65% |
| AF3 reacție la POC weekly | 17.344 | +0,18% (p=0,27) | −0,09% | [−0,41%; +0,24%] (1.848) | 0,60 | formal da* | 3/7 | −1,07% | −0,35% |

\* Null-ul cu direcție aleatorie dă −costul. Faptul că AF1 și AF3 îl bat arată
doar că brutul e pozitiv, nu că strategia acoperă costurile.

- **Reacția la prima atingere a unui POC daily neatins e reală, dar mică.**
  - Brutul e +0,19% în 24h, semnificativ (p=0,002).
  - E sub costul taker de 0,27%. E același tipar ca la toate reacțiile la
    niveluri și mișcări mari (loturile J, L, V, W): există, dar nu acoperă
    costurile.
  - **Pe ani, nu e stabilă:** 2021 +0,28%, apoi 2024–2026 negativ net
    (−0,17…−0,27%).
- **„Magnetul” nu există.** Când prețul ajunge la 1% de un POC neatins, nu
  continuă spre el: brutul e −0,10%, toți anii sunt negativi.
- **POC-ul weekly** are doar 17 mii de evenimente și un brut de +0,18%,
  nesemnificativ.
- **Descriptiv, fără vot:**
  - POC-urile mai vechi decât ieri (AF1, +0,03% net) și monedele lichide
    (+0,05% net) sunt ≈ 0;
  - niciun subgrup nu e tranzacționabil.

**Concluzie:** naked POC-ul, ca nivel de intrare, are o urmă de reacție, dar nu
un avantaj după costuri. Nu se păstrează.

## Ce rămâne pentru 4 ianuarie
- **M1** (PR #71, confirmat pe seif în PR #74);
- **DW3** doar ca informație (lotul AD, PR #95): pozitiv pe seif, dar
  neconfirmat la coadă.
