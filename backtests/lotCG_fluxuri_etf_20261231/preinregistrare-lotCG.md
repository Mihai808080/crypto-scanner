# Lot CG — preînregistrare: fluxurile nete zilnice ale ETF-urilor spot BTC, cu o zi întârziere (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
Nicio ipoteză testată (registru, loturile A–CF, runda „ochi noi” din 22 dec.) nu folosește fluxurile ETF. BX a
folosit fluxurile on-chain spre burse, care sunt altă sursă. Ideea vine de la Mihai (31 dec.) și se socotește în
contor.

## Datele
- TFTC „US Spot Bitcoin ETF Daily Flows” (`tftc.io/bitcoin-etf-flows/data.json`, CC BY 4.0; cifrele vin de la
  SoSoValue și, pentru istoricul pe fonduri, de la Farside). Un rând pe sesiune de bursă americană din 11 ian. 2024,
  câmpul `netFlowUsd` (totalul zilei). Farside nu acceptă cereri automate.
- ETF-uri spot ETH: nu există o sursă gratuită descărcabilă, deci nu se testează.
- BTCUSDT perpetual Binance (evkit).

## Semnalul (fără privire în viitor)
- F(D) = fluxul net total în USD în sesiunea americană D. Se publică seara sau noaptea după închidere, deci e
  sigur cunoscut în D+1 la 14:00 UTC.
- p(D) = proporția din cele 60 de sesiuni anterioare (minimum 40) cu F < F(D).
- **H1:** p(D) ≥ 0,90 (intrări mari) → **LONG BTC**. **H2:** p(D) ≤ 0,10 (ieșiri mari) → **SHORT BTC**.
- Intrarea e la D+1 14:00 UTC (ziua calendaristică următoare, inclusiv în weekend), **ieșirea după 24h
  (primar)**; 72h descriptiv. Pauza e de 1 sesiune. Fereastra: din 11 mar. 2024 (după încălzire) până pe
  23 nov. 2026.

## Null-uri
- **Null B (regim):** 100 de sesiuni aleatoare din același an, la mai mult de 14 zile distanță, cu BTC de aceeași parte
  a EMA200 orare, aceeași direcție și aceeași oră de intrare.
- **Null C (potrivit):** până la 20 de sesiuni cu flux normal (0,25 ≤ p ≤ 0,75), la mai mult de 7 zile distanță,
  cu randamentul BTC în ziua D (00:00–24:00 UTC) apropiat (bandă max(1%, 25% din |ret|)), aceeași direcție.
  Fluxurile urmează prețul din aceeași zi, iar null C separă informația fluxului de cea a mișcării.

## Criterii, contor
- Cele 6 condiții, Holm pe 2 în lot. Holm cumulat pe **220** (conservator; contorul real e 201 înainte de CG).

## Puterea testului
MDE 24h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
| Ipoteza | evenimente (2024 / 2025 / 2026) | σ 24h | MDE 24h | decizie |
|---|---|---|---|---|
| H1 intrări mari → long | 90 (31 / 27 / 32) | 2,0% | 1,11% | se rulează |
| H2 ieșiri mari → short | 91 (29 / 31 / 31) | 2,3% | 1,27% | se rulează |
- 719 sesiuni cu percentilă. Fiecare an are ≥ 27 de evenimente, deci criteriul „ani pozitivi” se judecă pe 3 ani.

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 intrări mari → long | 90 | +0,14% | 0,49 | +0,37% (p 0,08) | +0,50% (p 0,014) | 2/3 | −0,15% | **RESPINS** (neconcludent) |
| H2 ieșiri mari → short | 91 | +0,02% | 0,92 | +0,28% (p 0,23) | +0,15% (p 0,51) | 2/3 | −0,27% | **RESPINS** |

- H1 bate null B (percentila 96%) și null C (p 0,014), dar câștigul net e mic, nesemnificativ și dispare fără
  primele 5% din tranzacții. Pe 72h (descriptiv) e +0,47% (p 0,32). Intrările mari în ETF nu sunt un semnal
  tranzacționabil a doua zi.
- Contorul cumulat de ipoteze testate: 201 → **203**.
