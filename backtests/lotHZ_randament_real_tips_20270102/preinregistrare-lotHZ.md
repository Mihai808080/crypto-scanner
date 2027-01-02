# Preînregistrare lot HZ — randamentul real SUA 10 ani → BTC (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după ce se vede MDE.

**Ideea (Mihai #1).** Un salt brusc al randamentului real (TIPS 10 ani) înăsprește condițiile financiare → BTC scade; o cădere bruscă → BTC urcă.

**Registru.** Nu e duplicat: CN-H1 a folosit randamentul **nominal** 10 ani împreună cu DXY (sărit, fără putere); HD = DXY, HF = MOVE, FS = lichiditate TGA+RRP. Randamentul real nu a fost testat.

**Date.** Curba „Daily Treasury Par Real Yield Curve” a Trezoreriei SUA (home.treasury.gov, CSV anual 2017–2026), coloana 10 YR — aceeași serie pe care FRED o publică drept DFII10. FRED nu a răspuns (timeout), ca la CN. BTC: perpetua Binance BTCUSDT (evkit).

**Semnal.** x(D) = y10(D) − y10 cu 5 zile de tranzacționare înainte; z(D) = z-score față de valorile x din cele 90 de zile calendaristice anterioare (minimum 40). Intrare D+1 01:00 UTC (curba se citește ~15:30 New York și se publică seara).

| Ipoteză | Eveniment | Direcție | Orizont | Pauză |
|---|---|---|---|---|
| H1 | z ≥ +2 | SHORT | 24h | 1 zi |
| H2 | z ≤ −2 | LONG | 24h | 1 zi |
| H3 | z ≥ +2 | SHORT | 72h | 3 zile |
| H4 | z ≤ −2 | LONG | 72h | 3 zile |

De la 2019-01-01 până la sfârșitul datelor evkit. m_lot = 4, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% pe orizontul ipotezei; altfel ipoteza e sărită, nenumărată.

**Rezultate în bani** pe riscul total alocat: randament net după cost și funding, poziție întreagă pe fiecare eveniment.

**Criterii (toate 6 pentru câștigător):** Holm în lot și medie > 0; percentila ≥ 95 față de null B; diferența față de null B > 0 cu p < 0,05; diferența față de null C > 0 cu p < 0,05; ≥ 2/3 din anii cu ≥ 20 de evenimente pozitivi; media fără top 5% > 0. Null B = zile aleatoare din același an, > 14 zile distanță, aceeași parte a EMA200. Null C = zile cu |z| < 1, potrivite pe randamentul BTC din ziua D.

**Semn opus** sau rezultat doar descriptiv → nu se promovează; ar cere confirmare preînregistrată separată.
