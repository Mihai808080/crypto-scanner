# Lot DY — preînregistrare: pozițiile din raportul CFTC COT pe CME Bitcoin → BTC (31 dec. 2026, idee proprie)

Regulile au fost fixate în cod (`lotdy.py`, `sig2.py` = copia motorului din DU) înainte de orice rulare cu semn. S-a rulat
doar etapa de putere, fără semn (`mde_DY.json`).

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision 2 × 0,05%, slippage și funding real, o singură
intrare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- „COT”, „CFTC”, „Commitments” și „asset manager” nu apar în niciun lot.
- Din familia CME s-au testat doar basis-ul (CK) și gap-ul de weekend (DW). DY e nou și se socotește (2 ipoteze).

## Mecanismul invocat
Raportul săptămânal CFTC „Traders in Financial Futures” arată cum își schimbă poziția pe CME Bitcoin două tipuri de
jucători mari:
- **managerii de active** (fonduri, instituții);
- **fondurile cu levier** (hedge funds, CTA).

Dacă schimbarea lor de poziție e informată, BTC ar urma direcția în zilele de după publicare.

## Date (gratuite)
- `publicreporting.cftc.gov`, setul TFF futures-only, codul pieței 133741 (BITCOIN – CME): 456 de rapoarte, apr. 2018 –
  dec. 2026.
- Pozițiile sunt de marți; raportul se publică vineri la 15:30 New York, iar în săptămânile cu sărbători mai târziu.

## Regula (fără privire în viitor)
- Cota netă a grupului = (long − short) / open interest. x = cota din raportul curent minus cota din raportul precedent.
- **Intrarea** e la prima zi de luni, ora 21:00 UTC, aflată la ≥ 6 zile după data raportului. E după orice publicare
  întârziată de sărbători (cel târziu luni 15:30 New York = 19:30–20:30 UTC).
- **Exclus:** rapoartele din 30 sept. 2025 – 31 ian. 2026. În shutdown-ul guvernului SUA, CFTC le-a publicat cu
  săptămâni de întârziere.
- **H1 (managerii de active)** și **H2 (fondurile cu levier)**: x > 0 → **LONG** BTCUSDT, x < 0 → **SHORT**. Se
  tranzacționează toate săptămânile, fără scanare de praguri.
- **Ieșirea după 72h (primar)**; 24h e descriptiv. Fereastra e oct. 2019 – nov. 2026.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de alte zile de luni la 21:00 din același an, la > 14 zile, de aceeași parte a EMA200 orare,
  același sens.
- **Null C (semnal slab):** săptămâni în care |x| e în treimea de jos față de ultimele 52 de rapoarte (≥ 26), același
  sens, potrivite pe randamentul BTC de duminică (bandă max(1%, 25%)), până la 20.
- Câștigător = toate cele 6 criterii (Holm m = 2; ani pozitivi doar cei cu ≥ 20 de evenimente). Holm cumulat pe 320
  (contorul e 299 înainte de DY).

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 436 de săptămâni cu x, din care **339 de evenimente** în fereastră. H1 are 165 de longuri, H2 are 177.
- Pe ani: 2020: 49, 2021: 52, 2022: 52, 2023: 52, 2024: 53, 2025: 39, 2026: 42.
- σ 72h 5,63%, **MDE 1,63%** (deff 3) și 0,94% (iid), la fel pentru ambele: aceleași săptămâni, alt sens.
- Ambele trec, deci **rulează**. Contorul urcă de la 299 la 301.
