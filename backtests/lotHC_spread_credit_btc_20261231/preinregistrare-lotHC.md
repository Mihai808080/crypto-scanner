# Lot HC — preînregistrare: spread-ul de credit HYG/LQD → BTC 24h / 72h (31 dec. 2026)

Regulile sunt fixate aici și în cod (`lothc.py`, motorul sig2 din lotul ET) înainte de orice rulare cu semn.
Prima etapă e doar puterea, fără semn (`mde_HC.json`).

**Unitatea:** bani, % din notional, net, o singură intrare (motorul sig2).

## Verificarea registrului
- ET-H2: HYG singur cade brusc (p ≤ 0,10) → short BTC 24h — **respins** (−0,44%).
- HYG/LQD izolează spread-ul de credit (high-yield față de investment-grade) de mișcarea dobânzilor; partea de
  îngustare → long nu a fost testată.
- **Regula de duplicat, fixată înainte:** dacă zilele-eveniment de lărgire (H1) se suprapun cu zilele-eveniment ET-H2
  în proporție Jaccard ≥ 0,50 (pe 2019–2026), H1 și H2 sunt **duplicat de familie ET** → sărite, nenumărate. H3/H4
  (îngustare → long) rămân oricum.

## Mecanismul și direcția (declarate dinainte)
- Lărgirea spread-ului = stres de credit, finanțarea riscului se scumpește → **SHORT BTC**.
- Îngustarea = apetit de risc, condiții financiare mai relaxate → **LONG BTC**.

## Date (gratuite)
- Yahoo, bare zilnice din 2017: `HYG`, `LQD`, prețuri ajustate pentru dividende (`.cache/lotHC/`).
- BTCUSDT perpetual Binance (evkit), din sept. 2019.

## Regula
- x(D) = ln(HYG_adj/LQD_adj)(D) − ln(HYG_adj/LQD_adj)(ziua de tranzacționare anterioară) (pauze ≤ 5 zile).
- p(D) = percentila lui x față de cele 252 de zile anterioare (≥ 200).
- **H1:** p ≤ 0,10 → **SHORT BTC 24h**, pauză 1 zi. **H2:** ca H1, **72h**, pauză 3 zile.
- **H3:** p ≥ 0,90 → **LONG BTC 24h**, pauză 1 zi. **H4:** ca H3, **72h**, pauză 3 zile.
- Intrarea la D+1 01:00 UTC.

## Null-uri, criterii
- Null B: motorul sig2. Null C: zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul BTC din ziua D.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 4), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără.

## Verificarea de duplicat (`dup_HC.json`)
Jaccard zile H1 vs ET-H2 = **0,21** (204 vs 200 de zile, 71 comune) < 0,50 → nu e duplicat; H1/H2 rămân.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HC.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 lărgire → short 24h | 176 | 2,88% | **1,25%** | **rulează** |
| H2 lărgire → short 72h | 146 | 6,88% | 3,29% | sărit, fără putere |
| H3 îngustare → long 24h | 159 | 5,05% | 2,32% | sărit, fără putere |
| H4 îngustare → long 72h | 131 | 6,10% | 3,08% | sărit, fără putere |

## Rezultat (`results_lotHC.json`, `run_HC.log`) — RESPINS
- H1, 24h: net **−0,41%** (p 0,058), brut −0,27% (BTC urcă ușor după lărgire, nu scade); față de null B −0,17%
  (p 0,45) → nimic peste regim; față de null C −0,10%; câștig 42%; 1 din 7 ani pozitivi. 72h descriptiv: −0,36%.
- Semnul opus nu e semnificativ (p > 0,05) și nu se distinge de null B → nu cere confirmare. Contorul: +1.
