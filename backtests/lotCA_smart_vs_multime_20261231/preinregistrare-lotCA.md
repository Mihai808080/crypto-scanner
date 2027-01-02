# Lot CA — preînregistrare: top traderii Binance față de mulțime (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
- Ideea a fost încercată o singură dată, explorator, în runda „ochi noi” din 22 dec.: „smart vs mulțime” pe 1h și
  15m, 10 perpetue, doar **ultimele 30 de zile** (limita API-ului Binance), deci fără putere. Rezultatul a fost negativ
  (zero variante trec). Nu a fost niciodată un lot preînregistrat și nu a intrat în contor.
- Acum există istoric lung (arhiva zilnică Binance „metrics”, din dec. 2021), deci se poate face testul cu putere, pe
  zile. Nu e duplicatul unui lot și se socotește în contor.
- AW (dezechilibrul taker zilnic) a folosit volumul agresiv, nu pozițiile. BL/BJ au folosit funding-ul. Sunt alte
  date.

## Ideea (legată de secțiunea Smart Money din CryptoIntel)
Binance publică două rapoarte long/short: al **top traderilor** (cei mai mari 20% după marjă, raportul pozițiilor) și
al **tuturor conturilor** (mulțimea). Ipoteza „smart money”: când top traderii sunt anormal de mult mai long decât
mulțimea, prețul **urcă** în următoarele 24h; când sunt anormal de mult mai short, prețul **scade**.

## Datele
- Sursa: data.binance.vision, `futures/um/daily/metrics`, la 5 minute, 1 dec. 2021 – 30 nov. 2026.
- Monedele: lista fixă de 40 din lotul BU (alese după capitalizare, înaintea oricărui rezultat). Monedele listate
  mai târziu intră de la listare.
- Zilele fără coloanele top traderilor (lipsesc în unele perioade vechi) se sar.

## Semnalul (fără privire în viitor)
- S(D) = media pe ziua D (UTC) a ln(raportul pozițiilor top traderilor) − ln(raportul tuturor conturilor).
- p(D) = proporția din cele 90 de zile anterioare ale aceleiași monede (minimum 60 valide) cu S < S(D). Ziua D nu
  intră în propria fereastră.
- **H1:** p(D) ≥ 0,90 (top traderii mult mai long decât mulțimea) → **LONG** moneda (perpetual Binance).
- **H2:** p(D) ≤ 0,10 (top traderii mult mai short) → **SHORT**.
- Intrarea e la D+1 01:00 UTC (datele sunt publice în timp real prin API). **Ieșirea e după 24h (primar)**; 72h se
  raportează descriptiv.
- Pauza e de 1 zi pe monedă. Clusterele sunt pe zi calendaristică (toate monedele din aceeași zi).
- Fereastra semnalului e 1 mar. 2022 – 23 nov. 2026, cu costurile și filtrul de lichiditate din evkit.

## Null-uri
- **Null B (regim):** pentru fiecare eveniment, 100 de zile aleatoare ale aceleiași monede din același an, la mai
  mult de 14 zile distanță, de aceeași parte a EMA200 orare, aceeași direcție.
- **Null C (potrivit):** până la 20 de zile ale aceleiași monede cu semnal normal (0,25 ≤ p ≤ 0,75), la mai mult de
  7 zile distanță, cu randament în ziua D apropiat (bandă max(1%, 25% din |ret D|)), aceeași direcție.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%).
- Holm se raportează și pe contorul cumulat, **195** (conservator; contorul real e 189 înainte de BU și CA).

## Puterea testului
MDE 24h (deff 3, lot, m = 2, clustere pe zi), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
- Date: toate 40 de monedele, ~1.530 de zile cu ambele rapoarte pe monedă. Arhiva nu are coloanele top traderilor
  pentru cea mai mare parte din 2022, deci evenimentele valide încep în **2023** (nu în mar. 2022, cum s-a declarat;
  regula de 60 de zile valide anterioare face asta automat, fără nicio alegere).
- **H1 (long):** 8.870 de evenimente în 1.326 de zile, σ 24h 5,1%, **MDE 0,29%** (ICC 0,2: 0,25%).
- **H2 (short):** 5.854 de evenimente în 1.238 de zile, σ 24h 4,5%, **MDE 0,31%** (ICC 0,2: 0,24%).
- Evenimente pe ani: H1 1.944 / 2.561 / 2.539 / 1.826 (2023–2026), H2 1.516 / 1.565 / 1.687 / 1.086.
- Contorul real a ajuns la 197 înainte de CA; Holm cumulat din cod rămâne 195, iar în raport se dă și pe 199.

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n (zile) | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 top traderi mai long → long | 8.870 (1.326) | −0,14% | 0,28 | +0,12% (p 0,37) | +0,08% (p 0,55) | 2/4 | −0,85% | **RESPINS** |
| H2 top traderi mai short → short | 5.854 (1.238) | −0,21% | 0,14 | +0,06% (p 0,66) | +0,06% (p 0,68) | 1/4 | −0,74% | **RESPINS** |

- Brutul e +0,08% / +0,01% în 24h, deci poziționarea top traderilor Binance față de mulțime nu spune nimic despre
  ziua următoare. Pe 72h (descriptiv): +0,12% / −0,02%, la fel nimic; H1 bate null B (percentila 100%) doar pentru că
  semnalul apare mai des în perioadele bune, iar diferența nu e semnificativă (p 0,06).
- Ce înseamnă pentru CryptoIntel: panoul Smart Money e util ca imagine a pieței, dar raportul „top traderi vs mulțime”
  de pe Binance nu e un semnal de tranzacționare. Testul **nu** acoperă datele Hyperliquid din colectorul lui Mihai
  (istoric de doar câteva zile).
- Contorul cumulat de ipoteze testate: 197 → **199**. Holm pe 199 nu schimbă nimic.
