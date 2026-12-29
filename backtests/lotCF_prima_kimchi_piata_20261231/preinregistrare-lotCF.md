# Lot CF — preînregistrare: prima coreeană la nivelul pieței („kimchi premium”) (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
- AZ a testat prima **idiosincratică** a fiecărei monede pe Upbit, după ce a scăzut mediana zilei. Scăderea medianei
  elimină exact prima comună („kimchi”), deci componenta de piață n-a fost testată niciodată.
- BC (singurul candidat) folosește volumul coreean pe monedă, nu prețul.
- CF e o ipoteză nouă și se socotește în contor.

## Ideea (legată de mecanismul BC)
Coreea are control de capital, deci arbitrajul cu restul lumii e lent. Când retailul coreean intră în manie, BTC și
ETH ajung mai scumpe în Coreea decât în restul lumii: prima „kimchi” crește. Dacă BC prinde mania pe monede
individuale, prima comună ar trebui să prindă mania la nivelul întregii piețe. Ipoteza: după o zi cu prima
coreeană anormal de mare, piața **scade** în următoarele 24h.

## Datele
- Upbit, lumânări zilnice KRW-BTC și KRW-ETH (cache-ul din AZ/BC, zi UTC 00:00–24:00).
- Perpetuele Binance BTCUSDT și ETHUSDT (evkit), prețul de la sfârșitul zilei = open la D+1 00:00 UTC.
- Cursul USD/KRW = EUR/KRW ÷ EUR/USD, cursurile de referință BCE (zile lucrătoare, ora 14:15 CET). În weekend și în
  zilele libere se păstrează ultimul curs publicat, care e cunoscut la momentul semnalului. (FRED nu a fost accesibil.)

## Semnalul (fără privire în viitor)
- P_X(D) = ln(închiderea Upbit KRW-X în ziua D / (prețul Binance X la D+1 00:00 × USD/KRW)), pentru X = BTC, ETH.
- K(D) = media lui P_BTC(D) și P_ETH(D): prima coreeană de piață.
- p(D) = proporția din cele 90 de zile anterioare (minimum 60 valide) cu K < K(D).
- **Eveniment:** p(D) ≥ 0,90, cu pauză de 1 zi.
- **H1:** **SHORT BTC** (BTCUSDT), intrare la D+1 01:00 UTC, **ieșire după 24h (primar)**; 72h descriptiv.
- **H2:** **SHORT pe coșul egal ponderat** al perpetuelor A∪B (aceleași date ca la BZ: lichiditate ≥ 10M, minimum 50 de
  monede), intrare la D+1 00:00 UTC, ieșire după 24h.
- Fereastra: 1 mar. 2020 – 23 nov. 2026 (coșul din 2021).

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, cu BTC de aceeași parte a
  EMA200 orare, aceeași direcție și aceleași ore.
- **Null C (potrivit):** până la 20 de zile cu primă normală (0,25 ≤ p ≤ 0,75), la mai mult de 7 zile distanță, cu
  randamentul zilei D apropiat (BTC pentru H1, coșul pentru H2; bandă max(1%, 25% din |ret|)), aceeași direcție.

## Criterii, contor
- Cele 6 condiții, Holm pe 2 în lot. Holm cumulat pe **215** (conservator; contorul real e 199 înainte de CF).

## Puterea testului
MDE 24h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
- Verificarea semnalului (nesemnat): K = +16,3% pe 5 apr. 2021 și +6,9% pe 10 mar. 2024 (perioadele cunoscute de
  manie coreeană), ~0–2% în rest. 2.526 de zile cu primă, 2.466 cu percentilă.
| Ipoteza | evenimente | σ 24h | MDE 24h (deff 3, m = 2) | decizie |
|---|---|---|---|---|
| H1 short BTC | 374 (2020–2026, 37–86 pe an) | 4,0% | 1,11% | se rulează |
| H2 short coș A∪B | 307 (2021–2026) | 5,5% | 1,68% | se rulează |

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 short BTC | 374 | −0,14% | 0,52 | +0,15% (p 0,46) | +0,34% (p 0,09) | 4/7 | −0,65% | **RESPINS** |
| H2 short coș | 307 | −0,25% | 0,43 | +0,08% (p 0,80) | +0,25% (p 0,44) | 3/6 | −1,01% | **RESPINS** |

- Brutul e 0,00% / +0,01%: o primă coreeană anormal de mare nu anunță scăderea pieței nici în 24h, nici în 72h
  (BTC −0,41%, descriptiv).
- Pentru BC: mania coreeană la nivelul întregii piețe nu face ce face pe monede individuale. Efectul BC rămâne
  specific volumului Upbit pe monedă și neconfirmat.
- Contorul cumulat de ipoteze testate: 199 → **201**.
