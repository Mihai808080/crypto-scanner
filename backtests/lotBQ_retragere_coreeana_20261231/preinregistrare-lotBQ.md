# Lot BQ — preînregistrare: retragerea retailului coreean → LONG (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Ideea și relația cu BC
BC a testat doar coada de sus: un salt al ponderii Upbit în volum, urmat de un short la 72h. Rezultatul a fost
câștigător pe lot, dar neconfirmat. BQ testează **coada de jos, pe care BC nu a atins-o niciodată**:
- când ponderea coreeană scade anormal (retailul coreean pleacă), prețul ar fi temporar subevaluat;
- deci LONG 72h, mecanismul simetric.

Datele sunt aceleași ca la BC, dar evenimentele sunt altele (z ≤ −2,5 în loc de z ≥ 2,5), deci rezultatul lor nu a
fost văzut. BQ e o ipoteză nouă, socotită în contor, și **nu** confirmă BC.

## Regula (copie BC, alta e doar coada și sensul)
- v = log(volumul Upbit KRW în ziua UTC / volumul quote al perpetuei Binance). y = v − mediana zilei.
  z = standardizare pe 30 de zile anterioare.
- Verificarea „aceeași monedă” se face pe prima de preț, ±20%. Pragul de volum Upbit e același ca la BC.
- **Eveniment:** z ≤ −2,5 → **LONG** la D+1 01:00 UTC, **ieșire după 72h**, pauză de 3 zile. 24h se raportează
  descriptiv.
- Null B (regim) și null C (aceeași mișcare, pondere normală) sunt identice cu BC.
- Criteriile de câștigător sunt cele 6 obișnuite, cu media > 0 și p < 0,05. Holm cumulat se raportează separat,
  pe contorul **185** (conservator).

## Puterea testului
MDE 72h (deff 3, m = 2), doar din numărători și dispersie nesemnată. **Se rulează doar dacă MDE ≤ 2%.**

## Rezultatul etapei MDE: FĂRĂ PUTERE
- 183 de monede, **615 evenimente** (452 de zile-cluster), σ 72h 10,3%, **MDE 2,21% > 2%**.
- **BQ sărit**: etapa cu semn nu s-a rulat, iar contorul nu crește.
