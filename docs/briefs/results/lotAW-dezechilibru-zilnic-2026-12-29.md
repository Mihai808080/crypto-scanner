# Lot AW — dezechilibrul zilnic al ordinelor taker (Chordia–Subrahmanyam) — 2026-12-29

**Preînregistrare:** `backtests/lotAW_dezechilibru_20261229/preinregistrare-lotAW.md`, commit `6a52567`,
urcată înainte de rezultate. Cod: `lotaw.py`; rezultate: `results_lotAW_A.json`.
**Contor:** 157 → **159**. Seiful nu s-a atins.

## Verdict: RESPINS (H1 24h și H2 72h)
Aici e informație, dar e prea mică pentru cost. O zi cu cumpărare (vânzare) agresivă neobișnuită e urmată
de o mică continuare, mult sub costul de 0,27% al unei tranzacții.

| | n | brut (cu funding) | **net** | p | null A (direcție aleatorie) | control cu randament potrivit | eveniment − control |
|---|---:|---:|---|---:|---|---:|---|
| **H1 24h** | 14.562 | +0,16% | **−0,11%** [−0,38; +0,16] | 0,43 | percentila 99 | −0,37% | +0,24%, p=0,061 |
| **H2 72h** | 14.562 | +0,13% | **−0,14%** [−0,58; +0,31] | 0,55 | percentila 89 | −0,40% | +0,30%, p=0,13 |

- **Criterii pe H1:** null-ul A e bătut, dar Holm, anii (3 din 7 pozitivi), coada (−1,07% fără top 5%) și
  null-ul C pică. H2 pică la toate.
- **Ce rămâne ca informație:** față de zilele cu același randament, dar cu flux normal, fluxul
  neobișnuit adaugă ~+0,24% brut la 24h. Direcția e cea prezisă de Chordia–Subrahmanyam, dar p = 0,06
  și efectul e sub cost. Nu e tranzacționabil.
- **Long** −0,24%, **short** +0,01% (24h).
- **Subgrupuri (descriptiv, de după rezultate):**
  - „divergent” (fluxul contra randamentului zilei, 20% din evenimente): +0,27% la 24h și +0,72% la
    72h, dar p = 0,35 și 0,20;
  - „aliniat”: −0,21% / −0,35%.

  **Nu îl urmăresc.** E o observație de după rezultate, nesemnificativă chiar pe A, iar pe seif ar avea
  MDE ~1,1% la 72h, peste efectul văzut (+0,72%). Un test pe seif n-ar avea putere.
- Stres cu costuri dublate: −0,38% (24h).

Puterea a fost la limita stabilită: MDE la 24h 0,27–0,33%, adică un edge net cât costul s-ar fi văzut.

## Pentru 4 ianuarie
Nimic de păstrat. Notă de context: fluxul taker zilnic are conținut informațional mic (~0,2%), insuficient
singur. Nu justifică un filtru pentru M1 fără un test separat, preînregistrat.
