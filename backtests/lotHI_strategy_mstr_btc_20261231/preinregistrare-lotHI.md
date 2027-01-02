# Lot HI — preînregistrare: anunțurile de cumpărare BTC ale Strategy (MicroStrategy) → BTC (31 dec. 2026)

Înlocuitor ales de mine pentru ideea 2 a lui Mihai: TGA / ON RRP → BTC e **duplicat exact** al lotului FS (schimbarea pe
5 zile lucrătoare a TGA+RRP, percentile, injectare → long / drenare → short, 72h — respins), iar confirmarea FX a fost
sărită fără putere. Bilanțul Fed (WALCL) e săptămânal (prea puține evenimente) și FRED nu răspunde; am trecut la altă
clasă: **eveniment corporativ crypto-nativ**. Regulile sunt fixate aici și în cod (`lothi.py`) înainte de orice rulare cu semn.

**Unitatea:** bani, % din notional, net, o singură intrare.

## Verificarea registrului
Strategy / MSTR apare doar în GB (vânzările în lipsă pe acțiunile crypto, alt semnal) și FH (COIN → coș). Anunțurile de
cumpărare nu au fost testate → idee nouă.

## Mecanismul și direcția (declarate dinainte)
Narațiunea populară: „Saylor cumpără → BTC urcă" (cerere mare, semnal de încredere) → **LONG BTC**.
(Contra-ipoteza „s-a cumpărat deja în săptămâna trecută, vinde la știre" nu e rulată ca ipoteză separată.)

## Date (gratuite)
- Registrul public de pe strategy.com/ledger (132 de raportări din 10 aug. 2020 până pe 21 dec. 2026: data, BTC cumpărați,
  cost), citit în browser pe 31 dec. 2026 (`.cache/lotHI/ledger.txt`).
- Ora: acceptarea 8-K-ului din aceeași zi în EDGAR (`data.sec.gov/submissions`, public); dacă lipsește, 13:00 UTC (8:00 New York).
- BTCUSDT perpetual Binance.

## Regula
- Eveniment = raportare cu **≥ 100 BTC cumpărați** (126 de raportări; exclude 5 vânzări și o cumpărare de 3 BTC).
- Intrarea la prima oră fixă aflată la ≥ 30 de minute după acceptarea 8-K-ului (de obicei 13:00–14:00 UTC, luni).
- **H1:** **LONG 24h**, pauză 1 zi. **H2:** **LONG 72h**, pauză 3 zile.

## Null-uri, criterii
- Null B: motorul sig2 (același an, aceeași parte a EMA200; intrare la 14:00 UTC în zilele fără anunț).
- Null C: zile fără nicio raportare Strategy, potrivite pe randamentul BTC din ziua dinaintea intrării.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 2), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 2), nesemnat. Ce nu trece se sare și nu se numără.

Notă: descărcarea documentelor 8-K de pe www.sec.gov a fost refuzată (403 pentru clienții fără date de contact); nu am
insistat. Lista cumpărărilor vine din registrul Strategy, ora din indexul public data.sec.gov (care a răspuns).

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HI.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 cumpărare ≥ 100 BTC → long 24h | 122 | 3,41% | **1,65%** | **rulează** |
| H2 idem → long 72h | 122 | 4,74% | 2,29% | sărit, fără putere |

## Rezultat (`results_lotHI.json`, `run_HI.log`) — RESPINS
- H1, long 24h: net **−0,29%** (p 0,35), brut −0,15%; față de null B −0,21%; 0 condiții din 6.
- Nici „Saylor cumpără → BTC urcă", nici un efect semnificativ invers (vinde la știre). Descriptiv 72h: +0,19% (p 0,67). Contorul: +1.
