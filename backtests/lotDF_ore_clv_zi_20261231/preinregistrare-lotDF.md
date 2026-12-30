# Lot DF — preînregistrare: orele SUA vs. Asia, poziția închiderii (CLV), sezonalitatea zilei din săptămână — transversal (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- BS a folosit **ponderea volumului** din orele asiatice, ca eveniment.
- BZ a testat **calendarul** (fiecare luni, pe BTC și pe coș).
- CQ a folosit A/D (care conține CLV) doar ca **divergență** în timp.
- Nimic n-a clasat monedele după *randamentul* din orele SUA față de orele Asiei („tug of war”, Lou–Polk–Skouras), după
  CLV mediu pe o săptămână, sau după sezonalitatea proprie a zilei din săptămână (Keloharju–Linnainmaa–Nyberg).
  Toate trei sunt noi și se socotesc.

## Regula (fără privire în viitor)
- Formările sunt la fiecare 3 zile F, la 00:00 UTC, pe grila CS. Randamentele, costurile și lichiditatea vin din cache-ul
  CS. Caracteristicile se calculează doar din zile complete de 24 de bare orare, înainte de F.
- **TOW** = suma randamentelor log ale barelor 13:00–20:00 UTC minus suma barelor 00:00–07:00 UTC, pe F−30 … F−1
  (≥ 25 de zile).
- **CLV** = media pe F−7 … F−1 a (2·close − high − low) / (high − low) zilnic (≥ 6 zile).
- **WDS** = media randamentului zilei (open 00:00 → close 23:59) din aceeași zi a săptămânii ca F, pe ultimele 52 de
  săptămâni (≥ 40 de valori).
- Decile cu ≥ 50 de monede la formare.
- **H1:** TOW decila de sus (urcă în orele SUA, coboară în orele Asiei) → **LONG**, ieșire după 72h.
- **H2:** CLV decila de sus (închideri aproape de maxim) → **LONG**, ieșire după 72h.
- **H3:** WDS decila de sus (ziua asta a săptămânii e istoric bună pentru monedă) → **LONG**, ieșire după **24h**
  (primar; poziția acoperă chiar ziua F).

## Null-uri, criterii, contor, putere
- **Null B:** formări aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200, același sens.
- **Null C:** decilele 5–6 la aceeași formare.
- Câștigător = toate 6 (Holm m = 3 în lot). Holm cumulat pe **280** (contorul e 268 înainte de DF).
- **Poarta:** MDE la orizontul primar ≤ 2% în ambele variante (deff 3 și pe clustere-formări).

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | formări | σ | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 TOW sus → long 72h | 8.054 | 704 | 20,7% | 1,29% | 1,17% | **rulează** |
| H2 CLV sus → long 72h | 8.120 | 704 | 19,1% | 1,19% | 1,09% | **rulează** |
| H3 WDS sus → long 24h | 5.022 | 591 | 7,2% | 0,57% | 0,68% | **rulează** |

- Toate trei au putere, deci rulează cu semn (Holm m = 3). Contorul urcă de la 268 la 271.

## Rezultat (rulare cu semn, după publicarea etapei de putere): TOATE RESPINSE
| Ipoteza | primar net | p | brut / cost | față de null B | față de null C | fără top 5% |
|---|---|---|---|---|---|---|
| H1 TOW sus → long 72h | −0,15% | 0,71 | +0,11% / 0,25% | −0,06% (p 0,89) | +0,31% (p 0,19) | −2,56% |
| H2 CLV sus → long 72h | +0,02% | 0,95 | +0,29% / 0,27% | +0,50% (p 0,16) | +0,41% (p 0,074) | −2,23% |
| H3 WDS sus → long 24h | −0,14% | 0,51 | +0,11% / 0,25% | −0,11% (p 0,61) | +0,09% (p 0,35) | −1,12% |

- Nicio ipoteză nu trece Holm în lot. H2 îndeplinește doar 2 criterii din 6 (null B 100%, ani 2/3).
- Concluzie: nici orele în care urcă o monedă, nici unde închide în range, nici ziua bună din săptămână nu dau un câștig
  peste cost.
