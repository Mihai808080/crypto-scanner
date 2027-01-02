# Lot HR — preînregistrare: cascada de lichidare / capitularea orară pe BTC și ETH → revenire sau continuare, 4h / 24h (1 ian. 2027)

Ideea 2 a lui Mihai din 1 ian. (a doua listă). Regulile sunt fixate aici și în cod (`lothr.py`, motorul orar `sigh.py` din lotul HO,
neschimbat) înainte de orice rulare cu semn. Prima etapă e doar puterea (`mde_HR.json`).

**Unitatea:** bani, % din notional, perpetuele BTCUSDT și ETHUSDT Binance, net de comision 2 × 0,05%, slippage și funding real.
O singură intrare, tranzacțiile aceleiași monede nu se suprapun (pauza = orizontul).

## Verificarea registrului (înainte de MDE), pentru toate cele 3 idei
- **Ideea 1 (prima Coinbase extremă, BTC 1h, continuare vs revenire, 4h/24h) = duplicat al lui GV → sărită, nenumărată.**
  GV a testat exact prima orară Coinbase BTC-USD / Binance spot în coada extremă (z pe 7 zile, |z| ≥ 2, ambele cozi) pe 4h și 24h,
  în sensul continuării. Revenirea e același set de evenimente cu semn opus: brutul continuării a fost +0,09% / +0,11% (4h) și
  +0,23% / +0,20% (24h), deci revenirea are brut **negativ** (−0,09% … −0,23%) și net −0,23% … −0,37% înainte de orice test.
  Decila în locul pragului |z| ≥ 2 e doar o variație de prag a aceluiași eveniment. (BB, cu z pe 30 de zile, nu avusese putere.)
- **Ideea 3 (pinning la max-pain / strike-ul cu OI maxim la expirarea Deribit) = fără date → sărită, nenumărată.**
  Registrul o are deja („Pinning la max-pain — fără date”): Deribit nu dă open interest istoric pe strike (API-ul public dă doar
  instantaneul curent), arhiva publică de opțiuni Binance acoperă ~5 luni (~20 de expirări săptămânale, fără putere), iar sursele
  istorice complete (Tardis etc.) sunt plătite. Efectul de calendar al expirării e deja testat (DO, respins).
- **Ideea 2 (acest lot)** față de loturile apropiate:
  - **EY** = lichidări **zilnice** agregate (Coinalyze) pe BTC/ETH, revenire 24h — respins. **EV** = lichidări zilnice pe 447 de monede.
  - **FA** = șocul de volatilitate intraday ca regim pentru revenire (zilnic, transversal).
  - **G** = absorbția pe 1h (taker extrem cu preț plat), contrarian, jumătatea A. **HO** = taker orar extrem, fără condiție de OI.
  - **HP** = salt de OI cu preț plat pe 4h (OI în **creștere**).
  - Aici: bara de **1h** cu **umbră lungă + volum extrem + scădere de OI în aceeași oră** (semnătura unei cascade de lichidări),
    pe BTC și ETH. Nu e duplicat; se numără.

## Regula
- Bara orară t: range = h − l; umbra de jos = min(o, c) − l; umbra de sus = h − max(o, c).
- pV(t) = percentila volumului în dolari al barei t față de cele 720 de ore anterioare (≥ 500), fără t.
- OI în monede = OI în dolari (arhiva metrics Binance, ultima valoare din ora t) / închiderea barei t;
  dOI(t) = OI(t) / OI(t − 1h) − 1; pO(t) = percentila lui dOI față de cele 720 de ore anterioare (≥ 500).
- **Cascadă:** pV ≥ 0,90 **și** pO ≤ 0,10 **și** dOI < 0 (volum în decila de sus, OI în decila de jos a schimbărilor).
  - **JOS** (lichidări long, capitulare): umbra de jos ≥ 50% din range.
  - **SUS** (lichidări short, squeeze): umbra de sus ≥ 50% din range.
