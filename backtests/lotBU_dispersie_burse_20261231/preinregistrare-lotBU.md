# Lot BU — preînregistrare: dispersia de preț între burse ca indicator de stres (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
- AZ (prima Upbit), BA și BB (prima Coinbase) au testat **pe fiecare monedă** decalajul unei singure burse față de
  Binance, ca semnal direcțional.
- Varianta „moneda cu decalaj mare între burse revine” e același mecanism, deci **nu se testează și nu se numără**.
- Nou și testat aici: dispersia **la nivelul întregii piețe**, adică câte monede au simultan prețuri desincronizate
  pe Binance, Bybit și OKX. Este un indicator de stres al pieței (arbitrajorii nu mai țin pasul).
- Nicio ipoteză din registru nu folosește un astfel de indice. Se socotește în contor.

## Ideea (de la Mihai)
Când dispersia de preț între burse se lărgește anormal, piața e sub stres (lichidări, retrageri de lichiditate,
API-uri căzute). Presupun că mișcarea de preț din jurul stresului e exagerată și **se întoarce** în orele
următoare.

## Datele
- Lumânări orare **spot** USDT de la Binance, Bybit și OKX (API-uri publice), din 24 dec. 2020 până în 30 nov. 2026.
- Lista fixă are 40 de monede mari, aleasă înainte de date:
  BTC ETH XRP SOL DOGE ADA TRX LINK AVAX DOT LTC BCH XLM UNI ATOM ETC FIL NEAR APT ARB OP SUI AAVE ICP HBAR VET ALGO
  SAND MANA AXS XTZ THETA CHZ CRV SUSHI GRT 1INCH COMP SNX INJ.
- O monedă lipsă de pe o bursă e folosită pe celelalte.

## Semnalul (fără privire în viitor)
- Pentru fiecare oră t și monedă i cu ≥ 2 burse care au volum > 0 în acea oră:
  d(i,t) = max log(închidere) − min log(închidere) peste burse.
- Indicele I(t) = mediana d(i,t) peste monede, doar dacă sunt ≥ 15 monede valide.
- z(t) = standardizarea lui log I(t) față de cele 168 de ore anterioare (≥ 120 valide).
- **Eveniment:** z(t) ≥ 3, cu pauză de 24h între evenimente.
- Ora t e lumânarea care se închide la t+1h. Intrarea e la deschiderea orei următoare, t+1h.

## Ipoteza (una, în bani)
- **H1 (revenire):** r6 = randamentul coșului egal ponderat (perpetue Binance ale acelorași monede) din cele 6 ore
  până la t+1h. Direcția e **−semn(r6)** pe tot coșul.
- **Ieșirea e după 12h (primar).** 4h și 24h se raportează descriptiv.
- Un eveniment este un coș, adică o singură observație (media peste monedele cu date), deci un singur cluster.
- **Descriptiv, nu în bani:** volatilitatea, adică |randamentul coșului| în 12h după eveniment față de null-uri.

## Null-uri
- **Null B (regim):** 100 de ore aleatoare din același an, la mai mult de 3 zile distanță, cu BTC de aceeași parte a
  EMA200 orare. Se aplică aceeași regulă −semn(r6). Separă dispersia de simpla revenire după 6 ore.
- **Null C (potrivit):** până la 20 de ore cu dispersie normală (|z| < 1), la mai mult de 2 zile distanță, cu r6
  apropiat (bandă max(0,5%, 25% din |r6|)), aceeași regulă. Controlează „revenirea după o mișcare mare”.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm în lot pe 1, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%).
- Holm se raportează și pe contorul cumulat, **190** (conservator).
- Fereastra semnalului e 1 ian. 2021 – 23 nov. 2026, cu costurile din evkit.

## Puterea testului
MDE 12h (deff 3, lot), nesemnat. **Se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: CU PUTERE
- Date: 40 de monede pe Binance, Bybit și OKX, ore din 24 dec. 2020 (VET lipsește pe OKX; se folosesc cele 2 burse
  rămase). 52.017 ore cu index, 51.897 cu z.
- **174 de evenimente** (coșuri), fiecare un cluster (2021: 36, 2022: 32, 2023: 21, 2024: 37, 2025: 29, 2026: 19),
  în medie 38 de monede pe coș. Cost mediu 0,20%.
- **H1 (12h):** σ 4,1%, **MDE 1,51%** (ICC 0,2: 0,87%), sub pragul de 2%, deci se rulează.
- Notă: contorul real a ajuns la 196 înainte de BU, peste pragul conservator de 190 din preînregistrare. Codul rămâne
  neschimbat (190); în raport se dă și Holm pe contorul real, 197.

## Rezultatul (rulare cu semn): RESPINS
| Ipoteza | n | net 12h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 revenirea coșului | 174 | −0,10% | 0,74 | +0,08% (p 0,79) | −0,18% (p 0,57) | 3/6 | −0,56% | **RESPINS** |

- Brutul e +0,10%, sub cost (0,20%). Pe 4h și 24h e la fel (net +0,08% / −0,04%, p ≥ 0,79). Dispersia de preț între
  burse nu anunță o revenire.
- Descriptiv (volatilitate): |randamentul coșului| în 12h e 3,0% după evenimente, față de 2,2% la orele aleatoare din
  același regim și 2,8% la orele cu aceeași mișcare anterioară. Dispersia marchează stres, dar aproape tot efectul e
  al mișcării mari care o însoțește. Nu e un semnal de tranzacționare.
- Holm pe contorul real (197) nu schimbă nimic. Contorul cumulat de ipoteze testate: 196 → **197** (fără CA, încă în
  descărcare).
