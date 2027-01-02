# Lot ED — preînregistrare: dobânda de depunere stablecoin pe Aave (levierul DeFi) → ETH (31 dec. 2026, idee proprie)

Regulile au fost fixate în cod (`loted.py`, `sig2.py` = copia motorului din DU) înainte de orice rulare cu semn. S-a rulat
doar etapa de putere, fără semn (`mde_ED.json`).

**Unitatea:** bani, % din notional, perpetua ETHUSDT Binance, net de comision 2 × 0,05%, slippage și funding real, o singură
intrare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- Funding-ul (levierul pe perpetue) a fost testat în multe loturi.
- Dobânzile de împrumut DeFi (Aave, Compound) nu apar în niciun lot: căutare „aave”, „borrow”, „dobând”, „lending”;
  apar doar ca nume de monedă.
- Levierul on-chain în stablecoin e altă piață și alți jucători decât funding-ul. ED e nou și se socotește (2 ipoteze, din
  care 1 rulată).

## Mecanismul invocat
Pe Aave, dobânda de depunere USDC/USDT crește când mulți împrumută stablecoin, de obicei cu ETH drept garanție, ca să
cumpere mai mult. O dobândă anormal de mare arată levier aglomerat pe ETH, iar prețul ar urma să se corecteze. Direcția e
contrariană, fixată acum, ca la funding.

## Date (gratuite)
- DeFiLlama yields `/chart/<pool>`, câmpul `apyBase`, zilnic.
- Aave v3 Ethereum USDC (`aa70268e…`) și USDT (`f981a304…`), din feb. 2023. Istoricul ratei de împrumut e doar în
  varianta plătită DefiLlama, așa că folosesc dobânda de depunere, care urmează direct gradul de utilizare.
- Aave v2 nu mai apare în lista publică, iar Compound v2 are `apyBase` abia din aug. 2022 și utilizare în declin.
  Rămâne Aave v3.

## Regula (fără privire în viitor)
- a(D) = media `apyBase` USDC și USDT în ziua D. q(D) = percentila față de cele 180 de zile anterioare (≥ 120).
- **H1:** q ≥ 0,9 → **SHORT** ETHUSDT.
- **H2:** q ≤ 0,1 → **LONG** ETHUSDT.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**; 72h e descriptiv. Pauză de 3 zile.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de zile aleatoare din același an, la > 14 zile, de aceeași parte a EMA200 orare (ETH), același
  sens.
- **Null C:** zile cu q între 0,40 și 0,60, potrivite pe randamentul ETH în ziua D, până la 20, același sens.
- Câștigător = toate cele 6 criterii (Holm m = 2; ani pozitivi doar cei cu ≥ 20 de evenimente). Holm cumulat pe 320
  (contorul e 304 înainte de ED).

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | Pe ani | Decizie |
|---|---|---|---|---|---|
| H1 dobândă sus → short ETH | 101 | 2,97% | **1,58%** | 2023: 34, 2024: 32, 2025: 17, 2026: 18 | **rulează** |
| H2 dobândă jos → long ETH | 69 | 3,56% | 2,29% | 2023: 1, 2024: 19, 2025: 30, 2026: 19 | **sărit** |

Holm în lot rămâne pe m = 2, ca la BW. Contorul urcă de la 304 la 305.
