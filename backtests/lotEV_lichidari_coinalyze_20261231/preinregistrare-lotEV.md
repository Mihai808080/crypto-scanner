# Lot EV — preînregistrare: lichidările zilnice reale long / short (Coinalyze), transversal (31 dec. 2026)

Regulile au fost fixate în cod (`lotev.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_EV.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Lotul S a folosit o **aproximare** a lichidărilor pe 5 minute (căderea OI plus bara de preț), pe 1–4h, și a fost
  respins.
- Lichidările **reale**, pe zile, pe fiecare monedă, n-au fost testate. Nici asimetria long / short pe o săptămână (ideea
  lui Muse, 30 dec.) n-a fost testată.
- EV e nou și se socotește. H2 e sărit la etapa de putere, deci rulează 3 ipoteze, iar contorul ajunge de la 332 la
  335.

## Date
- Coinalyze API, cont gratuit făcut de Mihai pe 30 dec. Cheia e locală, în variabila de utilizator, și nu e scrisă
  nicăieri.
- Lichidările zilnice long / short în USD pentru perpetuele Binance USDT din universul CS (`fetch_cz.py liq`).
  - **447 de monede**, din toamna lui 2022.
  - Monedele cu nume non-ASCII sunt excluse (nu se pot cere prin URL).
- Volumul, formările, intrările și costurile vin din cache-ul CS.

## Regula
La fiecare formare F, D = ziua lui F − 1 (ultima zi completă). V = media volumului zilnic în dolari al perpetuei pe
D−29..D (≥ 20 de zile).
- Lq = lichidările long(D) / V; Ls = lichidările short(D) / V.
- A = (ΣL − ΣS) / (ΣL + ΣS) pe D−6..D (7 zile cu date, sumă > 0).
- Monedele se împart în decile la fiecare formare (≥ 50 de monede).
- **H1:** Lq decila de sus → **LONG** (revenire după vânzarea forțată).
- **H2:** Ls decila de sus → **SHORT** (revenire după cumpărarea forțată).
- **H3:** A decila de sus (longuri lichidate mult mai mult într-o săptămână) → **LONG**.
- **H4:** A decila de jos → **SHORT**.
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200.
- **Null C:** decilele 4 și 5 la aceeași formare.
- Câștigător = toate cele 6 criterii, **Holm m = 4** (prudent, include H2 sărit), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
447 de monede, 518 formări, 19.943 de evenimente.

| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere | Decizie |
|---|---|---|---|---|---|---|
| H1 lichidări long mari → long | 4.976 | 518 | 22,2% | **1,82%** | 1,37% | rulează |
| H2 lichidări short mari → short | 4.976 | 518 | 25,3% | **2,07%** | 1,56% | **sărit** (> 2%, fără excepție la limită) |
| H3 asimetrie sus → long | 4.769 | 490 | 10,5% | **0,88%** | 1,09% | rulează |
| H4 asimetrie jos → short | 5.222 | 490 | 24,1% | **1,93%** | 1,41% | rulează |
