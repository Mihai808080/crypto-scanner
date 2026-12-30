# Lot DE — preînregistrare: vârsta perpetuei și tendința volumului, transversal (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- CT a testat *evenimentul* listării unei perpetue (deriva de după listare). A fost sărit fără putere.
- BN a testat șocul de volum de o zi (z ≥ 2,5) și a fost respins.
- Nimic n-a folosit vârsta ca **clasament transversal** sau tendința volumului pe termen mediu (30 față de 90 de zile).
  Ambele sunt noi și se socotesc.

## Ideea
- **H1:** perpetuele noi au oferta în creștere, vânzători timpurii și entuziasm de listare care se stinge. Ar trebui să
  rămână în urma celor vechi.
- **H2:** volumul în creștere pe o lună arată atenție nouă (ipoteza atenției), care ar trebui să împingă prețul în sus.

## Regula (fără privire în viitor)
- Formările sunt la fiecare 3 zile F, la 00:00 UTC, pe grila CS. Randamentele, costurile și lichiditatea (≥ 10 mil. USDT/zi)
  vin din cache-ul lotului CS.
- AGE = zile de la prima lumânare orară a perpetuei (≥ 30). VTR = volumul mediu zilnic pe F−30 … F−1 / volumul mediu zilnic
  pe F−90 … F−1 (≥ 80 de zile cu volum).
- Decile pe monedele eligibile, cu ≥ 50 la formare.
- **H1:** decila de jos după AGE (cele mai noi) → **SHORT**.
- **H2:** decila de sus după VTR (volum în creștere) → **LONG**.
- Intrarea e la F 01:00 UTC, **ieșirea după 72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii, contor, putere
- **Null B:** formări aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200, același sens.
- **Null C:** decilele 5–6 la aceeași formare, același sens.
- Câștigător = toate 6 (Holm m = 2 în lot, null B ≥ 95%, diferențele față de null B și față de null C cu p < 0,05, ani
  pozitivi ≥ 2/3, pozitiv fără primele 5%).
- Holm cumulat pe **280** (contorul e 266 înainte de DE).
- **Poarta:** MDE 72h ≤ 2% în ambele variante (deff 3 și pe clustere-formări).

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | formări | σ 72h | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 cele mai noi → short | 8.598 | 704 | 22,6% | 1,30% | 1,19% | **rulează** |
| H2 volum în creștere → long | 7.249 | 699 | 17,0% | 1,07% | 1,18% | **rulează** |

- Ambele au putere, deci rulează cu semn (Holm m = 2). Contorul urcă de la 266 la 268.
