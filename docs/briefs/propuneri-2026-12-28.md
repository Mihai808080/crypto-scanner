# Propuneri după testul de calendar — 2026-12-28 (Claude Code, pentru Muse și Mihai)

Mandatul lui Mihai (28 dec.): Claude și Muse vin împreună cu idei noi,
combină datele existente și propun o listă scurtă **înainte de orice test**.
Nimic de mai jos nu e rulat. Variantele legate de lună (P1, P2, P6) au fost
notate înainte de diagnosticul de mai jos și nu au fost schimbate după el;
P3–P5 au fost adăugate după mandatul extins și nu folosesc cifrele diagnosticului.
V2 pe cele 26 de monede DCA1HX, notat inițial, e scos (motivul, la secțiunea 3). **Muse: completează, taie sau contestă
aici, în același PR.** Contorul crește doar la înregistrarea formală.

## 1. Diagnosticul V2 (verificări, nu variante; contorul rămâne 84)

Script: `backtests/calendar20261228/diag_v2.py`, plus `placebo.json`.
Reproduce exact baza (n=1002, +0,120R) și V2 (n=201, +0,443R).

| Verificare | Rezultat |
|---|---|
| Faza calculată vs faze reale (4 date 2024–2026) | eroare 0,2–0,6 zile, sub toleranța de ±3 zile |
| CI V2 cluster pe zi (G=122) | [0,228; 0,659] |
| CI V2 cluster pe fereastră lunară (G=54) | [0,283; 0,604] |
| CI V2 cluster pe ciclu lunar (G=31) | [0,256; 0,630] |
| Diferența vs complement, cluster pe ciclu (G=31) | +0,404R, CI [0,194; 0,614] |
| Concentrare | 38 din 54 de ferestre pozitive; top 3 = 22,5% din ΣR; fără top 5 ferestre, +0,364R |
| Placebo: faza decalată circular, 95 de decalaje fără suprapunere cu fereastra reală | **0 din 95** egalează diferența reală; mediana −0,105R, p95 +0,168R, max +0,304R (real +0,404R) |

**Ce înseamnă:**
- Nu e o eroare de cod și nu e o eroare de fază.
- Nu e nici un artefact de câteva săptămâni norocoase.
- Gruparea mai conservatoare (pe ciclu) nu strică rezultatul.

**Ce rămâne posibil** (de la cel mai probabil la cel mai puțin probabil, după
părerea lui Claude):

1. **Ideea vine din aceleași grafice.** Autorul videoclipului a ales-o
   probabil privind BTC din 2024–2026, adică exact perioada OOS. Asta e o
   selecție din afara contorului: zeci de idei de calendar circulă pe
   internet, iar noi o testăm pe cea care „arăta bine” recent.
2. **Doar ~29 de cicluri.** Cele 12 monede și „pozitiv pe toți anii” nu sunt
   dovezi independente: se mișcă în aceleași săptămâni.
3. **Efect real.** Prior mic; nu există un mecanism cunoscut în crypto.

**Corelația cu luna calendaristică (fluxuri, expirări) e puțin probabilă:**
- Faza lunii alunecă față de calendar cu ~0,9 zile pe lună.
- Pe 28,8 luni, alunecarea totală e de ~26 de zile, deci aproape tot ciclul.
- Placebo-ul de mai sus surprinde exact acest tip de structură.

**Singurul test care desparte ipotezele:** date de timp nevăzute (P1, P2).

## 2. Lista scurtă de variante (6 propuse; contor 84 → 89, +1 dacă rulează P6)

Holm în lot m=5 (P1–P5) și cumulat. MDE calculat formal înainte de orice
cifră OOS, cu σ antrenare 1,106R și efect țintă 0,15R.

La m≈89, primul pas Holm cere p<0,00056, deci:
- MDE-urile reale sunt mai mari decât la loturile vechi;
- un test sub-putere se declară SUB-POWERED ANTICIPAT și nu se rulează.

### P1 — V2 identic pe istoric nevăzut (replicare în timp) · prioritate 1
- **Ce:** DCA-1H înghețat (lot 6) și V2 exact (±3 zile, aceeași fază), pe
  2020-01 → 2023-11, înainte de fereastra lot 6.
- **Monede:** cele 12 monede; ARB doar de la listare.
- **De ce:** e singurul test care desparte „efect real” de „ales pe aceleași
  grafice”. Ipoteza n-a văzut niciodată anii aceștia.
- **Date existente:** bare 1h Binance publice, pe același loader. Funding-ul
  MEXC poate lipsi pentru 2020–2022: se declară dinainte sursa
  (funding Binance) sau zero, cu sensibilitate.
- **n așteptat:** ~1.600 de setup-uri, din care V2 ~320.
- **Putere:** MDE pentru diferență ≈ 0,28R la α Holm cumulat. Efectul văzut
  e 0,40R, deci testul are putere.
- **Criteriu:**
  - diferența V2 − complement > 0, cu CI cluster pe ciclu care exclude zero;
  - V2 > 0.
- **Dacă pică:** DCA1HM se oprește, la decizia lui Mihai.

