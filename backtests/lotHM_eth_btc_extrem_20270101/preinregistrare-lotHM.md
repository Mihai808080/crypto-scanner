# Lot HM — preînregistrare: raportul ETH/BTC la extrem → pereche ETH/BTC, contrarian (1 ian. 2027)

Ideea 1 a lui Mihai din 1 ian. (seara). Regulile sunt fixate aici și în cod (`lothm.py`) înainte de orice rulare cu semn.
Prima etapă e doar puterea, fără semn (`mde_HM.json`).

**Unitatea:** bani, % din capitalul total alocat, jumătate pe fiecare picior (perpetue ETHUSDT și BTCUSDT Binance), net de
comision, slippage și funding real pe ambele picioare (clasa `Pair` din lotul EQ, neschimbată). O singură intrare.

## Verificarea registrului
- „Raportul ETH/BTC (trend pe pereche)" a fost sărit fără putere ca strategie de trend zilnic (MDE pe zi). Aici e alt design:
  un studiu de eveniment pe **nivelul extrem** al raportului, contrarian, 72h.
- **EQ** a tranzacționat aceeași pereche, dar după spread-ul de volatilitate implicită DVOL (alt semnal). **CL** = dominanța
  BTC față de un coș de alts. Nu e duplicat, se numără.

## Direcția (fixată acum; Mihai a lăsat „sau invers" deschis)
Revenire la medie: raportul foarte jos față de ultimul an → ETH e „ieftin" relativ → **LONG ETH / SHORT BTC**; foarte sus
→ **SHORT ETH / LONG BTC**. Continuarea nu se testează (ar fi a doua încercare pe aceleași date).

## Regula
- r(D) = ETHUSDT / BTCUSDT la închiderea barei de 23:00 UTC a zilei D.
- p(D) = percentila lui r(D) față de cele 365 de zile anterioare (≥ 250), fără ziua D.
- **H1:** p ≤ 0,05 → LONG ETH / SHORT BTC **72h** (pauză 3 zile). **H2:** p ≥ 0,95 → SHORT ETH / LONG BTC **72h** (pauză 3 zile).
- **H3 / H4:** aceleași praguri, **24h**, pauză 1 zi (declarate acum, înainte de MDE, ca în HH/HL).
- Intrarea la D+1 01:00 UTC, din 1 dec. 2020 (primul an complet de istoric ETHUSDT perp) până la finalul datelor.

## Null-uri, criterii
- Null B: zile din același an, aceeași parte a EMA200 a raportului (motorul sig2). Null C: zile cu 0,3 ≤ p ≤ 0,7, potrivite
  pe randamentul zilei D al raportului.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 4 în lot), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere
MDE pe orizontul primar ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.

## Limitare
ETH/BTC a scăzut aproape continuu din 2022; nivelul „jos pe un an" apare des în acest trend, deci H1 are multe
evenimente într-un singur regim. Null B (același an, aceeași parte a EMA200) controlează asta.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HM.json`)
| Ipoteză | Evenimente | σ primar (pereche) | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 ETH/BTC ≤ p5 → long ETH / short BTC 72h | 155 (2022–2025) | 2,19% | **1,02%** | **rulează** |
| H2 ETH/BTC ≥ p95 → short ETH / long BTC 72h | 48 (43 în 2021) | 3,74% | 3,12% | sărit, fără putere |
| H3 ETH/BTC ≤ p5 → long ETH / short BTC 24h | 428 | 1,14% | **0,32%** | **rulează** |
| H4 ETH/BTC ≥ p95 → short ETH / long BTC 24h | 121 (113 în 2021) | 2,22% | **1,17%** | **rulează** |

Se rulează H1, H3, H4 (Holm m = 4). Contorul urcă cu 3.

## Rezultat (etapa cu semn, `results_lotHM.json`, `run_HM.log`): RESPINS pe toate trei
- **H1 (≤ p5 → long ETH / short BTC 72h):** −0,11% net pe tranzacție (p 0,53), brut +0,03%; nu bate null B / C.
- **H3 (la fel, 24h):** −0,15% (p 0,009), dar brutul e −0,01%: pierderea e doar costul, nu un semn opus de tranzacționat.
- **H4 (≥ p95 → short ETH / long BTC 24h):** −0,22% (p 0,28); 113 din 121 de evenimente sunt în 2021.
- Concluzie: nivelul extrem al ETH/BTC pe un an nu prezice revenirea; în 2022–2025 ETH a continuat să piardă față de BTC.
- În 2026 raportul n-a atins niciun extrem (percentila între 0,06 și 0,77).
