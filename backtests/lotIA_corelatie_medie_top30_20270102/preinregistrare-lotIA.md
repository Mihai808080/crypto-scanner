# Preînregistrare lot IA — regimul de corelație în top 30 → BTC 72h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare (s-a calculat doar seria corelației, fără randamente viitoare). Designul nu se schimbă după MDE.

**Ideea (Mihai #2).** Când monedele încep brusc să se miște toate la fel (corelație medie la extrem), piața e dominată de un singur factor (frică / lichidări); întrebarea e dacă mișcarea BTC continuă sau se întoarce.

**Registru.** Nu e duplicat exact: CZ = dispersia transversală a randamentelor (σ între monede într-o zi), BU = dispersia de preț între burse, BK = decalajul față de monedele corelate (per monedă). Corelația medie pe perechi pe 30 de zile ca regim pentru BTC nu a fost testată. Familia e apropiată de CZ (declarat).

**Date.** Perpetuele Binance USDT-M din `.cache/lotCL/compact.json` (open 06:00 UTC, volum zilnic), 2020–nov. 2026.

**Semnal.** În ziua D, la 06:00 UTC: universul = top 30 după mediana volumului zilnic pe D−30..D−1 (filtrul de lichiditate și listele de excludere din lotul HQ), doar monede cu toate cele 30 de randamente din fereastră. c(D) = media corelațiilor Pearson pe cele 435 de perechi, randamente zilnice D−29..D. z(D) = z față de c din cele 90 de zile anterioare (minimum 60). p7 = randamentul BTC pe ultimele 7 zile (open 06:00).

Intrare D 06:00 UTC, BTCUSDT, ieșire 72h, pauză 3 zile. Continuare = direcția lui p7; revenire = opusul.

| Ipoteză | Eveniment | Direcție |
|---|---|---|
| H1 | z ≥ +2 (corelația sare) | continuare |
| H2 | z ≥ +2 | revenire |
| H3 | z ≤ −2 (corelația se prăbușește) | continuare |
| H4 | z ≤ −2 | revenire |

De la 2020-06-01. m_lot = 4, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 72h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat: randament net după cost și funding, poziție întreagă pe eveniment.

**Criterii (toate 6):** Holm în lot și medie > 0; percentila ≥ 95 față de null B; −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = zile cu |z| < 1 și același semn al lui p7, potrivite pe randamentul BTC); ≥ 2/3 din anii cu ≥ 20 de evenimente pozitivi; media fără top 5% > 0.

**Semn opus** → nu se promovează (H1/H2 și H3/H4 sunt oglinzi, deci un „câștig” pe una e pierdere pe cealaltă).
