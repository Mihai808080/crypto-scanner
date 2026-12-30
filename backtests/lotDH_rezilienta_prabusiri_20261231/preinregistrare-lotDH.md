# Lot DH — preînregistrare: reziliența în zilele de prăbușire a pieței (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- Beta mic (CD), lead-lag pe beta și „ziua extremă” (mișcarea proprie a monedei) n-au condiționat pe **zilele în care cade
  toată piața**.
- CZ a condiționat pe dispersie, nu pe direcția pieței.
- Nimic n-a testat dacă monedele care rezistă unei prăbușiri (forța relativă la stres) continuă, sau dacă cele lovite cel
  mai tare revin. DH e nou și se socotește.

## Regula (fără privire în viitor)
- r(i, D) = open(D+1) / open(D) − 1, la 00:00 UTC, pe perpetue lichide (cache-ul zilnic al lotului CZ, ≥ 50 de monede).
- **Ziua de prăbușire:** mediana transversală a lui r(i, D) ≤ **−5%**. Numărătoarea nesemnată dă 266 de zile.
- Decile după r(i, D) în ziua de prăbușire.
- **H1:** decila de sus (au scăzut cel mai puțin) → **LONG**.
- **H2:** decila de jos (au scăzut cel mai mult) → **LONG** (revenire).
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**; 24h e descriptiv. Pauză de 3 zile pe monedă și ipoteză.
  Costurile vin din evkit.

## Null-uri, criterii, contor, putere
- **Null B:** 100 de zile aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200, același sens.
- **Null C:** decilele 5–6 în aceeași zi de prăbușire, același sens. Separă poziția în clasament de revenirea generală a
  pieței.
- Câștigător = toate 6 (Holm m = 2). Holm cumulat pe **280** (contorul e 273 înainte de DH). Clusterele sunt zilele.
- **Poarta:** MDE 72h ≤ 2% în ambele variante.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 2.118 zile cu ≥ 50 de monede, dintre care **266 de zile de prăbușire**.

| Ipoteza | evenimente | zile | σ 72h | MDE deff 3 | MDE clustere (zile) | decizie |
|---|---|---|---|---|---|---|
| H1 au scăzut cel mai puțin → long | 2.992 | 266 | 16,2% | 1,58% | 1,90% | **rulează** |
| H2 au scăzut cel mai mult → long | 3.265 | 266 | 16,9% | 1,57% | **2,21%** | **sărită** (> 2%) |

- Rulează doar H1, cu Holm în lot tot pe m = 2. Contorul urcă de la 273 la 274.

## Rezultat (rulare cu semn, după publicarea etapei de putere): H1 RESPINS
| H1 au scăzut cel mai puțin → long | 24h | **72h (primar)** |
|---|---|---|
| net / tranzacție | −0,35% (p 0,35) | **−0,30%** (p 0,59) |
| brut / cost | −0,09% / 0,26% | −0,04% / 0,26% |
| față de null B | −0,11% (p 0,77) | −0,04% (p 0,94) |
| față de null C (decilele 5–6, aceeași zi) | −0,18% (p 0,41) | −0,38% (p 0,27) |
| fără primele 5% | −1,76% | −2,64% |

- Anii la 72h: 2021 +1,69%, 2022 −2,05%, 2023 +1,60%, 2024 −0,64%, 2025 −0,69%, 2026 −1,45%. Niciun criteriu de
  câștigător nu e îndeplinit.
- Concluzie: rezistența într-o zi de prăbușire nu prezice nimic. Monedele care au rezistat se descurcă puțin mai rău decât
  mijlocul clasamentului.
