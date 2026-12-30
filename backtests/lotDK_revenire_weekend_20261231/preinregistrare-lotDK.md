# Lot DK — preînregistrare: revenirea după weekend, transversal (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- BP a folosit *volumul* de weekend (sărit fără putere).
- BZ a testat calendarul zilei de luni pe BTC și pe coș (respins).
- „Ziua extremă” și CZ au clasat după o singură zi, fără să deosebească weekendul.
- Nimic n-a clasat monedele după **randamentul din weekend** pentru o inversare de luni. DK e nou și se socotește.

## Ideea
În weekend lichiditatea e mică și tranzacționează mai ales retailul. Mișcările mari ale unei monede față de celelalte ar
trebui să se corecteze când revin banii instituționali, de luni.

## Regula (fără privire în viitor)
- În fiecare duminică D: W(i) = r(i, sâmbătă) + r(i, duminică), cu r = open(ziua următoare 00:00) / open(00:00) − 1, pe
  perpetue lichide (cache-ul zilnic al lotului CZ, ≥ 50 de monede).
- Decile după W.
- **H1:** decila de sus (au urcat cel mai mult în weekend) → **SHORT**.
- **H2:** decila de jos (au scăzut cel mai mult) → **LONG**.
- Intrarea e luni la 01:00 UTC, **ieșirea după 72h (primar)**; 24h e descriptiv. Costurile vin din evkit.

## Null-uri, criterii, contor, putere
- **Null B:** 100 de zile aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200, același sens.
- **Null C:** decilele 5–6 în aceeași duminică, același sens.
- Câștigător = toate 6 (Holm m = 2). Holm cumulat pe **320** (contorul e 277 înainte de DK). Clusterele sunt
  duminicile.
- **Poarta:** MDE 72h ≤ 2% în ambele variante (deff 3 și pe clustere).

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 302 duminici cu ≥ 50 de monede.

| Ipoteza | evenimente | duminici | σ 72h | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 au urcat cel mai mult → short | 3.453 | 302 | 25,0% | **2,27%** | 1,84% | **sărită** (> 2%) |
| H2 au scăzut cel mai mult → long | 3.726 | 302 | 17,6% | 1,54% | 1,78% | **rulează** |

- Rulează doar H2, cu Holm în lot tot pe m = 2. Contorul urcă de la 277 la 278.

## Rezultat (rulare cu semn, după publicarea etapei de putere): H2 RESPINS
| H2 au scăzut cel mai mult în weekend → long | 24h | **72h (primar)** |
|---|---|---|
| net / tranzacție | −0,31% (p 0,43) | **−0,11%** (p 0,85) |
| brut / cost | −0,06% / 0,25% | +0,14% / 0,25% |
| față de null B | −0,17% (p 0,66) | −0,09% (p 0,88) |
| față de null C (decilele 5–6) | +0,15% (p 0,42) | +0,10% (p 0,74) |
| fără primele 5% | −1,77% | −2,54% |

- Niciun criteriu de câștigător nu e îndeplinit. Perdantele din weekend nu revin luni mai mult decât restul pieței.
