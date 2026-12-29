# Loturile BG–BM (30 dec. 2026): rezultate în bani

**Unitatea:** % din notional pe tranzacție, net de comision 2×0,05%, slippage după lichiditate și funding real
Binance. O singură intrare, deci riscul alocat e egal cu cel umplut. Null-urile sunt în aceeași unitate. Fiecare
lot a fost preînregistrat și publicat înainte de etapa cu semn. Puterea s-a calculat întâi, doar din numărători
nesemnate. Regula: se rulează doar dacă MDE ≤ 2%.

| Lot | Ideea (date noi) | Putere | Rezultat la 72h |
|---|---|---|---|
| BG | Fluxuri TVL DeFi (DeFiLlama) → token | 507 ev., MDE 3,9%/3,6% | **sărit** |
| BH | Mărimea medie a tranzacției pe Binance (număr de tranzacții) | 3.104 / 4.309 ev., MDE 1,2%/1,9% | **respins**: H1 −0,40%, H2 −0,85% (cât null B) |
| BI | Ponderea volumului Bybit (mecanismul BC) → short | 2.440 ev., MDE 1,45% | **respins**: −0,08% (p = 0,82) |
| BK | Decalajul față de cele 10 monede cele mai corelate | H1 sărit (MDE 2,15%); H2 4.649 ev. | **respins**: H2 −0,27%, brut 0,00% |
| BL | Funding Bybit − Binance pe aceeași monedă | 4.761 / 3.977 ev., MDE 1,1%/1,3% | **respins**: H1 short −1,11% (p = 0,002, **semn opus**), H2 long +0,30% din coadă |
| BM | Deblocări cliff echipă/investitori (DeFiLlama) | 306 ev., MDE 5,4%/3,6% | **sărit** |
| BJ | Funding Hyperliquid − Binance (+ H3 = confirmarea BL) | descărcare în curs | *de completat* |

## Ce reiese
- **Mecanismul BC (val coreean → scădere) nu se transferă.** Pe Bybit (BI) nu dă nimic, iar pe Coinbase (BF) nu
  are putere. Ce a găsit BC rămâne specific pieței coreene și **neconfirmat**.
- **BL a produs singura observație nouă:** după zilele cu funding Bybit mult peste Binance (față de celelalte
  monede și de propria istorie), prețul **urcă**. Un short pierde 1,11% net. În toți anii rezultatul e negativ,
  sub null B și sub null C.
  - Direcția nu a fost declarată, deci nu se poate numi câștigătoare pe aceleași date.
  - Testul curat e **BJ H3**: același semnal, LONG, pe Hyperliquid, cu date nevăzute, declarat înainte ca
    datele să fie complete.
- BH și BK confirmă lecția veche: după zilele mari pe altcoin-uri, prețul revine ușor, indiferent de semnal.
  Semnalele nu adaugă nimic peste null B.

## Contor
Contorul cumulat (ipoteze rulate efectiv) a urcat de la 166 la **172**: BH +2, BI +1, BK +1, BL +2. BG și BM, sărite
fără putere, nu se adună. BJ va adăuga +3. Preînregistrările au folosit praguri cumulate mai mari, conservatoare.

## Date descărcate (publice, neversionate, de șters după 4 ian.)
Toate sunt în `backtests/perp_univ/.cache/`: `lotBG/` (TVL), `lotBH/` (lumânări zilnice Binance cu numărul de
tranzacții), `bybit/` (zilnic + funding), `hl/` (funding Hyperliquid), `lotBM/` (deblocări).
