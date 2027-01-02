# Lot CV — preînregistrare: raportul volum perpetuu / volum spot, contra (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare (risc total alocat =
notionalul). Null-urile sunt în aceeași unitate.

## Verificarea registrului
- BN a testat șocul de volum al perpetuului singur; BC/BF/BI/CE au comparat volumul între burse (Upbit, Coinbase, Bybit,
  BtcTurk); CA a folosit raportul top traderi; funding-ul (carry, squeeze, F1/F2) măsoară prețul levierului, nu
  volumul lui.
- **Raportul dintre volumul pe perpetuu și volumul spot al aceleiași monede, pe Binance, nu s-a testat.** CV e nou și
  se socotește.

## Ideea
Când tranzacționarea pe levier crește brusc față de spot, mișcarea e condusă de speculatori care se pot lichida
(→ short). Când levierul dispare și rămâne doar spot, presiunea de vânzare forțată s-a terminat (→ long).

## Regula (fără privire în viitor)
- Ziua D (00:00–24:00 UTC), doar zile complete: 24 de bare orare pe perpetuu și 6 bare de 4h pe spot (perechea spot cu
  același simbol, cache-ul lotului CP; perpetuele cu prefix 1000/1M nu au pereche și lipsesc).
- x(D) = log(volumul perpetuului în USDT / volumul spot în USDT). z(D) = (x(D) − media pe D−30 … D−1) / abaterea
  standard (≥ 20 de zile valide).
- **H1:** z ≥ 2,5 → **SHORT**. **H2:** z ≤ −2,5 → **LONG**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**; 24h și 168h descriptive. Pauză de 3 zile pe monedă și
  ipoteză. Lichiditatea ≥ 10 mil. USDT/zi, costurile din evkit.
- Universul A ∪ seif, fereastra 1 mar. 2020 – 23 nov. 2026.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare ale aceleiași monede, din același an, la > 14 zile, de aceeași parte a
  EMA200 orare, același sens.
- **Null C (aceeași mișcare, raport normal):** zile ale aceleiași monede cu |z| < 1 și randament zilnic la cel mult 2 pp
  de cel din ziua D, la > 7 zile, până la 20, același sens. Separă raportul de mișcarea prețului.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferențele față de null B și față de
  null C pozitive cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%). Clusterele sunt zilele.
- Holm se raportează și pe contorul cumulat, **280** (conservator; contorul e 254 înainte de CV).

## Puterea testului
MDE 72h nesemnat (deff 3, Holm pe lot). **O ipoteză se rulează doar dacă MDE 72h ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | monede | zile (clustere) | σ 72h | MDE 72h deff 3 | decizie |
|---|---|---|---|---|---|---|
| H1 raport perp/spot sus → short | 3.985 | 335 | 1.383 | 12,8% | 1,08% | **rulează** |
| H2 raport perp/spot jos → long | 2.822 | 335 | 1.280 | 10,6% | 1,07% | **rulează** |

- Evenimente pe ani: H1 78 / 668 / 823 / 572 / 998 / 679 / 167 (2020–2026); H2 58 / 336 / 404 / 603 / 678 / 562 / 181.
- Null C există la 3.852 (H1) și 2.766 (H2) evenimente.
- Ambele au putere → rulează cu semn, Holm m = 2; contorul urcă de la 254 la 256.

## Rezultatul (rulare cu semn): RESPINSE AMBELE
| Ipoteza | n | net 72h | p | − null B | − null C | verdict |
|---|---|---|---|---|---|---|
| H1 raport sus → short | 3.985 | −0,25% | 0,50 | −0,12% (p 0,76) | −0,15% (p 0,69) | **RESPINS** |
| H2 raport jos → long | 2.822 | −0,68% | 0,04 | −0,18% (p 0,58) | −0,19% (p 0,57) | **RESPINS** |

- Brutul e zero în ambele sensuri (+0,02% / −0,41%), iar costul (0,27%) face netul negativ. Nici față de zilele cu
  aceeași mișcare de preț și raport normal (null C) nu apare vreo diferență: speculația pe levier, măsurată prin volum,
  nu spune nimic despre următoarele 1–7 zile.
- Contorul cumulat de ipoteze testate: 254 → **256**.
