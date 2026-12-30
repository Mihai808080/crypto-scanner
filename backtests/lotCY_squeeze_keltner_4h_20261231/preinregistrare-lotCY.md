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
(completată după rularea `lotcy.py mde`)
