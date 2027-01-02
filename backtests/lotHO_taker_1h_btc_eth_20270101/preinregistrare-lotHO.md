# Lot HO — preînregistrare: dezechilibrul taker orar extrem pe BTC și ETH → revenire sau continuare, 4h / 24h (1 ian. 2027)

Ideea 1 a lui Mihai din 1 ian. (noaptea). Regulile sunt fixate aici și în cod (`lotho.py`, motorul orar `sigh.py` = logica lui
sig2 din lotul ET, mutată pe bare de 1h, sig2 neschimbat) înainte de orice rulare cu semn. Prima etapă e doar puterea (`mde_HO.json`).

**Unitatea:** bani, % din notional, perpetuele BTCUSDT și ETHUSDT Binance, net de comision 2 × 0,05%, slippage și funding real.
O singură intrare, tranzacțiile aceleiași monede nu se suprapun (pauza = orizontul).

## Verificarea registrului (înainte de MDE)
- **AW** = dezechilibrul taker **zilnic** pe cele 320 de perpetue nevăzute (jumătatea A), continuare 24h/72h — respins.
- **G** = absorbția pe 1h: taker extrem **cu prețul nemișcat și volum dublu**, contrarian, pe jumătatea A — respins.
- **CP/CQ** = divergențe CVD; **EZ** = taker Hyperliquid − Binance.
- Aici: BTC și ETH (nu fac parte din jumătatea A), bară de 1h, fără condiție de preț sau volum, ambele sensuri (revenire și
  continuare), 4h și 24h. Nu e duplicat; se numără. Legătura cu G e declarată: G a fost un subset contrarian, condiționat.

## Regula
- q(t) = taker_buy_quote / quote_vol al barei orare t; p(t) = percentila lui q(t) față de cele 720 de ore anterioare (≥ 500), fără t.
- **Cumpărare extremă:** p ≥ 0,90. **Vânzare extremă:** p ≤ 0,10 (decilele, fixate acum).
- Intrarea la open-ul barei următoare (semnalul e cunoscut la închiderea barei t).
- 8 ipoteze, BTC și ETH puse împreună în fiecare:

| | 4h (pauză 4h) | 24h (pauză 24h) |
|---|---|---|
| Cumpărare extremă → LONG (continuare) | H1 | H5 |
| Cumpărare extremă → SHORT (revenire) | H2 | H6 |
| Vânzare extremă → SHORT (continuare) | H3 | H7 |
| Vânzare extremă → LONG (revenire) | H4 | H8 |

- Continuarea și revenirea sunt aceleași evenimente cu semn opus; de aceea toate 8 intră în Holm (m = 8), ca să nu se aleagă
  sensul după rezultat.
- Fereastra: din 1 feb. 2020 până la 29 nov. 2026.

## Null-uri, criterii
- Null B: ore din același an, aceeași parte a EMA200 orare, la > 3 zile distanță (100 de extrageri).
- Null C: ore cu 0,3 ≤ p ≤ 0,7 și randamentul barei-semnal apropiat (banda max(0,25%, 25% din |r|)), la > 1 zi, până la 20.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 8 în lot, bate ≥ 95% din null B, diferențe față de null B și C cu
  p < 0,05, ≥ 2/3 din ani pozitivi, pozitiv fără primele 5%), plus Holm cumulat pe M_CUM = 500.
- Clusterele pentru erori standard: ziua calendaristică (BTC și ETH din aceeași zi sunt în același cluster).

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 8), nesemnat. Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HO.json`)
| Ipoteze | Evenimente (BTC + ETH) | zile-cluster | σ primar | MDE deff 3 (m = 8) | Decizie |
|---|---|---|---|---|---|
| H1 / H2 cumpărare extremă, 4h | 9.131 | 2.380 | 1,34% | **0,09%** | **rulează** |
| H3 / H4 vânzare extremă, 4h | 9.130 | 2.398 | 1,30% | **0,08%** | **rulează** |
| H5 / H6 cumpărare extremă, 24h | 3.469 | 2.185 | 3,47% | **0,37%** | **rulează** |
| H7 / H8 vânzare extremă, 24h | 3.540 | 2.224 | 3,48% | **0,36%** | **rulează** |

Toate 8 rulează (Holm m = 8). Contorul urcă cu 8. Costul dus-întors e 0,14%, deci la 4h brutul trebuie să-l depășească.

## Rezultat (etapa cu semn, `results_lotHO.json`, `run_HO.log`): RESPINS pe toate 8
Net pe tranzacție, pe orizontul primar (brut în paranteză; costul e 0,14%):

| | 4h | 24h |
|---|---|---|
| Cumpărare extremă → LONG (continuare) | H1 −0,12% (+0,02%) | H5 −0,00% (+0,14%), p 0,95 |
| Cumpărare extremă → SHORT (revenire) | H2 −0,16% (−0,02%) | H6 −0,28% (−0,14%) |
| Vânzare extremă → SHORT (continuare) | H3 −0,16% (−0,02%) | H7 −0,22% (−0,08%) |
| Vânzare extremă → LONG (revenire) | H4 −0,12% (+0,02%) | H8 −0,06% (+0,08%) |

- Brutul e practic zero pe 4h (±0,02%) și mic pe 24h (cel mult +0,14%, exact cât costul). Niciuna nu bate null-ul de regim (B).
- „holm_cum: True" din fișier marchează medii **negative** semnificative (pierderea costului), nu un câștig.
- H3/H7 (continuarea după vânzare extremă) bat null-ul C cu 0,04–0,15% (p 0,02–0,03), dar rămân negative net și sub null B.
- Concluzie: pe BTC și ETH, o oră cu agresiune taker extremă nu spune nimic util despre următoarele 4h sau 24h, în niciun sens.
