# Lotul BC (ponderea volumului coreean) și încercările de confirmare BD, BD2, BE (29 dec. 2026)

**Unitatea:** bani, adică % din notional, net de comision, slippage și funding real. Fiecare tranzacție are o
singură intrare, toată umplută, fără stop. Null-urile sunt în aceeași unitate.

## Lot BC — saltul ponderii volumului Upbit → short pe perpetua Binance
Preînregistrarea a fost împinsă înainte de rulare (e5370a4).

**Semnalul:**
- Volumul unei monede pe Upbit (KRW) împărțit la volumul perpetuei Binance în aceeași zi UTC.
- Din raport se scade mediana pe toate monedele zilei; rezultatul se standardizează față de propriile 30 de
  zile.
- Eveniment: z ≥ 2,5 → **SHORT** la D+1 01:00 UTC.
- 183 de monede, 2021–2026, **1.144 de evenimente**. MDE 1,17% (24h) și 1,65% (72h).

| ipoteza | net | IC 95% | p | brut | − null B (regim) | − null C (aceeași mișcare) | mediana | câștigă | fără top 5% |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| H1 ieșire 24h | −0,01% | [−0,51%; +0,48%] | 0,97 | +0,25% | +0,06% (p = 0,81) | +0,34% (p = 0,27) | +0,30% | 54% | −0,84% |
| **H2 ieșire 72h** | **+1,26%** | **[+0,52%; +1,99%]** | **0,0009** | +1,52% | **+1,03% (p = 0,007), percentila 100** | **+1,65% (p = 0,00008)** | +1,35% | 57% | +0,05% |

- **Pe ani (H2):** 2021 +0,9%, 2022 +0,8%, 2023 +0,3%, 2024 +1,3%, 2025 +1,8%, 2026 +2,9%. Toți sunt pozitivi.
- **Verdict:** H2 îndeplinește **toate cele 6 criterii pe lot**. **Nu trece Holm pe contorul cumulat** de 166:
  p = 0,0009 față de pragul de 0,0003. Conform preînregistrării, H2 e **„de confirmat”**, nu „pentru 4
  ianuarie”. H1 (24h) nu are nimic.
- **Fragilitatea:** fără primele 5% cele mai bune evenimente media e doar +0,05%. Totuși mediana e +1,35%, deci
  nu e un profil de loterie.

### Descriptiv post-hoc
Calculat **după** rezultat și după ce regulile BD erau deja împinse. Nu schimbă nimic.
Fișierul e `descriptiv_bc.json`.

- **Răspunsul la doză (72h):**
  - z ≥ 2: +0,85% (p = 0,02, 2.083 de evenimente);
  - z ≥ 2,5: +1,24%;
  - z ≥ 3: +1,50% (p = 0,001, 610 evenimente).

  Cu cât saltul e mai mare, cu atât revenirea e mai mare.
- **Orizontul (z ≥ 2,5):**
  - 24h: 0,0%;
  - 48h: +0,71%;
  - 72h: +1,24%;
  - 96h: +1,22%;
  - 168h: +1,41%.

  Revenirea vine în zilele 2–3 și apoi se oprește.
- **Jumătățile universului:** A +1,14% (p = 0,02, 631 de evenimente); seif +1,37% (p = 0,004, 512).
- **Rezistența:** cu cost dublu, +0,98% (p = 0,009); fără 2021, +1,30% (p = 0,0008).
- **După prima de preț:** primă pozitivă +1,26%; fără primă +1,22%. Contează volumul, nu prețul. Asta e în
  acord cu lotul AZ, unde prima singură nu a dat nimic.
- **După ziua semnalului:**
  - moneda a urcat în ziua D: **+1,64%** (p = 0,0002, 803 evenimente);
  - moneda a scăzut: +0,30% (p = 0,63).

  Efectul e mania coreeană **pe o zi de creștere**. Null C (aceeași mișcare, volum coreean normal) arată că
  nu e doar „moneda a pompat”.

### Descompunerea semnalului (post-hoc, `descompunere_bc.py` / `descompunere_bc.json`)
Pentru fiecare eveniment am calculat z-ul propriu pe 30 de zile pentru volumul Upbit și, separat, pentru
volumul Binance.
- **Volumul Binance:** la eveniment, z-ul median e +0,84. Volumul Binance e de obicei **peste** normal,
  nu căzut.
  - Cele 86 de evenimente cu volum Binance căzut (z ≤ −1) dau −0,04% (p = 0,96).
  - Restul, 1.058 de evenimente, dau **+1,36%** (p = 0,0007).
  - Efectul **nu** vine din „Binance a pierdut interesul”.
- **Volumul Upbit:** z-ul median e +1,95.
  - Cu salt Upbit propriu z ≥ 2: +0,96% (p = 0,07, 561 de evenimente).
  - Fără un salt extrem: +1,54% (p = 0,0005, 583).
