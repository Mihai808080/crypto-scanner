# Lot DJ — preînregistrare: MAX („loterie”) și momentumul rezidual, transversal (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- CS a testat **asimetria** randamentelor (momentul 3), iar CC volatilitatea idiosincratică.
- **MAX** (cea mai mare zi din ultima lună, Bali–Cakici–Whitelaw 2011) e o anomalie separată în literatură, prezentă
  chiar și după controlul pe asimetrie.
- Momentumul simplu (BR) a fost respins. **Momentumul rezidual** (după scoaterea pieței, standardizat, Blitz–Huij–Martens
  2011) n-a fost testat.
- Ambele sunt noi și se socotesc.

## Regula (fără privire în viitor)
- Formările sunt la fiecare 3 zile F, pe grila CS. Randamentele zilnice r(i, d) pe F−30 … F−1 vin din cache-ul CS
  (≥ 25 de zile). Piața: m(d) = mediana transversală a lui r(·, d) (≥ 20 de monede).
- MAX = max r(i, d) pe fereastră.
- RM = suma rezidualelor / abaterea lor standard, din regresia r(i, d) = a + b · m(d) pe fereastră.
- Decile cu ≥ 50 de monede.
- **H1:** MAX decila de sus → **SHORT**.
- **H2:** RM decila de sus → **LONG**.
- **H3:** RM decila de jos → **SHORT**.
- Intrarea e la F 01:00 UTC, **ieșirea după 72h (primar)**.

## Null-uri, criterii, contor, putere
- **Null B:** formări aleatoare ale aceleiași monede, același an, aceeași parte a EMA200, același sens.
- **Null C:** decilele 5–6 la aceeași formare.
- Câștigător = toate 6 (Holm m = 3). Contorul e 274 înainte de DJ și poate trece de 280, deci Holm cumulat se face de
  acum pe **320**.
- **Poarta:** MDE 72h ≤ 2% în ambele variante.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | formări | σ 72h | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 MAX sus → short | 8.054 | 704 | 22,6% | 1,41% | 1,34% | **rulează** |
| H2 RM sus → long | 8.054 | 704 | 12,5% | 0,78% | 1,07% | **rulează** |
| H3 RM jos → short | 8.688 | 704 | 12,3% | 0,74% | 1,02% | **rulează** |

- Toate trei au putere, deci rulează cu semn (Holm m = 3). Contorul urcă de la 274 la 277.

## Rezultat (rulare cu semn, după publicarea etapei de putere): TOATE RESPINSE
| Ipoteza | 72h net (primar) | p | brut / cost | față de null B | față de null C | fără top 5% |
|---|---|---|---|---|---|---|
| H1 MAX sus → short | −0,25% | 0,54 | −0,02% / 0,23% | +0,42% (p 0,31) | −0,16% (p 0,55) | −1,99% |
| H2 RM sus → long | −0,34% | 0,33 | −0,07% / 0,27% | +0,16% (p 0,64) | +0,13% (p 0,42) | −2,05% |
| H3 RM jos → short | +0,06% | 0,86 | +0,33% / 0,27% | +0,10% (p 0,77) | +0,14% (p 0,34) | −1,25% |

- H1 bate doar null B (99%), adică short pe monede care tocmai au avut o zi foarte bună e mai bun decât un short
  oarecare. Dar nu e mai bun decât mijlocul clasamentului. Niciun criteriu complet.
- Concluzie: nici „loteria” (MAX), nici momentumul curățat de piață nu dau ceva peste cost pe 72h.
