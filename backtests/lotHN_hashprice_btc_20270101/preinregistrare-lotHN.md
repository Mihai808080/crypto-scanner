# Lot HN — preînregistrare: hashprice BTC pe 7 zile → BTC (1 ian. 2027)

Ideea 2 a lui Mihai din 1 ian. (seara). Regulile sunt fixate aici și în cod (`lothn.py`, motorul sig2 din lotul ET) înainte de
orice rulare cu semn. Prima etapă e doar puterea, fără semn (`mde_HN.json`).

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- **CM** (sărit, fără putere): scăderea hashrate-ului pe 7 zile → long 1 săptămână (80 ev.); ajustarea de dificultate ≤ −5%
  → long (13 ev.). **Ajustarea negativă mare de dificultate e deci duplicat al CM-H2** și nu se rerulează (tot ~13 ev.).
- Hashprice = venitul minerilor pe unitatea de hash (preț × (subvenție + comisioane) / dificultate). N-a fost testat; se numără.
- Suprapunerea (`dup_HN.json`, descriptiv): zilele cu hashprice extrem coincid cu extremele randamentului BTC pe 7 zile în
  41% (jos) / 51% (sus) din cazuri (Jaccard). Corelația schimbărilor pe 7 zile = 0,78: hashprice e în mare parte prețul,
  corectat cu dificultatea, comisioanele și înjumătățirea. Limitare declarată.

## Date (gratuite)
- Dificultatea zilnică: blockchain.info (cache lotCM); se ia ultima valoare publicată ≤ ziua D.
- Comisioanele zilnice BTC: Coin Metrics community `FeeTotNtv` (cache lotBT, doar rândurile `btc`).
- Subvenția: 12,5 BTC până la 11 mai 2020, 6,25 până la 20 apr. 2024, apoi 3,125.
- Prețul: închiderea BTCUSDT perp la 23:00 UTC.
- Corecție înainte de MDE: prima versiune amesteca rândurile ETH din cache-ul de comisioane (filtrul pe `asset` lipsea);
  s-a reparat înainte de orice număr de evenimente sau randament.

## Regula
- HP(D) = (144 × subvenția + comisioane(D)) × preț(D) / dificultate(D); x(D) = HP(D)/HP(D−7) − 1;
  p(D) = percentila lui x față de cele 365 de zile anterioare (≥ 250).
- **H1:** p ≤ 0,10 (scădere extremă, capitulare miner) → **LONG 72h**, pauză 3 zile.
- **H2:** p ≥ 0,90 (creștere extremă) → **SHORT 72h**, pauză 3 zile.
- **H3 / H4:** aceleași, **24h**, pauză 1 zi (declarate acum, înainte de MDE).
- Intrarea la D+1 01:00 UTC, din 1 dec. 2020.

## Null-uri, criterii
Null B (același an, aceeași parte a EMA200), null C (0,3 ≤ p ≤ 0,7, potrivit pe randamentul zilei D); 6 criterii sig2,
Holm m = 4 în lot, Holm cumulat pe M_CUM = 500.

## Poarta de putere
MDE pe orizontul primar ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HN.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 hashprice ≤ p10 → long 72h | 103 | 4,61% | 2,62% | sărit, fără putere |
| H2 hashprice ≥ p90 → short 72h | 99 | 4,82% | 2,80% | sărit, fără putere |
| H3 hashprice ≤ p10 → long 24h | 203 | 3,96% | **1,61%** | **rulează** |
| H4 hashprice ≥ p90 → short 24h | 199 | 2,90% | **1,19%** | **rulează** |

Se rulează H3 și H4 (Holm m = 4). Contorul urcă cu 2.

## Rezultat (etapa cu semn, `results_lotHN.json`, `run_HN.log`): RESPINS pe ambele
- **H3 (hashprice ≤ p10 → long 24h):** +0,02% net pe tranzacție (p 0,95), brut +0,16%; mediana 0; negativ fără primele 5%.
  Descriptiv 72h: −0,07%. Capitularea minerilor măsurată așa nu dă un rebound.
- **H4 (hashprice ≥ p90 → short 24h):** −0,22% (p 0,28).
