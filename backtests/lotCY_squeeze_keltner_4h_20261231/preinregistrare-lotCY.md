# Lot CY — preînregistrare: squeeze de volatilitate pe 4h (Bollinger în interiorul Keltner), univers larg (31 dec. 2026)

**Unitatea:** R = bani pe riscul alocat (o singură intrare, stop fix, `money.py`), net de comision, slippage și funding
real.

## Verificarea registrului (idee de la Mihai)
- **B2** (registrul SEARCH) a testat „squeeze → expansiune pe 4h” cu altă definiție (lățimea BB în percentila ≤ 20 pe 300
  de bare), pe **12 monede mari** și 36 de luni: +0,24R, **SUB-POWERED** (neconcludent, nu respins și nu câștigător).
- V2 a testat spargerile după expansiune ATR, nu după compresie. Lotul CX (Ichimoku) și CR (Gaussian) sunt sisteme de trend
  fără compresie.
- CY e nou prin trei lucruri: definiția publică **TTM / LazyBear** (BB 20/2 în interiorul Keltner 20/1,5), **universul
  larg** A ∪ seif (613 perpetue, fără cele 12 monede mari din B2) și **controlul pe spargeri fără squeeze**, care răspunde
  la întrebarea „compresia adaugă ceva peste o spargere oarecare?”. Se socotește în contor.

## Regula (fără privire în viitor)
- Bare de 4h complete (00/04/…/20 UTC) din lumânările orare ale perpetuului.
- BB: SMA20(close) ± 2 × abaterea standard pe 20 de bare. Keltner: SMA20(close) ± 1,5 × media pe 20 de bare a true range.
  **Squeeze activ la bara j:** BB inferioară > Keltner inferioară și BB superioară < Keltner superioară.
- **Spargerea la bara i:** close(i) > maximul barelor i−20 … i−1 (long) sau close(i) < minimul lor (short).
- **Semnal:** spargere la i cu squeeze activ la i−1. **Control (null C):** spargere la i fără niciun squeeze în barele
  i−10 … i−1.
- **Execuția (ca B2):** intrare la deschiderea barei i+1; stop = intrare ∓ 1,5 × ATR14(i) (Wilder); ieșire la deschiderea
  barei de după prima închidere înapoi dincolo de SMA20 (sub ea pentru long, peste ea pentru short), stop atins în bară
  (la stop, sau la deschidere dacă prețul a sărit peste el) sau după 30 de bare. O poziție pe monedă și ipoteză.
- Riscul trebuie să fie 0,3–10% din preț; lichiditatea ≥ 10 mil. USDT/zi; costurile din evkit (2 × 0,05% + slippage),
  funding real, totul împărțit la riscul în %.
- Universul A ∪ seif, fereastra 1 mar. 2020 – 23 nov. 2026.

## Ipoteze
- **H1:** spargerile în sus din squeeze → long; media R netă > 0.
- **H2:** spargerile în jos din squeeze → short; media R netă > 0.

## Null-uri
- **Null B (regim):** 10 intrări aleatoare ale aceleiași monede, același an, aceeași parte a EMA200 pe 4h, același sens,
  același stop în %, aceeași regulă de ieșire, la > 14 zile.
- **Null C (spargere fără squeeze):** până la 10 spargeri ale aceleiași monede în același sens fără squeeze în ultimele
  10 bare, la > 7 zile, executate identic.

## Criterii, contor
- Câștigător = toate 6: Holm în lot (m = 2) pe media R netă, peste 95% din mediile null B, diferența față de null B și
  față de null C pozitivă cu p < 0,05 (clustere pe zi), ani pozitivi ≥ 2/3, pozitiv fără primele 5%.
- Holm cumulat pe **280** (conservator; contorul e 258 înainte de CY).

## Puterea testului
MDE nesemnat în R (deff 3, Holm m = 2). **Poarta: MDE ≤ 0,10R** (ca la CQ).

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | tranzacții | monede | zile (clustere) | σ R | MDE (R) | decizie |
|---|---|---|---|---|---|---|
| H1 squeeze → spargere în sus, long | 14.559 | 550 | 1.872 | 2,75 | 0,122 | **sărită** (> 0,10R) |
| H2 squeeze → spargere în jos, short | 14.966 | 562 | 1.419 | 1,52 | 0,066 | **rulează** |

- Evenimente pe ani: H1 288 / 1.837 / 2.048 / 2.726 / 3.534 / 3.050 / 1.076 (2020–2026); H2 224 / 1.415 / 2.428 / 2.536 /
  3.588 / 3.344 / 1.431. Control (spargere fără squeeze) la 14.362 / 14.784 de tranzacții.
- H1 are dispersie mare în R pentru că long-ul nu are țintă: câteva spargeri în sus devin mișcări de zeci de R până la
  ieșirea pe SMA20 sau la 30 de bare. Poarta rămâne cea preînregistrată, deci H1 sare. Doar H2 rulează; Holm în lot
  rămâne pe m = 2. Contorul urcă de la 258 la 259.

## Rezultat (rulare cu semn, după publicarea etapei de putere): RESPINS
| | H2 short (spargere în jos din squeeze) |
|---|---|
| tranzacții | 14.966 (562 de monede, 1.419 zile) |
| R net / tranzacție | **+0,064R** (p 0,28) |
| brut / cost / funding | +0,121 / 0,055 / −0,002 R |
| față de null B (intrări aleatoare) | +0,097R, p 0,10 (peste 95% din mediile null B) |
| null C (spargeri fără squeeze) | +0,016R; diferența +0,045R, **p 0,44** |
| ani pozitivi | 4 din 7 (2020 +0,21, 2021 −0,10, 2022 +0,28, 2023 −0,17, 2024 +0,14, 2025 +0,14, 2026 −0,11) |
| fără primele 5% | **−0,18R** |
| tranzacții câștigătoare | 36% (risc median 5,3% din preț) |

- Criterii: Holm în lot NU, null B 95% DA, diferența față de null B NU, față de null C NU, ani 2/3 NU, fără top 5% NU.
  **Respins.** Holm cumulat (280) NU.
- Concluzie: compresia nu adaugă nimic peste o spargere oarecare. Media pozitivă vine din câteva prăbușiri mari prinse
  short; fără ele rezultatul e negativ. H1 (long) a fost sărit înainte de semn.
