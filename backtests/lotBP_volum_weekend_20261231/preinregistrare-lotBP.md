# Lot BP — preînregistrare: ponderea volumului din weekend (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Ideea
În weekend lipsesc birourile instituționale și tranzacționează mai ales retailul. O săptămână în care volumul unei
monede se mută anormal de mult în weekend (față de celelalte monede și de propria istorie) e un val de retail.
Presupun că valul e urmat de scădere, adică același mecanism ca în BC (valul coreean), dar măsurat **doar pe
Binance**, prin calendar.

BP e o ipoteză nouă. Nu e o confirmare a lui BC: alt semnal, altă sursă, socotit în contor.

## Semnalul (fără privire în viitor)
- Pentru fiecare săptămână încheiată duminică D: x = log(volumul quote de sâmbătă și duminică / volumul de luni
  până vineri). Contează doar zilele complete.
- y = x − mediana săptămânii (≥ 20 de monede). z = (y − media celor 12 săptămâni anterioare) / abatere
  (≥ 8 săptămâni valide).
- **H1:** z ≥ 2,5 → **SHORT** luni la 01:00 UTC. **H2:** z ≤ −2,5 → **LONG**.
- **Ieșirea e după 72h (primar)**; 24h și 168h sunt descriptive.
- Universul A ∪ seif, lichiditate ≥ 10 mil. USDT/zi, fereastra 1 mar. 2020 – 23 nov. 2026, costurile din evkit.

## Null-uri, criterii, contor
- **Null B (regim):** alte luni din aceeași monedă și același an, de aceeași parte a EMA200, același sens.
- **Null C (aceeași săptămână ca randament, pondere normală):** săptămâni din aceeași monedă cu |z| < 1 și
  randament săptămânal apropiat.
- Criteriul de câștigător are cele 6 condiții obișnuite. Contorul cumulat e **184** (conservator).

## Puterea testului
MDE 72h (deff 3, lot) se calculează doar din numărători și dispersie nesemnată. **O ipoteză se rulează doar dacă
MDE ≤ 2%.**

## Rezultatul etapei MDE: FĂRĂ PUTERE
- 609 monede, 1.825 de evenimente. Semnalul e săptămânal, deci evenimentele se adună pe aceleași zile de luni.
- **H1:** 1.373 de evenimente în doar 297 de zile-cluster, **MDE 2,32%**. **H2:** 452 de evenimente,
  **MDE 2,79%**.
- **BP sărit**: etapa cu semn nu s-a rulat, iar contorul nu crește.
