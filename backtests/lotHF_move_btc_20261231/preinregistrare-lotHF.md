# Lot HF — preînregistrare: indicele MOVE (volatilitatea obligațiunilor SUA) → short BTC 24h / 72h (31 dec. 2026)

Regulile sunt fixate aici și în cod (`lothf.py`, motorul sig2 din lotul ET) înainte de orice rulare cu semn.
Prima etapă e doar puterea, fără semn (`mde_HF.json`).

**Unitatea:** bani, % din notional, net, o singură intrare.

## Verificarea registrului
- CN-H3: saltul de **VIX** (acțiuni) → short BTC 24h, sărit fără putere; HB: structura VIX, respins;
  ET: yen/HYG, respins; CN-H1/H2: DXY + randamentul pe 10 ani (nivelul dobânzii, nu volatilitatea ei), sărit.
- Volatilitatea implicită a **obligațiunilor** (MOVE) nu apare în niciun lot → idee nouă.

## Mecanismul și direcția (declarate dinainte)
MOVE ridicat / în salt = incertitudine asupra dobânzilor, colateralul (Treasuries) devine mai volatil, marjele cresc,
condițiile financiare se strâng → reducerea riscului se propagă la activele cu levier. → **SHORT BTC** în ambele
variante (salt și nivel).

## Date (gratuite)
- Yahoo `^MOVE`, închideri zilnice din 2017 (`.cache/lotHF/move.json`). BTCUSDT perpetual Binance (evkit).

## Regula
- Salt: x(D) = ln(MOVE(D)/MOVE(ziua anterioară)) (pauze ≤ 5 zile); ps(D) = percentila lui x față de 252 de zile
  anterioare (≥ 200).
- Nivel: pl(D) = percentila lui MOVE(D) față de 252 de zile anterioare (≥ 200).
- **H1:** ps ≥ 0,90 → **SHORT BTC 24h**, pauză 1 zi. **H2:** ps ≥ 0,90 → **SHORT BTC 72h**, pauză 3 zile.
- **H3:** pl ≥ 0,90 → **SHORT BTC 24h**, pauză 1 zi. **H4:** pl ≥ 0,90 → **SHORT BTC 72h**, pauză 3 zile.
- Intrarea la D+1 01:00 UTC.

## Null-uri, criterii
- Null B: motorul sig2. Null C: zile cu percentila (a variabilei ipotezei) între 0,3 și 0,7, potrivite pe
  randamentul BTC din ziua D.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 4), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HF.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 salt MOVE → short 24h | 183 | 3,22% | **1,38%** | **rulează** |
| H2 salt MOVE → short 72h | 166 | 6,64% | 2,98% | sărit, fără putere |
| H3 nivel MOVE ≥ p90 → short 24h | 289 | 4,21% | **1,43%** | **rulează** |
| H4 nivel MOVE ≥ p90 → short 72h | 134 | 6,69% | 3,34% | sărit, fără putere |

## Rezultat (`results_lotHF.json`, `run_HF.log`) — RESPINS
- H1, 24h: net **−0,28%** (p 0,24), brut −0,14%; față de null B −0,10% (p 0,67); 2 din 7 ani pozitivi.
- H3, 24h: net **−0,01%** (p 0,98), brut +0,13%; față de null B +0,05% (p 0,84); câștig 45%.
- 0 criterii de câștig pe orizontul primar. *Descriptiv, nu contează:* H3 pe 72h are +0,53% net (p 0,19) și
  +1,46% față de null C (p 0,0004), dar 72h pe nivel era H4, sărit fără putere înainte de rulare; nu bate null B
  (p 0,32), iar din 2023 e negativ în fiecare an → nu se păstrează. Contorul: +2.
