# Lot DV — preînregistrare: rotația de lichiditate USDT → USDC → BTC (31 dec. 2026, idee de la Mihai)

Regulile au fost fixate în cod (`lotdv.py`, `sig2.py` = copia motorului din DU) înainte de orice rulare cu semn. S-a rulat
doar etapa de putere, fără semn (`mde_DV.json`).

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision 2 × 0,05%, slippage și funding real, o singură
intrare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- **BW** a folosit **suma** USDT + USDC (emisiunea netă totală).
- **CH/CJ** au folosit soldurile de stablecoin ale burselor.
- **BB** a folosit prima de preț Coinbase.
- **CL** a folosit dominanța stablecoin-urilor în capitalizarea totală.
- Niciunul nu a folosit **cota USDC în oferta USDT + USDC**, adică rotația dintre ele. DV e nou și se socotește
  (2 ipoteze).

## Mecanismul invocat
USDC e stablecoin-ul banilor americani și instituționali (Coinbase, ETF-uri, fonduri). USDT e lichiditatea offshore și de
retail. Când cota USDC crește repede, intră bani instituționali din SUA, iar BTC ar urma să urce. Când scade repede, banii
americani ies sau lichiditatea se mută offshore, iar BTC ar urma să scadă.

## Date (gratuite)
DeFiLlama Stablecoins API, `stablecoincharts/all` pentru USDT (id 1) și USDC (id 2). E aceeași descărcare ca la BW
(`.cache/lotBW/stable.json`): oferta circulantă zilnică, în USD.

## Regula (fără privire în viitor)
- s(D) = USDC / (USDT + USDC); x(D) = s(D) − s(D − 7).
- p(D) = percentila lui x(D) față de cele 365 de zile anterioare (≥ 300 de valori), fără ziua D.
- **H1:** p ≥ 0,90 → **LONG** BTCUSDT.
- **H2:** p ≤ 0,10 → **SHORT** BTCUSDT.
- Intrarea e la D+1 01:00 UTC, ca în BW. **Ieșirea după 24h (primar)**, ca în BW; 72h e descriptiv. Pauză de 3 zile pe
  ipoteză.
- Fereastra e mar. 2020 – nov. 2026, iar costurile vin din evkit.
- Episodul de depeg USDC din mar. 2023 rămâne în date: regula e mecanică și nu exclude nimic.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de zile aleatoare din același an, la > 14 zile, de aceeași parte a EMA200 orare, același sens.
- **Null C (fără rotație):** zile cu p între 0,40 și 0,60, potrivite pe randamentul BTC în ziua D, până la 20; același
  sens.
- Câștigător = toate cele 6 criterii (Holm m = 2; ani pozitivi doar cei cu ≥ 20 de evenimente). Holm cumulat pe 320
  (contorul e 294 după DU).

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE 24h deff 3 | MDE pe clustere | Pe ani |
|---|---|---|---|---|---|
| H1 (USDC urcă → long) | 114 | 3,53% | **1,77%** | 1,02% | 2020: 18, 2021: 16, 2022: 17, 2023: 8, 2024: 27, 2025: 17, 2026: 11 |
| H2 (USDC scade → short) | 100 | 2,97% | **1,58%** | 0,91% | 2020: 2, 2021: 14, 2022: 25, 2023: 13, 2024: 12, 2025: 20, 2026: 14 |

Ambele trec poarta, deci **rulează**. Contorul urcă de la 294 la 296.

Criteriul „2/3 din ani pozitivi” va avea puțini ani cu ≥ 20 de evenimente (H1: 2024; H2: 2022, 2025). Regula rămâne cea
fixată, fără ajustare.
