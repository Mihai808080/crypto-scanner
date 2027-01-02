# Lot EE — preînregistrare: poziționarea mulțimii (raportul long/short al tuturor conturilor Binance), contrarian (31 dec. 2026)

Regulile au fost fixate în cod (`lotee.py`, copia mecanicii CA) înainte de orice rulare cu semn. S-a rulat doar etapa de
putere, fără semn (`mde_EE.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în aceeași
unitate.

## Verificarea registrului
- **CA** a testat **diferența** dintre top traderi și mulțime („smart vs mulțime”), nu nivelul poziționării mulțimii.
- În runda „ochi noi” din 22 dec. s-a încercat doar „smart vs mulțime”, pe 30 de zile.
- Nivelul extrem al raportului long/short al tuturor conturilor, folosit contrarian (ca indicatorii de sentiment retail
  la forex), n-a fost testat. EE e nou și se socotește (2 ipoteze).

## Mecanismul invocat
Când majoritatea conturilor sunt long (sau short) mult peste normalul monedei, poziționarea e aglomerată. Prețul tinde să
meargă împotriva mulțimii: lichidările și închiderile o forțează să iasă.

## Date
Același cache ca la CA: `data.binance.vision`, `futures/um/daily/metrics` la 5 minute, agregat zilnic. Media zilnică a lui
`count_long_short_ratio` (toate conturile), cu ≥ 144 de rânduri pe zi. Aceleași 40 de monede fixe din lotul BU.

## Regula
- x(D) = ln(media zilnică a raportului long/short al tuturor conturilor).
- p(D) = percentila față de cele 90 de zile anterioare ale aceleiași monede (≥ 60), fără ziua D.
- **H1:** p ≥ 0,90 (mulțimea foarte long) → **SHORT**.
- **H2:** p ≤ 0,10 (mulțimea foarte short) → **LONG**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**; 72h e descriptiv. Pauză de 1 zi pe monedă. Clusterele sunt
  pe zi.
- Fereastra e mar. 2022 – nov. 2026, cu costurile și filtrul de lichiditate din evkit.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de zile aleatoare din aceeași monedă și același an, la > 14 zile, de aceeași parte a EMA200 1h.
- **Null C:** zile ale aceleiași monede cu p între 0,25 și 0,75, potrivite pe randamentul zilei D, până la 20.
- Câștigător = toate cele 6 criterii (Holm m = 2). Holm cumulat pe 320 (contorul e 305 înainte de EE).

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | Zile (clustere) | σ 24h | MDE deff 3 | Pe ani |
|---|---|---|---|---|---|
| H1 mulțimea long → short | 7.006 | 1.140 | 4,87% | **0,31%** | 2023: 2.130, 2024: 2.464, 2025: 1.220, 2026: 1.192 |
| H2 mulțimea short → long | 7.481 | 1.246 | 4,97% | **0,31%** | 2023: 1.376, 2024: 1.778, 2025: 2.886, 2026: 1.441 |

Evenimentele încep efectiv în 2023: fereastra de 90 de zile și pragul de rânduri pe zi taie 2022, la fel ca la CA.
Ambele trec, deci **rulează**. Contorul urcă de la 305 la 307.
