# Preînregistrare lot IU — funding orar extrem confirmat de open interest în creștere, revenire vs continuare (2 ian. 2027)

Scrisă înainte de a citi suprapunerea, MDE-ul și orice rezultat. Designul nu se schimbă după MDE.

**Ideea (Mihai #1, lista a treisprezecea).** Când funding-ul e extrem și, în același timp, open interest-ul crește, partea aglomerată (cea care plătește) își mărește pozițiile. Fie o forțează piața să închidă (revenire), fie are dreptate (continuare).

**Date.**
- **Funding orar Hyperliquid** (API public `/info` `fundingHistory`, fără cheie, User-Agent generic). HL plătește funding în fiecare oră, deci e funding „pe 1h" real. Binance decontează doar la 8h.
- **Open interest orar Binance** (arhiva publică metrics, cache lotCQ, 2021-12 → 2026-11), convertit în monede (OI în $ / închiderea barei).
- **Tranzacția:** perpetua Binance, costuri evkit, funding real Binance.
- **Univers fixat:** cele 12 monede mari cu OI orar în cache: BTC, ETH, SOL, XRP, DOGE, BNB, ADA, AVAX, LINK, LTC, DOT, BCH.
- Perioada începe de când HL are istoric (mai 2023) și ține până la 2026-11-30.

**Semnal.** Plata HL de la ora T acoperă bara [T−1h, T). Plata se cunoaște la T, iar intrarea e la open-ul barei de la T.
- **pF** = percentila ratei orare față de cele 720 de ore anterioare (minimum 500).
- **dO** = OI(t) / OI(t−24h) − 1; **pO** = percentila lui dO față de 720 de ore.
- **„Confirmat de OI"** (definit acum) = **pO ≥ 0,70**: OI-ul a crescut mai mult decât în 70% din ultima lună, deci partea care plătește își mărește pozițiile.

| Ipoteză | Eveniment | Direcție | Orizont |
|---|---|---|---|
| H1 | pF ≥ 0,95 și pO ≥ 0,70 (longuri noi care plătesc mult) | SHORT (revenire) | 24h |
| H2 | aceleași ore | LONG (continuare) | 24h |
| H3 | pF ≤ 0,05 și pO ≥ 0,70 (shorturi noi care plătesc mult) | LONG (revenire) | 24h |
| H4 | aceleași ore | SHORT (continuare) | 24h |

- 4h e descriptiv.
- Pauza e 24h pe monedă.
- m_lot = 4. **M_CUM = 600** (contorul e 521; dacă lotul trece de 600, cele de după rulează cu 700).

**Regula de duplicat (fixată acum).**
- Pe aceleași monede, loturile cu OI sau funding orar sunt HP (salt OI pe 4h, BTC/ETH/SOL), HR (capitulare 1h cu OI în scădere, BTC/ETH) și HO (taker extrem 1h, BTC/ETH).
- **Suprapunerea** = fracția evenimentelor noi care au, pe aceeași monedă, un eveniment al lotului vechi la cel mult ±24h.
- **Dacă e > 50%** față de oricare dintre ele, partea respectivă e duplicat, sărită nenumărată.
- F, F3, AK, FE și BJ au testat funding-ul pe jumătățile A și B (fără aceste 12 monede), deci nu au evenimente comune.
- EW (OI + funding zilnic) a fost sărit fără putere, deci nu e un lot testat.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel ipoteza e sărită, nenumărată.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6):**
- Holm pe lot;
- bate null B ≥ 95% (ore din același an, aceeași parte a EMA200 orare);
- diferența față de null B > 0 cu p < 0,05;
- diferența față de null C > 0 cu p < 0,05 (ore cu 0,3 ≤ pF ≤ 0,7 și aceeași mișcare a prețului pe 24h: testează dacă funding-ul extrem contează peste mișcarea de preț);
- ≥ 2/3 ani pozitivi;
- pozitiv fără cele mai bune 5%.

## Rezultatul etapei de duplicat (adăugat după `dup`, înainte de MDE și de orice rulare cu semn)
`dup_IU.json`: pe monedele lor, suprapunerea e HP 58% / 53%, HR 52% / 36% și HO 99% / 100% (H1 / H3). HO dă semnal la câteva ore, deci fereastra de ±24h aproape mereu prinde ceva. Din toate evenimentele, suprapunerea e doar 7–18%.
- **Interpretarea strictă:** partea de pe BTC, ETH și SOL e **duplicat, sărită nenumărată**.
- MDE-ul și rularea folosesc doar cele **9 monede** fără niciun eveniment comun cu loturile vechi: XRP, DOGE, BNB, ADA, AVAX, LINK, LTC, DOT, BCH (`HYPS9` în `lotiu.py`).
