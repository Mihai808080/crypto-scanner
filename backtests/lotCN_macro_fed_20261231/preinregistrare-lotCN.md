# Lot CN (31 dec. 2026): șocuri macro și ședințele Fed → BTC — preînregistrare și etapa de putere

Regulile de mai jos au fost fixate în cod (`lotcn.py`) **înainte** de orice rulare; s-a rulat doar etapa de putere fără semn
(`mde_CN.json`). Rularea cu semn nu s-a făcut: nicio ipoteză nu trece pragul de putere.

## Verificarea duplicatelor (runda a patra de idei de la Mihai)
| Ideea lui Mihai | Stare |
|---|---|
| 1. Gap-ul CME de weekend (umplere vs continuare 24–48h) | **duplicat, nenumărat**: testat în lotul O (183 de gap-uri); deja notat ca duplicat în runda din 31 dec. |
| 2. Dolar + randament 10 ani urcă/coboară împreună 2 zile → BTC 1–3 zile | **nou** → H1, H2 |
| 3. Salt de vizualizări Wikipedia „Bitcoin” → continuare/inversare 3–7 zile | **duplicat, nenumărat**: lotul BY (vizualizări Wikipedia ≥ percentila 90, respins, cât null B/C) |

Înlocuitori (idei noi, nefolosite în registru): **H3** salt de VIX (frica pe acțiunile SUA) și **H4** deriva dinaintea
anunțului Fed (Lucca–Moench 2015, „pre-FOMC announcement drift”).

## Date (gratuite)
- Yahoo, bare zilnice: `^TNX` (randamentul 10 ani), `DX-Y.NYB` (DXY), `^VIX`. FRED (`DGS10`, `DTWEXBGS`, `VIXCLS`) nu a
  răspuns la descărcare; Yahoo dă aceleași piețe (și DXY-ul propriu-zis, pe care FRED nu îl are). Data barei = ziua de
  tranzacționare la New York; închiderea e cel târziu 17:00 New York (DXY) = 21:00–22:00 UTC.
- Calendarul FOMC de pe federalreserve.gov (paginile istorice 2017–2020 + calendarul 2021–2027): doar ședințele
  **programate**; fără cele neprogramate (mart. 2020), anulate sau prin vot notațional (aug. 2025). Ziua anunțului = ultima
  zi a ședinței, anunțul la 14:00 New York.
- BTC: perpetuul Binance BTCUSDT 1h (motorul comun). START declarat 2018-01-01, dar perpetuul există din sept. 2019,
  deci evenimentele încep efectiv în 2020 (ca în toate loturile pe BTC).

## Ipoteze (o singură regulă fiecare, fără scanare de praguri sau orizonturi)
- Δ pe 2 zile de tranzacționare: randament 10 ani în puncte, DXY în log. Percentila fiecăruia față de cele 252 de zile de
  tranzacționare anterioare (minim 120).
- **H1**: ambele ≥ percentila 80 (dolar și randamente sus împreună) → **short BTC**, primar **48h**; răcire 2 zile.
- **H2**: ambele ≤ percentila 20 (scad împreună) → **long BTC**, primar **48h**; răcire 2 zile.
- **H3**: Δlog VIX pe o zi ≥ percentila 90 (252 de zile anterioare) → **short BTC**, primar **24h** (contagiune: riscul
  se transmite cu întârziere în crypto). Răcire 1 zi.
- **H4**: **long BTC** de la 14:00 New York cu o zi înainte de anunțul Fed până la 14:00 în ziua anunțului (**24h**,
  ieșire chiar la ora anunțului).
- H1–H3: intrare la D+1 01:00 UTC (după închiderea SUA în ambele regimuri de oră de vară). Orizonturi descriptive 24/48/72h.
- Null B: 100 de zile aleatoare din același an, aceeași parte a EMA200 orare, aceeași oră de intrare. Null C: până la 20 de
  zile „normale” (percentile 0,25–0,75; la H4 zile fără ședință) potrivite pe randamentul zilei D.
- Rezultate nete de cost (taxă 2×0,05% + alunecare), în bani pe risc alocat (o poziție întreagă pe eveniment).
- Holm în lot m = 4; contor cumulat M_CUM = 230. Criteriile de câștigător: aceleași 6 ca în CK/CL.
- Poartă de putere: MDE (deff3, Holm m = 4) ≤ 2% pe orizontul primar, altfel ipoteza e sărită și nu se numără.

## Etapa de putere (fără semn)
| Ipoteză | Evenimente (2020–2026) | σ primar | MDE primar | Decizie |
|---|---|---|---|---|
| H1 dolar+randament sus → short 48h | 112 | 5,77% | **3,15%** | **sărit** |
| H2 dolar+randament jos → long 48h | 102 | 4,37% | **2,50%** | **sărit** |
| H3 salt VIX → short 24h | 183 | 4,84% | **2,07%** | **sărit** (la limită, dar peste 2%) |
| H4 deriva pre-Fed → long 24h | 54 | 3,26% | **2,56%** | **sărit** |

Nicio ipoteză nu are putere; lotul nu se rulează cu semn și **nu se numără** (contorul rămâne 213). Pragurile și
orizonturile nu se ajustează după etapa de putere. Seria de date nu se extinde pe spot 2017–2019 pentru a salva H3:
ar fi o alegere făcută după ce s-a văzut puterea.

Concluzie de metodă: un semnal zilnic doar pe BTC, cu istoricul perpetuului (din 2020), are nevoie de aproximativ 250 sau
mai multe de evenimente independente ca să coboare sub 2% la 24h; șocurile macro rare și ședințele Fed (8 pe an) nu ajung acolo.
