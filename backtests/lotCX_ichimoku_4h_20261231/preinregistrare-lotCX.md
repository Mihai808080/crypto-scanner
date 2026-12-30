# Lot CX — preînregistrare: Ichimoku pe 4h, regula clasică publică (31 dec. 2026)

**Unitatea:** bani, % din notional per tranzacție (o poziție egală, fără stop: riscul alocat = notionalul), net de
comision, slippage și funding real.

## Verificarea registrului și sursa
- Ichimoku nu apare nicăieri în registru, în loturi sau în istoricul git. Trendurile testate până acum: Donchian/Turtle
  (T1–T3, M01–M02), încrucișări EMA (T4, T7, T8, M06–M08), Supertrend (M03–M04), PSAR (M09), ADX (M10), Gaussian Channel
  (CR, sărit).
- Ideea vine din videoclipul Gaussian Channel (Michael Automates), unde e numită ca strategia lui pe 4h. Regula lui
  exactă e plătită, deci testez **regula clasică publică** (Hosoda), fără nicio alegere de parametri: 9 / 26 / 52,
  deplasare 26.

## Regula (fără privire în viitor)
- Bare de 4h complete, aliniate la 00/04/…/20 UTC, din lumânările orare ale perpetuului.
- Tenkan = (max 9 + min 9) / 2; Kijun = (max 26 + min 26) / 2; Senkou A = (Tenkan + Kijun) / 2 și Senkou B =
  (max 52 + min 52) / 2, ambele deplasate 26 de bare. Norul vizibil la bara i e cel calculat la i − 26.
- **Long:** la închiderea barei i: close > vârful norului, Tenkan > Kijun și close > close(i − 26) (Chikou deasupra
  prețului). Intrarea e la deschiderea barei i + 1. **Ieșirea:** la deschiderea barei de după prima închidere sub Kijun.
- **Short (oglinda):** close sub baza norului, Tenkan < Kijun, close < close(i − 26); ieșirea după prima închidere peste
  Kijun.
- **Filtrul EMA200 (comparația):** long la deschiderea de după o închidere peste EMA200 pe 4h, ieșire după o închidere
  sub.
- Încălzire 300 de bare. Lichiditatea ≥ 10 mil. USDT/zi la intrare, costurile din evkit (comision 0,05% pe parte și
  slippage după lichiditate), funding real. Fereastra 1 mar. 2020 – 29 nov. 2026, universul A și seiful separat
  (fără supraviețuire, fără monedele mari), raportat și fără top 5%, pe ani.

## Ipoteze
- **H1:** Ichimoku long-only, media netă per tranzacție > 0.
- **H2 (decisivă):** diferența zilnică pe zi-monedă (P&L Ichimoku long − P&L EMA200 long, aceleași costuri) > 0.
  Dacă Ichimoku nu bate EMA200, nu aduce nimic.
- **H3:** Ichimoku long + short, media netă per tranzacție > 0.

## Null, criterii, contor
- **Null B:** 50 de intrări aleatoare ale aceleiași monede, același an, aceeași parte a EMA200, aceeași direcție și
  aceeași durată, la > 14 zile.
- Holm pe 3 în lot, pe jumătatea A; seiful e confirmarea. Holm se raportează și pe contorul cumulat, **280**
  (conservator; contorul e 256 înainte de CX).

## Puterea testului (ca la CR)
- H1/H3: MDE per tranzacție nesemnat (deff 3, Holm pe 3) ≤ **2%**. H2: MDE pe zi-monedă ≤ **0,03%**.
- O ipoteză rulează doar dacă trece poarta pe ambele jumătăți.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | jumătatea | tranzacții | monede | σ | MDE | poarta | decizie |
|---|---|---|---|---|---|---|---|
| H1 long-only | A | 23.705 | 291 | 10,7% | 0,39% | 2% | rulează |
| H1 long-only | seif | 19.832 | 258 | 14,0% | 0,56% | 2% | rulează |
| H2 pereche contra EMA200 | A | 73.418 zile-monedă | — | 5,1% | 0,106% | 0,03% | **sărită** |
| H2 pereche contra EMA200 | seif | 62.729 zile-monedă | — | 5,0% | 0,111% | 0,03% | **sărită** |
| H3 long + short | A | 50.005 | 299 | 9,5% | 0,24% | 2% | rulează |
| H3 long + short | seif | 42.321 | 265 | 11,3% | 0,31% | 2% | rulează |

- H1 și H3 rulează cu semn (Holm pe 3 rămâne, cum s-a preînregistrat); contorul urcă de la 256 la 258. H2 e sărită: nu
  putem spune dacă Ichimoku bate EMA200, doar dacă face bani singur.
- Corecție înainte de prima cifră: prima rulare a etapei de putere s-a oprit cu o eroare când ieșirea cădea pe ultima bară
  din date (codul copiat din CR nu o întâlnise pe bare zilnice). Tranzacția se închide acum la ultima deschidere
  disponibilă. Nicio cifră cu semn nu s-a văzut.

## Rezultatul (rulare cu semn): RESPINSE AMBELE
| Ipoteza | jumătatea | tranzacții | net / tranzacție | p | brut | cost | − null B | ani + | fără top 5% |
|---|---|---|---|---|---|---|---|---|---|
| H1 long-only | A | 23.705 | **−0,32%** | 0,009 | −0,01% | 0,27% | +0,11% (p 0,39) | 3/7 | −1,91% |
| H1 long-only | seif | 19.832 | −0,20% | 0,19 | +0,09% | 0,27% | +0,27% (p 0,10) | 4/7 | −1,93% |
| H3 long + short | A | 50.005 | −0,14% | 0,16 | +0,16% | 0,27% | +0,13% (p 0,20) | 4/7 | −1,59% |
| H3 long + short | seif | 42.321 | −0,10% | 0,31 | +0,19% | 0,27% | +0,23% (p 0,03) | 3/7 | −1,62% |

- Regula clasică pe 4h intră și iese foarte des: durata mediană e de 3–4 bare (12–16 ore), doar 31–34% din tranzacții
  câștigă, iar brutul (−0,01 … +0,19%) nu acoperă costul dus-întors de 0,27%. Long-only pe jumătatea A e chiar
  semnificativ negativ (Holm în lot trece, dar în sensul greșit).
- Comparația descriptivă cu filtrul EMA200 pe 4h (aceleași costuri): +0,03% (A) / −0,11% (seif) per tranzacție, nici ea
  nu face bani; H2 (pereche) a fost sărită fără putere.
- Contorul cumulat de ipoteze testate: 256 → **258**.