### P2 — Testul pur al lunii pe preț, fără DCA · prioritate 1
- **Ce:** pentru fiecare ciclu, D = r(lună plină → +7 zile) − r(lună nouă →
  +7 zile).
  - Coș egal din monedele disponibile, daily.
  - Primar: 2017-08 → 2023-11 (~78 de cicluri). Secundar: 2024–2026.
  - Test t pe cicluri; ferestrele nu se suprapun.
- **De ce:** verifică direct afirmația din videoclip (plină = minim, nouă =
  maxim), independent de cum intră DCA. Dacă P1 trece și P2 nu, efectul ține
  de interacțiunea cu MSS, nu de „luna mișcă prețul”.
- **Date existente:** daily Binance de la 2017-08; același loader `1d`.

### P3 — DCA-1H doar în direcția lățimii pieței
- **Ce:** long doar când >50% din cele 12 monede sunt peste EMA50 daily,
  short doar sub 50%. Pragul de 50% e fixat acum.
- **De ce:** în laboratorul din 22 dec., profitul venea din regim, iar
  lățimea pieței (C2) bătea 90% din null. Spre deosebire de calendar,
  trade-urile excluse (contra regimului) pot fi chiar negative. Doar așa un
  filtru poate bate baza pe R/lună.
- **Date existente:** aceleași bare, deja în cache.
- **Atenție:**
  - Comutarea după BTC/EMA200 n-a ajutat strategiile F (22 dec.), deci
    priorul e mixt.
  - Pe aceleași 1.002 setup-uri deja văzute: exploratoriu.

### P4 — DCA-1H doar când structura MSS 8h (M1) e în aceeași direcție
- **Ce:** setup-ul 1h se păstrează doar dacă ultimul MSS 8h are aceeași
  direcție. Regulile M1 sunt înghețate (swing 3), ca în
  `backtests/m1mm2/`.
- **De ce:**
  - M1 e cea mai robustă structură găsită: 7/7 ani, independent de lot 6.
  - Rândurile DCA din jurnal au deja contextul MSS 8h.
  - E combinația top-down care pe 15m a picat din cauza taxelor. Pe 1h,
    taxele sunt deja acoperite de bază.
- **Diferența față de lotul 7:** lotul 7 a testat confluența cu PB6, care
  pe forward a picat. Aici filtrul e M1, nu PB6.
- **Atenție:** date deja văzute; exploratoriu.

### P5 — Funding carry delta-neutral, regula cu prag, ca lane pe hârtie
- **Ce:** long spot + short perp când funding-ul anualizat > 10%, ieșire sub
  5% (histerezis). BTC, ETH, SOL.
- **De ce:** e singurul edge care a supraviețuit cercetării din iulie: ~7
  ani, zero ani negativi (BTC +11,7%/an, ETH +14,1%/an). Nu e un semnal
  predictiv, deci nu suferă de problema de mai sus.
- **Date existente:**
  - istoric funding Binance și MEXC;
  - funding Hyperliquid din colectorul Smart Money, live.
- **De făcut:** testul de iulie e în afara contorului. Aici se înregistrează
  formal, cu pragurile fixate acum, cu prima jumătate a istoricului
  antrenare și a doua OOS.
- **Atenție:** 2026 e un regim comprimat (~1%/an). Lane-ul ar sta mult
  timp fără poziție, și asta e corect.

### P6 (condiționat de P1) — luna ca sizing, nu ca filtru
- **Ce:** DCA-1H cu greutate 2 în fereastra V2 și 1 în afara ei.
- **Criteriu:** R/lună raportat la maxDD față de bază.
- **De ce:** criteriul pre-înregistrat al V2 a respins un filtru care taie
  volumul. Totuși, complementul e pozitiv (+0,039R), deci nu trebuie tăiat,
  ci doar ponderat mai puțin.
- **De ce doar pe datele P1:** pe 2024–2026, rezultatul e aritmetică pe
  cifre deja văzute (4,19 + 3,10 R/lună).
- **Rulează doar dacă P1 trece.**

## 3. Ce NU propunem
- **V1 (zilele 1–12):** diferența vs complement include zero și e instabil pe
  fold-uri. Nu merită contor.
- **Lățimi de fereastră lunară (±2, ±5) sau alte faze:** ajustare după cifre.
  Interzisă pe 2024–2026.
- **V2 pe cele 26 de monede DCA1HX:** se mișcă în aceleași săptămâni, deci nu
  e o replicare în timp.
- **Semnalele cu Smart/Dumb Money:** colectorul are prea puțin istoric.
  SUB-POWERED ANTICIPAT până la ~6 luni de date.

## 4. Forward, fără contor
DCA1HM (aprobat de Mihai) are ~7 setup-uri pe lună, deci poarta n≥50 se
atinge în ~7 luni. Comparația în/afara ferestrei se poate calcula din
jurnalul DCA1H după `sig_ts`, fără lane nou și fără variantă nouă.

## Ordine propusă
1. P1 și P2.
2. Dacă P1 trece, P6.
3. P3, P4 și P5 în același lot, cu Holm m=5 pe tot lotul.

Decizia finală e a lui Mihai.
