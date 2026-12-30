# Lot CL — preînregistrare: dominanța BTC + lățimea pieței → altcoins vs BTC (31 dec. 2026)

**Unitatea:** bani, % din capitalul total alocat tranzacției (50% pe piciorul BTC, 50% pe coșul de altcoins), net de
comision, slippage și funding real pe fiecare picior.

## Verificarea registrului
- Lățimea pieței singură (C2, > 60% / < 40% monede peste EMA50 → coș long/short) a fost respinsă în N1 (PR #68).
  Aici ținta e alta (randamentul **relativ** altcoins vs BTC), iar semnalul combină schimbarea dominanței cu lățimea.
  Dominanța n-a fost testată niciodată. BK (decalaj față de grup), CD (beta) și BR (momentum săptămânal) sunt pe
  monede individuale, nu pe dominanță. Ideea vine de la Mihai (31 dec.) și se socotește în contor.

## Datele
- **Dominanța (aproximare):** capitalizarea BTC / suma capitalizărilor a 18 active cu serie completă 2020–2026 în
  Coin Metrics community (btc, eth, usdt, usdc, xrp, ada, doge, ltc, bch, link, xlm, xmr, etc, dai, cro, algo, busd,
  tusd). **Lipsesc SOL, BNB, TRX și altele** (Coin Metrics gratuit nu le dă), deci e o aproximare a BTC.D, nu indicele
  TradingView. TradingView dă maximum 500 de bare pe apel prin interfață, deci n-a fost folosit. Cache în
  `.cache/lotCL/cm_caps.json`.
- Toate perpetualele USDT-M Binance din cache (656, inclusiv cele delistate, fără bias de supraviețuire), comprimate
  zilnic de `build_compact.py` (open 00:00, open 06:00, volum zilnic, funding cumulat) în `.cache/lotCL/compact.json`.

## Semnalul (fără privire în viitor)
- Valoarea Coin Metrics din ziua D e închiderea zilei D (cunoscută după D+1 00:00 UTC).
- Δ7(D) = dom(D) − dom(D−7); pd(D) = proporția din cele 365 de zile calendaristice anterioare (minimum 180) cu Δ7 mai
  mic decât Δ7(D).
- **Coșul (D):** top 50 altcoins după mediana volumului zilnic pe zilele D−29..D, cu minimum 10 mil. $ (ca evkit).
  Se exclud BTC*, stablecoin-urile și activele non-cripto (aur, acțiuni). Ziua e validă cu minimum 30 de monede.
- **Lățimea B(D)** = proporția din coș cu închiderea zilei D (open-ul de la D+1 00:00) peste media ultimelor 20 de
  închideri zilnice.
- **H1 (divergența lui Mihai):** pd ≥ 0,80 (dominanța crește puternic) **și** B ≤ 0,40 (lățime slabă) →
  **long BTC / short coș altcoins**.
- **H2 (oglinda):** pd ≤ 0,20 **și** B ≥ 0,60 → **long coș altcoins / short BTC**.
- **Intrarea e la D+1, 06:00 UTC** (marjă pentru publicarea datelor Coin Metrics), **ieșirea după 48h (primar)**;
  120h descriptiv. Coșul tranzacționat e coșul zilei D, egal ponderat (monedele fără preț la ieșire se scot).
  **Pauza e de 2 zile** (cât orizontul primar, ca evenimentele să nu se suprapună). Fereastra: 1 iun. 2020 – 23 nov. 2026
  (în practică de la prima zi cu ≥ 30 de monede lichide).

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, cu BTC de aceeași parte a
  **EMA200 zilnice**, aceeași direcție, aceeași oră, cu coșul zilei respective.
- **Null C (potrivit):** până la 20 de zile cu dominanță normală (0,3 ≤ pd ≤ 0,7), la mai mult de 7 zile distanță, cu
  randamentul relativ coș − BTC din ziua D apropiat (bandă max(0,5%, 25% din |rel|)), aceeași direcție.

## Criterii, contor
- Cele 6 condiții, Holm pe 2 în lot. Holm cumulat pe **230** (contorul real e 211 înainte de CL).

## Puterea testului
MDE 48h (deff 3, lot, m = 2), nesemnat, pe randamentul perechii. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
- 2.276 de zile în panel; lățimea mediană 0,36; coș median 50 de monede. Cost mediu ~0,17% pe capitalul total.

| Ipoteza | evenimente (2020 … 2026) | σ 48h | MDE 48h | MDE 120h | decizie |
|---|---|---|---|---|---|
| H1 dominanță ↑ + lățime slabă → long BTC / short alts | 138 (24/15/24/17/21/25/12) | 2,8% | 1,26% | 1,60% | se rulează |
| H2 dominanță ↓ + lățime tare → long alts / short BTC | 115 (4/36/5/16/25/25/4) | 2,8% | 1,41% | 1,84% | se rulează |

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n | net 48h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 dominanță ↑ + lățime slabă → long BTC / short alts | 138 | −0,40% | 0,09 | −0,33% (p 0,17) | −0,26% (p 0,30) | 1/7 | −0,71% | **RESPINS** |
| H2 dominanță ↓ + lățime tare → long alts / short BTC | 115 | +0,16% | 0,55 | +0,33% (p 0,22) | +0,50% (p 0,06) | 2/3 | −0,22% | **RESPINS** |

- H1: divergența nu anunță o subperformanță a altcoin-urilor. Semnul e chiar opus (altcoin-urile au recuperat ușor față
  de BTC în 48h), nesemnificativ; pe 120h −0,13%.
- H2: plusul vine aproape tot din 2021 (36 de evenimente, +1,2%); 2023, 2025 și 2026 sunt pe minus, iar fără top 5%
  rezultatul e negativ. Pe 120h (descriptiv) +0,32% (p 0,36).
- Contorul cumulat de ipoteze testate: 211 → **213**.