- Intrarea la open-ul barei următoare (totul e cunoscut la închiderea barei t).
- 8 ipoteze, BTC și ETH puse împreună în fiecare:

| | 4h (pauză 4h) | 24h (pauză 24h) |
|---|---|---|
| JOS → LONG (revenire) | H1 | H5 |
| JOS → SHORT (continuare) | H2 | H6 |
| SUS → SHORT (revenire) | H3 | H7 |
| SUS → LONG (continuare) | H4 | H8 |

- Revenirea și continuarea sunt aceleași evenimente cu semn opus; toate 8 intră în Holm (m = 8), ca sensul să nu fie ales după rezultat.
- Fereastra: din 1 ian. 2022 (OI orar există din dec. 2021) până la 29 nov. 2026.

## Null-uri, criterii
- Null B: ore din același an, aceeași parte a EMA200 orare, la > 3 zile distanță (100 de extrageri).
- Null C: ore normale (0,3 ≤ pV ≤ 0,7 și 0,3 ≤ pO ≤ 0,7) cu randamentul barei-semnal apropiat (banda max(0,25%, 25% din |r|)),
  la > 1 zi, până la 20. Separă cascada de simpla mișcare a barei.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 8 în lot cu media > 0, bate ≥ 95% din null B, diferențe față de null B și C cu
  p < 0,05, ≥ 2/3 din ani pozitivi, pozitiv fără primele 5%), plus Holm cumulat pe M_CUM = 500 pentru „păstrat pentru 4 ianuarie”.
- Clusterele pentru erori standard: ziua calendaristică.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 8), nesemnat. Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HR.json`)
| Ipoteze | Evenimente (BTC + ETH) | zile-cluster | σ primar | MDE deff 3 (m = 8) | Decizie |
|---|---|---|---|---|---|
| H1 / H2 JOS, 4h | 625 (315 + 310) | 424 | 1,78% | **0,44%** | **rulează** |
| H3 / H4 SUS, 4h | 235 (129 + 106) | 184 | 1,75% | **0,71%** | **rulează** |
| H5 / H6 JOS, 24h | 514 (252 + 262) | 399 | 3,36% | **0,92%** | **rulează** |
| H7 / H8 SUS, 24h | 217 (121 + 96) | 181 | 3,57% | **1,50%** | **rulează** |

Toate 8 rulează (Holm m = 8). Contorul urcă cu 8: 459 → **467**. Ideile 1 și 3 nu se numără (duplicat / fără date).

## Rezultat (etapa cu semn, `results_lotHR.json`, `run_HR.log`): RESPINS pe toate 8
Net pe tranzacție, pe orizontul primar (brut în paranteză; costul e 0,14%):

| | 4h | 24h |
|---|---|---|
| JOS → LONG (revenire) | H1 −0,09% (+0,05%), p 0,23 | H5 −0,05% (+0,09%), p 0,77 |
| JOS → SHORT (continuare) | H2 −0,19% (−0,05%) | H6 −0,23% (−0,09%) |
| SUS → SHORT (revenire) | H3 −0,19% (−0,05%) | H7 −0,24% (−0,10%) |
| SUS → LONG (continuare) | H4 −0,09% (+0,05%) | H8 −0,04% (+0,10%) |

- Brutul e ±0,05% pe 4h și ±0,10% pe 24h, sub costul de 0,14%. Niciuna nu bate null-ul de regim (B) sau null-ul C cu p < 0,05.
- Brutul ușor pozitiv al ambelor LONG-uri (după capitulare și după squeeze) e deriva generală a pieței: față de null B e ≈ 0.
- Descriptiv: JOS → LONG ținut 24h cu pauză 4h (nu e o ipoteză) face +0,12% net, p 0,52, iar mediana e 0 și fără primele 5% e −0,34%.
- Concluzie: pe BTC și ETH, o oră cu umbră lungă, volum extrem și OI în scădere nu dă un sens tranzacționabil după costuri.
