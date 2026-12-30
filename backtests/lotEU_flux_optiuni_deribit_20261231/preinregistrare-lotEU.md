# Lot EU — preînregistrare: fluxul de opțiuni BTC Deribit, ponderea put-urilor în cumpărările inițiate de taker (31 dec. 2026)

Regulile au fost fixate în cod (`loteu.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_EU.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Din opțiuni s-au testat până acum:
  - prețul riscului: skew-ul (CI), nivelul și saltul volatilității implicite (CB, CC, EN, EP) și diferența ETH − BTC
    (EQ);
  - expirarea (DO).
- **Fluxul** (cine cumpără put-uri și cine cumpără call-uri) n-a fost testat niciodată. Ideea e nouă și se socotește: 2
  ipoteze, contorul ajunge de la 330 la 332.

## Mecanismul invocat
Pan și Poteshman (2006): raportul put/call al cumpărărilor deschise prezice randamentele, pentru că traderii informați
folosesc opțiunile pentru levier. Aici se folosește cel mai apropiat echivalent public: cantitatea cumpărată de
inițiatorul tranzacției (taker). Direcția e declarată dinainte: **informată** (multe put-uri → scădere).

## Date (gratuite)
- Toate tranzacțiile publice de opțiuni BTC de pe `history.deribit.com`, pe zile UTC întregi, din 21 nov. 2024
  (începutul arhivei publice) până pe 30 nov. 2026. Sunt **740 de zile, fără eșecuri** de descărcare
  (`fetch_flux.py`).
- Se păstrează doar sumele pe zi (`.cache/lotEU/flux.jsonl`). Media e ~10.000 de tranzacții pe zi.

## Regula
- x(D) = bP / (bP + bC): cantitatea în BTC cumpărată de taker pe put-uri, raportată la put-uri plus call-uri. Ziua e
  validă cu ≥ 1.000 de tranzacții.
- p(D) = percentila față de cele 60 de zile anterioare (≥ 40).
- **H1:** p ≥ 0,9 → **SHORT BTC**. **H2:** p ≤ 0,1 → **LONG BTC**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**; 72h e descriptiv. Pauză de 1 zi.

## Null-uri, criterii
- **Null B:** motorul sig2.
- **Null C:** zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul BTC din ziua D.
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**.
- Criteriul „ani” are doar 2 ani (2025, 2026), deci ambii trebuie să fie pozitivi.

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|
| H1 put-uri cumpărate → short | 93 | 2,45% | **1,36%** | 0,78% | 2025: 41, 2026: 52 |
| H2 call-uri cumpărate → long | 84 | 1,95% | **1,14%** | 0,66% | 2025: 43, 2026: 41 |

Ambele trec, deci **rulează**.

**Limită declarată:** istoricul are doar 2 ani. Chiar un rezultat bun ar avea nevoie de confirmare înainte.
