# Lot BA — prima idiosincratică pe Coinbase (USD) → perpetua Binance (29 dec. 2026)

**Pe scurt:** **RESPINS.** Long după o primă mare pe Coinbase face +0,32% net pe tranzacție (p = 0,48). Bate
null-ul de regim (percentila 99), dar diferența nu e semnificativă (p = 0,12). Câștigul vine doar din coada
dreaptă: mediana e −0,5%, iar fără primele 5% evenimente media e −1,0%. Short după o reducere mare: −0,25%.
**Contor 162 → 164.** Nimic pentru 4 ianuarie.

**Unitatea:** bani, adică % din notional, net de comision, slippage și funding real. Fiecare tranzacție are o
singură intrare, toată umplută. Null-urile sunt în aceeași unitate.

## Ce s-a testat
Același design ca lotul AZ (Upbit), pe piața spot în USD a SUA, cu direcția **continuare** fixată din mecanism:
arbitrajul USD e liber, deci o primă persistentă ar fi flux informat. Preînregistrarea a fost împinsă înainte de
rulare (9547d06).
- **Semnalul:**
  - Prima Coinbase/Binance a unei monede, minus mediana zilei (scoate USDT/USD și prima comună).
  - Prima se standardizează pe 30 de zile.
  - z ≥ 2,5 → **H1 LONG**; z ≤ −2,5 → **H2 SHORT**.
  - Intrare la 01:00 UTC. Ieșire la 24h (primar) și la 72h (descriptiv).
- 194 de monede, 2020–2026. MDE 24h = 1,55% (H1) și 1,71% (H2).

| ipoteza | n (zile) | net 24h | IC 95% | p | brut | − null B (regim) | − null C (aceeași mișcare) |
|---|---:|---:|---|---:|---:|---:|---:|
| H1 LONG după prima mare | 867 (611) | **+0,32%** | [−0,57%; +1,20%] | 0,48 | +0,56% | +0,72% (p = 0,12; percentila 99) | +0,71% (p = 0,067) |
| H2 SHORT după reducerea mare | 542 (427) | **−0,25%** | [−1,05%; +0,54%] | 0,54 | 0,00% | −0,19% (p = 0,64) | +0,05% (p = 0,90) |

### H1, privit de aproape
- **Null-ul de regim pierde în medie −0,40%.** Long-urile la întâmplare pe aceleași monede și în aceiași ani
  pierd, pentru că altcoin-urile au derivat în jos în perioadă. Evenimentele fac mai bine decât asta, dar nu
  semnificativ.
- **Coada dreaptă:**
  - mediana −0,51%;
  - câștigă doar 46% din tranzacții;
  - fără primele 5% cele mai bune evenimente, media e −0,98%.

  Profilul e de loterie, nu de edge.
- **Pe ani:** 2021 +2,7%, 2022 0,0%, 2023 +0,6%, 2024 −0,9%, 2025 +0,1%, 2026 −0,2%. Aproape tot câștigul vine
  din 2021.
- **La 72h** (descriptiv): +0,66% net; față de null B +1,49% (p = 0,052). Același profil de coadă: fără primele
  5%, −1,5%.
- **Criterii:** 2 din 6 îndeplinite (bate percentila 95 a null B; 2/3 din ani pozitivi). Picat: Holm, diferența
  față de null B, diferența față de null C, robustețea fără coadă.

## Concluzie
Prima pe Coinbase nu dă un edge tranzacționabil pe perpetuele Binance. Singurul indiciu (H1 față de null-uri)
e slab, ținut de câteva evenimente mari, mai ales din 2021, și nu rezistă fără coadă. Nu îl urmăresc mai departe:
o confirmare ar cere date noi, nevăzute. Tot istoricul disponibil e deja folosit, iar o altă bursă în USD
(Kraken) ar vedea aproape aceleași evenimente.

Împreună cu lotul AZ, concluzia e că **prima locală a unei monede (Coreea sau SUA) nu prezice perpetua Binance**
în 24–72h, peste costuri.

## Fișiere
- `backtests/lotBA_prima_coinbase_20261229/`: `fetch_coinbase_days.py`, `lotba.py` (derivat 1:1 din `lotaz.py`;
  diferă doar sursa, pragul de volum și direcția), `preinregistrare-lotBA.md`, `mde_BA_ZT2.5.json`,
  `results_lotBA_ZT2.5.json`, `run_BA_ZT2.5.log`.
- Cache-ul e în `backtests/perp_univ/.cache/coinbase/` și nu e comis.
