# Preînregistrare lot IV — revenire după cascadă de lichidări pe 15 minute, cu filtru de volum (2 ian. 2027)

Scrisă înainte de a citi suprapunerea, MDE-ul și orice rezultat. Designul nu se schimbă după MDE.

**Ideea (Mihai #2, lista a treisprezecea).** O cascadă de lichidări e o vânzare (sau cumpărare) forțată. Pe 15 minute, cu volum extrem, prețul ar putea reveni după ce presiunea forțată se termină.

**Date.** Bare de 5 minute și open interest la 5 minute din arhiva publică Binance (cache-ul lotului S: `k5_`, `o5_`).
- Universul e jumătatea A: 320 de perpetue, aceleași ca în S.
- Perioada: 2022-01-01 → 2026-11-29.
- Nu există o arhivă publică gratuită de lichidări pe 15m cu istoric: Coinalyze păstrează puține puncte intraday. Cascada se vede ca mișcare extremă + OI în scădere bruscă, exact ca în S și J.

**Regula (bară 15m [ts, ts+15m), aliniată la :00/:15/:30/:45, cu 3 bare 5m complete).**
- r = close / open − 1.
- dO = OI(ts+15m) / OI(ts) − 1, cu OI în monede.
- v = volumul în $ al celor 3 bare.
- Pragurile zilei D sunt cuantilele barelor din [D−30 de zile, D), minimum 2.000 de bare, fără ziua D.
- **Filtrul de volum** (definit acum): v ≥ q95 (volumul barei e în cele mai mari 5% din ultima lună).
- **OI:** dO ≤ q05 (OI-ul scade brusc, adică poziții închise forțat).
- **JOS** (cascadă de vânzare): r ≤ q01 → **H1 LONG** (revenire).
- **SUS** (short squeeze): r ≥ q99 → **H2 SHORT** (revenire).
- **Intrare** la open-ul barei 5m de la ts+20m: o bară de siguranță pentru publicarea OI, ca în S.
- **Ieșiri:** **4h = primar**; 1h și 24h sunt descriptive.
- Pauză 4h pe monedă și ipoteză, de la intrare.
- Lichiditate ≥ $10 mil., costuri evkit, funding real.

**Regula de duplicat (fixată acum).**
- S (cascadă pe 5m: |r| ≥ 8 × mediana pe 24h și OI −1,5% în bara de 5m) și J (cascadă pe 1h: |r| ≥ 4 × mediana pe 168h și OI −3% în oră) au testat aceeași idee pe același univers.
- **Suprapunerea cu S** = fracția evenimentelor noi care au, pe aceeași monedă și în aceeași direcție, o bară S în [ts − 45 min, ts + 15 min), adică aceeași oră.
- **Suprapunerea cu J** = o oră J care începe în [ts − 1h, ts], în aceeași direcție.
- **Dacă una dintre ele e > 50%** pentru o ipoteză, ipoteza e duplicat, sărită nenumărată.

**Poarta de putere.** MDE (deff 3, Holm m = 2) ≤ 2% la 4h; altfel ipoteza e sărită, nenumărată.
- m_lot = 2.
- **M_CUM = 600**, sau 700 dacă lotul IU a trecut contorul de 600.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6):**
- Holm pe lot;
- bate null B ≥ 95% (bare 15m din același an, aceeași parte a EMA200 pe 15m, la > 3 zile);
- diferența față de null B > 0 cu p < 0,05;
- diferența față de null C > 0 cu p < 0,05 (bare cu OI normal, q30 ≤ dO ≤ q70, și randament 15m apropiat: testează dacă lichidarea contează peste mișcarea de preț);
- ≥ 2/3 ani pozitivi;
- pozitiv fără cele mai bune 5%.
