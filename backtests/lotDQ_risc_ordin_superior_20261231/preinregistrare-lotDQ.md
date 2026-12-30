# Lot DQ — preînregistrare: risc de ordin superior — vol-of-vol, coasimetrie, beta în scădere, transversal (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
Programul a clasat monedele după trei măsuri de risc:
- CC: volatilitatea idiosincratică (IVOL);
- CD: beta simplu;
- CS: asimetria **proprie** a randamentelor, împreună cu MAX (DJ).

Cele trei măsuri de aici sunt altele, fiecare cu literatura ei:
- **vol-of-vol:** cât de nesigur e riscul (Baltussen–van Bekkum–van der Grient 2018: VoV mare → randamente mici);
- **coasimetria sistematică** (Harvey–Siddique 2000: coasimetria negativă cere o primă);
- **beta în zilele de scădere** (Ang–Chen–Xing 2006: beta mare în scădere cere o primă).

DQ e nou și se socotește (3 ipoteze).

## Regula (fără privire în viitor)
- Formările sunt la fiecare 3 zile F, pe grila CS, pe randamentele zilnice F−60 … F−1 (≥ 50 de zile). Piața: m(d) =
  mediana transversală.
- **VoV** = abaterea / media volatilității rulante pe 10 zile.
- **COSK** = E[eᵢ · eₘ²] / (√E[eᵢ²] · E[eₘ²]), cu eᵢ = reziduul față de piață și eₘ = m − media lui m.
- **BDN** = cov(rᵢ, m | m < media) / var(m | m < media), cu ≥ 15 zile de scădere.
- Decile cu ≥ 50 de monede.
- **H1:** VoV decila de sus → **SHORT**.
- **H2:** COSK decila de jos (cea mai negativă) → **LONG**.
- **H3:** BDN decila de sus → **LONG**.
- Intrarea e la F 01:00 UTC, **ieșirea după 72h (primar)**.

## Null-uri, criterii, contor, putere
- **Null B:** formări aleatoare ale aceleiași monede, din același an, de aceeași parte a EMA200, același sens.
- **Null C:** decilele 5–6 la aceeași formare.
- Câștigător = toate 6 (Holm m = 3). Holm cumulat pe 320 (contorul e 289 înainte de DQ).
- **Poarta:** MDE 72h ≤ 2% în ambele variante.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | formări | σ 72h | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 VoV sus → short | 7.667 | 704 | 19,8% | 1,26% | 1,15% | **rulează** |
| H2 COSK jos → long | 8.294 | 704 | 12,1% | 0,74% | 1,02% | **rulează** |
| H3 BDN sus → long | 7.667 | 704 | 14,9% | 0,95% | 1,20% | **rulează** |

- Toate trei au putere. Contorul urcă de la 289 la 292.
