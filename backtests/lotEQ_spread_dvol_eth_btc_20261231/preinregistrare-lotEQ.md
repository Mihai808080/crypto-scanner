# Lot EQ — preînregistrare: spread-ul de volatilitate implicită DVOL ETH − BTC → pereche ETH/BTC (31 dec. 2026)

Regulile au fost fixate în cod (`loteq.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_EQ.json`).

**Unitatea:** bani, % din capitalul total alocat, jumătate pe fiecare picior (neutru în dolari). Rezultatul e net de
comision și slippage pe ambele picioare și de funding-ul real pe ambele.

## Verificarea registrului
- Nivelul și saltul DVOL / BVOL au fost testate pe fiecare monedă în parte: CB (salt), CC, CO-H2 și EN (prima de
  varianță).
- **Diferența de volatilitate implicită dintre ETH și BTC**, ca semnal pentru randamentul relativ ETH/BTC, nu apare în
  niciun lot. Nicio perechea ETH/BTC nu a fost tranzacționată pe un semnal din opțiuni. DL (perechi Gatev) a folosit
  doar prețuri. Ideea e nouă și se socotește (2 ipoteze).

## Mecanismul invocat
- Când opțiunile ETH devin mult mai scumpe decât cele BTC față de istoria recentă, piața plătește o primă de asigurare
  pe ETH în raport cu BTC.
- Ca la prima de varianță, prima se încasează prin randamentul relativ ulterior. **Direcția e contrariană, declarată
  dinainte, pe ambele părți.**

## Date (gratuite)
- DVOL Deribit BTC și ETH, zilnic, 24 mar. 2021 – 1 dec. 2026 (cache-ul lotului EN, `fetch_dvol.py`).
- Perpetuele Binance ETHUSDT și BTCUSDT, 1h (evkit).

## Regula
- x(D) = DVOL ETH − DVOL BTC la sfârșitul zilei D (valoarea de la D+1 00:00).
- p(D) = percentila față de cele 180 de zile anterioare (≥ 90).
- **H1:** p ≥ 0,9 → **LONG ETH / SHORT BTC**. **H2:** p ≤ 0,1 → **SHORT ETH / LONG BTC**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**; 72h e descriptiv. Pauză de 1 zi.
- Randamentul e (ETH − BTC) / 2 × direcție, plus funding-ul pe ambele picioare. Costul e media costurilor celor două
  picioare (comision 0,05%/parte, slippage după lichiditate). Ambele picioare trebuie să aibă lichiditate ≥ 10 mil. $.

## Null-uri, criterii, contor
- **Null B:** zile aleatoare din același an, de aceeași parte a EMA200 orare a raportului ETH/BTC, aceeași direcție.
- **Null C:** zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul zilei D al raportului ETH/BTC.
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**. Contorul ajunge de la 320
  la 322.

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|
| H1 spread sus → long ETH / short BTC | 366 | 1,21% | **0,34%** | 0,19% | 2021: 7, 2022: 88, 2023: 25, 2024: 103, 2025: 134, 2026: 9 |
| H2 spread jos → short ETH / long BTC | 376 | 0,80% | **0,22%** | 0,13% | 2021: 12, 2022: 56, 2023: 174, 2024: 17, 2025: 33, 2026: 84 |

Ambele trec, deci **rulează**.

**Notă:** costul pe capitalul total e ~0,14%, comparabil cu σ 24h de 0,8–1,2%. Pragul de cost e mare față de mișcare.
