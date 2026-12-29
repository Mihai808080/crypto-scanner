# Lot AZ — preînregistrare: prima idiosincratică pe Upbit → perpetua Binance (29 dec. 2026)

**Unitatea de raportare:** bani reali. O singură intrare, fără stop, deci P&L = % din notional, net de
comision, slippage și funding real (evkit). Cele două null-uri sunt în aceeași unitate.

## De ce e o idee nouă
Registrul nu are niciun semnal între burse. Lotul L a comparat spot și perpetuă pe aceeași bursă (basis);
lotul V a comparat levierul cu spotul; lotul AY (listarea pe Upbit) a fost sărit fără putere. Aici semnalul vine
din **prețul pieței coreene**, care e separată de restul lumii prin controlul de capital: arbitrajul KRW e lent
și scump. Când o monedă se tranzacționează pe Upbit mult peste prima obișnuită a pieței coreene, cererea de
retail coreean e concentrată pe ea.

**Mecanism presupus (direcția fixată acum):** prima idiosincratică mare marchează euforie locală. Prețul
global (perpetua Binance) a fost tras în sus de același val și se întoarce în zilele următoare. Simetric, o
reducere idiosincratică mare (panică locală) e urmată de revenire în sus.

## Construcția semnalului (fără privire în viitor)
- Date: `fetch_upbit_days.py`, lumânări zilnice Upbit KRW (ziua Upbit = 00:00–24:00 UTC). Binance: perpetue
  1h din universul A ∪ seif, potrivite după `base`; scala 1000/1000000 e corectată.
- p(i,D) = log(închiderea Upbit în ziua D / prețul Binance la D+1 00:00 UTC). Doar zile cu valoare
  tranzacționată pe Upbit ≥ 1 mld. KRW.
- x(i,D) = p(i,D) − mediana p(j,D) pe monedele din ziua D (≥ 10 monede). Mediana scoate cursul KRW/USD și
  prima comună („kimchi”).
- z(i,D) = (x(i,D) − media x pe cele 30 de zile anterioare) / abaterea lor standard (≥ 20 de zile valide).
  Ziua se exclude dacă media pe 30 de zile e peste ±20%, adică tickerul nu e aceeași monedă pe cele două burse.
- **H1:** z ≥ 3 → **SHORT**. **H2:** z ≤ −3 → **LONG**. Intrarea e la open-ul barei Binance 1h de la
  D+1 01:00 UTC, la o oră după închiderea zilei Upbit. Ieșirea e la **24h (primar)**; 72h e descriptiv.
  După un eveniment, aceeași monedă și același sens se ignoră 3 zile.
- Fereastra: 1 mar. 2020 – 26 nov. 2026. Lichiditate Binance ≥ 10 mil. USDT/zi (evkit).
- Pragul ZT = 3 se poate coborî la 2,5 **doar pe baza numărătorilor** din etapa MDE, dacă H1 sau H2 are sub
  1.000 de evenimente. Decizia se scrie aici înainte de rularea cu semn.

## Ipoteze și contor
Familia lotului are 2 ipoteze (H1, H2 la 24h). IC pe clustere (ziua). Holm pe 2 în lot și pe contorul
cumulat 160 → **162**.

## Null-uri (aceeași unitate, ambele obligatorii)
- **Null B (regim):** 100 de zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h la
  intrare, la ≥ 14 zile de eveniment. Aceeași oră de intrare (01:00 UTC), același sens, aceleași costuri.
  Comparații: percentila mediei evenimentelor în distribuția mediilor null și diferența pereche cu IC.
- **Null C (aceeași mișcare, fără primă):** până la 20 de zile din aceeași monedă cu |z| < 1 și randament
  Binance în ziua D apropiat de al evenimentului (± max(1%, 25% din |randament|)). Separă efectul primei de
  simplul „moneda tocmai a pompat”, deja respins în lotul AI (zi extremă).

## Criteriul de câștigător (toate, pentru H1 sau H2 la 24h)
1. Holm pe 2 respins și media netă > 0.
2. Media bate percentila 95 a mediilor null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente au media pozitivă.
6. Media fără primele 5% cele mai bune evenimente e încă > 0.

Holm cumulat (162) se raportează separat. „Pentru 4 ianuarie” cere și Holm cumulat. Altfel, un câștigător pe
lot e „de confirmat pe seif”: universul seif e deja inclus, deci confirmarea ar cere date noi.

## Puterea testului
MDE (`mde_ZT*.json`) se calculează doar din numărul de evenimente și dispersia nesemnată, înainte de rulare.
**Regula:** se rulează o ipoteză doar dacă MDE 24h (deff 3, lot) ≤ 2%. Un rezultat nesemnificativ înseamnă „nu
există un efect ≥ MDE”, nu „nu există niciun efect”.

*Corectură declarată, făcută înainte de push și înainte de orice medie cu semn, după ce am văzut doar MDE-ul
nesemnat:* schița spunea „MDE ≤ costul dus-întors (~0,26%)”. Cu σ 24h ≈ 7–8% pe aceste altcoin-uri, regula ar fi
cerut ~20.000 de evenimente și nu a fost folosită de niciun lot anterior (AY: prag 3% la 72h). Am înlocuit-o cu
pragul de 2% de mai sus.

## Limitări declarate dinainte
- Doar piețele Upbit active azi (bias de supraviețuire). Universul de perpetue e cel de azi.
- Închiderea Upbit și prețul Binance sunt luate la aceeași oră (00:00 UTC), dar dintr-o lumânare zilnică.
  O mișcare în ultimele minute poate da o primă aparentă. Intrarea la 01:00 UTC nu folosește nimic din viitor.

## Rezultatul etapei MDE (doar numărători și dispersie nesemnată; decizii luate înainte de rularea cu semn)
- 204 perechi Upbit–Binance, din care 188 de monede cu prima calculabilă; 76.343 de zile-monedă cu z; 2.201 zile
  cu mediană (≥ 10 monede).
- **ZT = 3:** H1 681 de evenimente, H2 253, ambele sub 1.000. Conform regulii, **ZT coborât la 2,5** (`mde_ZT3.json`).
- **ZT = 2,5 (folosit):** H1 SHORT **1.030** de evenimente (719 zile), σ 24h 7,4%, **MDE 24h 1,23%** (deff 3, lot;
  ICC 0,2: 0,74%; cumulat 1,77%). H2 LONG **571** (432 de zile), σ 7,2%, **MDE 1,62%** (ICC 0,2: 0,96%).
  Cost mediu 0,26–0,27%.
- Ambele ipoteze trec pragul de 2%, deci se rulează. Testul vede doar efecte de peste ~1,2% (H1) și ~1,6% (H2).