- **Lectura:** contează creșterea **ponderii** coreene într-o zi deja activă la nivel global, adică un val
  coreean peste o mișcare globală. Nu contează doar mărimea volumului Upbit.

## Lot BD — confirmarea pe Bithumb: FĂRĂ PUTERE, deci BC H2 rămâne NECONFIRMAT
**Planul:** regulile au fost împinse înainte de colectarea datelor și de analiza descriptivă (dfbd855). Testul era
aceeași regulă pe Bithumb, cu ziua 15:00–15:00 UTC și intrarea la 16:00 UTC. Criteriu: +72h > 0 cu p < 0,05, plus
null B, null C, ani și coadă.

**De ce nu s-a putut rula:**
- **BD (prag 1 mld. KRW, copie exactă):** volumele Bithumb sunt mult mai mici decât pe Upbit. Au rămas doar
  26.477 de zile-monedă și **345 de evenimente**, cu MDE 72h 3,55%, peste efectul de 1,3% de confirmat.
  Rezultat: neconcludent prin construcție.
- **BD2 (prag ales doar din numărători, regulă împinsă înainte de calcul, 5341c4b):**
  - la 0,5 mld. KRW: 618 evenimente, MDE 2,70%;
  - la 0,2 mld. KRW: 1.124 de evenimente, MDE 1,89%.

  Niciun prag nu ajunge la 1,3%, deci confirmarea pe Bithumb e imposibilă cu datele existente.
- Etapa cu semn **nu s-a rulat** pe Bithumb. Nu am văzut niciun rezultat Bithumb, iar contorul rămâne 166.

## Lot BE — confirmarea pe cele 42 de monede mari scoase din univers („văzute”): FĂRĂ PUTERE
Regulile au fost împinse înainte de date (5025852). Semnalul BC nu a fost calculat niciodată pe aceste monede
(BTC, ETH, SOL, XRP, DOGE, ADA, AVAX, LINK…), iar referința zilnică e mediana universului BC.
- Au ieșit **690 de evenimente** pe 36 de monede, cu MDE 72h **2,04%**, peste pragul de 1,3%. Etapa cu semn nu
  s-a rulat.
- Cu asta mă opresc din căutarea unui set de confirmare, ca să nu aleg testul după putere.

## Ce înseamnă pentru 4 ianuarie
- **BC H2 e cel mai bun rezultat în bani din program după corectura de unitate.**
  - Short la 72h după un salt al ponderii volumului coreean: **+1,26% net pe tranzacție**, ~170 de tranzacții
    pe an.
  - Trece toate criteriile pe lot și ambele null-uri. E pozitiv în toți anii și pe ambele jumătăți ale
    universului. Răspunde la doză.
- **Dar e NECONFIRMAT:**
  - nu trece Holm pe contorul cumulat de 166;
  - nu există date nevăzute cu putere suficientă: Bithumb (BD, BD2) și monedele mari (BE) au prea puține evenimente, iar seiful e deja inclus;
  - fără primele 5% evenimente media scade la +0,05%.
- **Propunerea:** îl prezint lui Mihai pe 4 ianuarie ca **„candidat neconfirmat”**, nu ca strategie gata.
  Singura cale de confirmare curată e observarea înainte (paper), fără lane și doar dacă decide Mihai. Ca
  orientare, ~550 de evenimente ar da putere la 1,3%, adică ~3 ani la ritmul actual. O confirmare parțială,
  la un efect mai mare, ar veni mai repede.

## Lot BB (în aceeași ramură) — indicele „Coinbase premium” pe BTC/ETH: SĂRIT fără putere
342 / 446 de evenimente, MDE 24h 1,18% / 1,31%, peste pragul de 1% fixat înainte. Detaliile sunt în
`backtests/lotBB_coinbase_premium_20261229/preinregistrare-lotBB.md`.

**Contor:** 164 → **166** (BC). BB, BD, BD2 și BE nu se adună (fără putere, nerulate).

**Lot BF** (ramura următoare, `claude/lotBF-volum-coinbase`): același mecanism pe ponderea volumului Coinbase (SUA). 674 de evenimente, MDE 2,22% peste pragul de 2%, deci **sărit fără putere**.

## Fișiere
- `backtests/lotBC_volum_coreean_20261229/`: `lotbc.py`, `preinregistrare-lotBC.md`, `mde_BC_ZT2.5.json`,
  `results_lotBC_ZT2.5.json`, `run_BC_ZT2.5.log`, `descriptiv_bc.py`, `descriptiv_bc.json`.
- `backtests/lotBD_volum_bithumb_20261229/`: `fetch_bithumb_days.py`, `lotbd.py`, `preinregistrare-lotBD.md`,
  `mde_BD_*.json`.
- `backtests/lotBE_volum_coreean_majore_20261229/`: `lotbe.py`, `preinregistrare-lotBE.md`, `mde_BE.json`.
- Cache-urile `upbit/` și `bithumb/` sunt în `backtests/perp_univ/.cache/` și nu sunt comise.
