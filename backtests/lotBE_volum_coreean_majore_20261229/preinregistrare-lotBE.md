# Lot BE — preînregistrare: CONFIRMAREA lotului BC pe monedele excluse din univers („văzute”) (29 dec. 2026)

**Contextul:** BC H2 (short la 72h după un salt al ponderii volumului Upbit) e câștigător pe lot, dar
neconfirmat. Confirmarea pe Bithumb (BD, BD2) nu are putere. Aici încerc altă sursă de date nevăzute: cele
**42 de monede** care au istoric Upbit, dar au fost scoase din universul de cercetare cu motivul „văzut”. Sunt
BTC, ETH, SOL, XRP, DOGE, ADA, AVAX, LINK, BNB, SUI, TRX și altele, în general monede mari.

Au fost folosite la strategii mai vechi (M1, DW3 etc.), dar **semnalul BC nu a fost calculat niciodată pe
ele**: `pairs()` din BC citește doar universul A ∪ seif. Pentru ipoteza BC sunt monede nevăzute. Perioada e
aceeași.

Regulile sunt scrise înainte de descărcarea datelor Binance pentru aceste monede și înainte de orice
numărătoare.

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile
sunt în aceeași unitate.

## Regula (copie exactă a BC H2)
- Sursa: Upbit (ziua 00:00–24:00 UTC), pragul de ≥ 1 mld. KRW, verificarea „aceeași monedă” prin prima de preț
  (±20%), z pe 30 de zile (≥ 20 valide).
- **Referința zilnică (mediana) se calculează pe aceleași monede ca în BC** (universul A ∪ seif) și se aplică
  monedelor noi. Astfel „activitatea coreeană generală” e măsurată identic, iar monedele noi nu își
  influențează propria referință.
- **Eveniment:** z ≥ 2,5 → **SHORT** la D+1 01:00 UTC, **ieșire după 72h**, pauză de 3 zile.
- Lichiditatea ≥ 10 mil. USDT/zi, costurile din evkit, fereastra 1 mar. 2020 – 26 nov. 2026.

## Ipoteza de confirmare (una singură) și contor
**C1:** media netă la 72h > 0. Contorul cumulat crește de la 166 la **167** doar dacă se rulează.

## Null-uri (identice cu BC)
- **Null B (regim):** zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h, același
  sens, aceeași oră de intrare.
- **Null C (aceeași mișcare, volum coreean normal):** zile cu |z| < 1 și randament apropiat în ziua D.

## Criteriul de CONFIRMARE (toate)
1. Media netă la 72h > 0, cu p < 0,05.
2. Diferența față de null B > 0, cu p < 0,05.
3. Diferența față de null C > 0, cu p < 0,05.
4. ≥ 2/3 dintre anii cu ≥ 20 de evenimente au media pozitivă.
5. Media fără primele 5% cele mai bune evenimente e > 0.

**Dacă BE confirmă,** BC H2 trece pe lista „pentru 4 ianuarie” ca **candidat confirmat pe alte monede**, cu
mențiunea că perioada e comună. **Dacă nu,** rămâne neconfirmat.

## Puterea testului
MDE la 72h (deff 3, calculat conservator cu m = 2, ca la BD), doar din numărători și dispersie nesemnată,
înainte de rularea cu semn. **Se rulează doar dacă MDE ≤ 1,3%**, efectul de confirmat. Altfel BE e fără putere.

## Limitări declarate dinainte
- Monedele mari au volatilitate mai mică și sunt mai bine arbitrate. Un efect real, dar proporțional cu
  volatilitatea, ar fi aici mai mic decât 1,3%. Un eșec cântărește deci mai puțin decât un succes, la fel ca
  la BD2.
- Doar piețele Upbit active azi.

## Rezultatul etapei MDE (doar numărători și dispersie nesemnată): FĂRĂ PUTERE
- 42 de perechi, din care 38 de monede cu z; 40.996 de zile-monedă; **690 de evenimente** pe 36 de monede
  (2021: 74 … 2025: 142). Cost mediu 0,19%.
- σ 72h 10,0%, **MDE 72h 2,04%** (deff 3, m = 2; cu ICC 0,2: 1,23%), peste pragul de 1,3% fixat mai sus.
  **BE = fără putere.** Etapa cu semn nu se rulează, iar contorul rămâne 166.
- **Concluzie despre confirmare:** cu datele existente, BC H2 nu poate fi confirmat după standardul
  programului. Bithumb (BD, BD2) și monedele mari (BE) nu au destule evenimente. Mă opresc aici cu căutarea
  unui set de confirmare, ca să nu aleg un test după ce îi văd puterea.
