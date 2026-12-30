# Lot DN — preînregistrare: întârzierea prețului (Hou–Moskowitz), transversal (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- AL (lead-lag pe beta) și BK (decalajul față de grup) au testat *recuperarea* unei monede rămase în urmă după o mișcare
  anume, adică un eveniment.
- CC (IVOL) și CD (beta) au clasat după risc.
- Nimic n-a clasat monedele după **cât de încet încorporează piața** (măsura D1 a lui Hou–Moskowitz). Literatura vede la
  ea o primă de neglijare și de frecare: monedele lente câștigă mai mult.
- DN e nou și se socotește (2 ipoteze).

## Regula (fără privire în viitor)
- Formările sunt la fiecare 3 zile F, pe grila CS. Pe zilele F−60 … F−1 (≥ 50 de zile complete, randamente zilnice din
  cache-ul CS) se calculează:
  - piața: m(d) = mediana transversală;
  - regresia restrânsă: r(i, d) = a + b₀ · m(d);
  - regresia completă: r(i, d) = a + Σₖ₌₀..₄ bₖ · m(d − k);
  - **D1 = 1 − R²_restrânsă / R²_completă**.
- Decile cu ≥ 50 de monede.
- **H1:** D1 decila de sus (cele mai lente) → **LONG**.
- **H2:** D1 decila de jos (cele mai rapide) → **SHORT**.
- Intrarea e la F 01:00 UTC, **ieșirea după 72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii, contor, putere
- **Null B:** formări aleatoare ale aceleiași monede, din același an, de aceeași parte a EMA200, același sens.
- **Null C:** decilele 5–6 la aceeași formare.
- Câștigător = toate 6 (Holm m = 2). Holm cumulat pe 320 (contorul e 281 înainte de DN).
- **Poarta:** MDE 72h ≤ 2% în ambele variante.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | formări | σ 72h | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 cele mai lente → long | 7.667 | 704 | 20,8% | 1,27% | 1,11% | **rulează** |
| H2 cele mai rapide → short | 8.294 | 704 | 10,1% | 0,59% | 0,98% | **rulează** |

- Ambele au putere, deci rulează cu semn. Contorul urcă de la 281 la 283.

## Rezultat (rulare cu semn, după publicarea etapei de putere): AMBELE RESPINSE
| Ipoteza | 72h net (primar) | p | brut / cost | față de null B | față de null C | fără top 5% |
|---|---|---|---|---|---|---|
| H1 cele mai lente → long | −0,32% | 0,39 | −0,07% / 0,25% | −0,75% (p 0,045, mai rău) | +0,15% (p 0,54) | −2,72% |
| H2 cele mai rapide → short | −0,16% | 0,62 | +0,12% / 0,28% | −0,25% (p 0,45) | −0,09% (p 0,39) | −1,28% |

- Niciun criteriu de câștigător nu e îndeplinit.
- Monedele lente se descurcă **mai rău** decât în zilele lor obișnuite (null B, p 0,045). Nu există nicio primă pentru
  întârziere.
