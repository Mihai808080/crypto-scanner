# Lot EN — preînregistrare: prima de varianță DVOL Deribit (implicit − realizat), BTC și ETH (31 dec. 2026, idee Mihai)

Regulile au fost fixate în cod (`loten.py`, formula CO-H2 copiată, motorul sig2) înainte de orice rulare cu semn. S-a rulat
doar etapa de putere, fără semn (`mde_EN.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului (cele trei idei ale lui Mihai din 30 dec.)
| Idee | Verdict |
|---|---|
| 1. Fluxuri ETF spot **BTC**, extreme → BTC 24–72h | **duplicat**: lotul CG (TFTC/SoSoValue, din ian. 2024, p90 → long, p10 → short, 24h primar, 72h descriptiv), respins. Nu se reia, nici pe 72h, pentru că 72h e deja văzut. |
| 1. Fluxuri ETF spot **ETH** | **fără date gratuite**: TFTC are doar BTC (ETH dă 404), Farside refuză cererile automate, DefiLlama nu are endpoint public. Puterea estimată e oricum insuficientă (vezi mai jos). Nu se socotește. |
| 2. **Skew 25-delta** Deribit, zilnic din 2020 | **fără istoric gratuit**: Deribit nu publică skew istoric. Lotul CI l-a reconstruit din tranzacțiile publice, dar arhiva începe în dec. 2024 (respins). Nu se socotește. |
| 2. **DVOL − volatilitatea realizată** | **parțial nou**: CO-H2 a testat aceeași formulă cu BVOL Binance (iun. 2023 – nov. 2026), doar pe partea de sus, doar pe BTC. Rezultat: +0,23% (p 0,16), neconcludent. API-ul DVOL Deribit merge acum (din mar. 2021), deci se pot testa perioada nevăzută și ipotezele netestate → **EN**. |
| 3. Deblocări > 1% din oferta circulantă | **fără putere**: BM (insideri ≥ 1%, MDE 5,4% / 3,6%) și DA (toate categoriile ≥ 2%, MDE 4,32%) au fost sărite. Calculul de putere refăcut pe toate categoriile la ≥ 1% e în nota de la final. |

**ETF ETH, puterea estimată a priori:** ~590 de sesiuni din 23 iul. 2024. Cu percentilele p90/p10 rămân ~55 de
evenimente pe parte. σ 24h ETH e ~4%, deci MDE ≈ 2,8 × 0,04 × √(3/55) ≈ **2,6% > 2%**.

## Mecanismul invocat
Prima de varianță (Bollerslev, Tauchen și Zhou 2009):
- când volatilitatea implicită depășește mult volatilitatea realizată, piața plătește scump asigurarea. Prima de risc
  se încasează apoi prin randamente mai bune;
- când realizatul depășește implicitul (prima e mică sau negativă), piața e în stres neasigurat, iar randamentele
  următoare sunt mai slabe.

## Date (gratuite)
- `deribit.com/api/v2/public/get_volatility_index_data`, BTC și ETH, rezoluție 1D. Sunt 2.079 de zile pe fiecare, din
  24 mar. 2021 până în 1 dec. 2026, fără goluri (`fetch_dvol.py`, `.cache/lotEN/`).
- Lumânarea e etichetată D 00:00 UTC; închiderea e valoarea de la D+1 00:00, ca BVOL din CO.

## Regula (formula CO-H2, neschimbată)
- VRP(D) = DVOL la sfârșitul zilei D − volatilitatea realizată anualizată din cele 720 de ore până la D+1 00:00 (în
  puncte, din barele de 1h ale perpetuei Binance).
- q(D) = percentila față de cele 180 de zile anterioare (≥ 90).
- **H1 (confirmarea CO-H2 pe date nevăzute):** BTC, q ≥ 0,8 → **LONG BTC**, doar zilele D ≤ 19 iun. 2023 (înainte de
  arhiva BVOL folosită în CO).
- **H2:** BTC, q ≤ 0,2 → **SHORT BTC** (toată fereastra; partea de jos n-a fost testată).
- **H3:** ETH, q ≥ 0,8 → **LONG ETH**.
- **H4:** ETH, q ≤ 0,2 → **SHORT ETH**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar, ca CO)**; 72h e descriptiv. Pauză de 1 zi. 72h nu se alege
  ca primar, deși CO a arătat 72h mai bun: ar fi o alegere post-hoc.

## Null-uri, criterii, contor
- **Null B:** motorul sig2.
- **Null C:** zilele cu 0,3 ≤ q ≤ 0,7 (ca CO), potrivite pe randamentul zilei D.
- Câștigător = toate cele 6 criterii (Holm m = 4).
- **Holm cumulat pe M_CUM = 400.** Contorul e 316 înainte de EN și ajunge la 320 după; de aici se aplică pragul mai
  strict, fixat pe 30 dec.

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|
| H1 BTC VRP sus → long (2021–iun. 2023) | 147 | 3,68% | **1,75%** | 1,01% | 2021: 71, 2022: 69, 2023: 7 |
| H2 BTC VRP jos → short | 470 | 2,61% | **0,70%** | 0,40% | 2021: 7, 2022: 129, 2023: 66, 2024: 88, 2025: 116, 2026: 64 |
| H3 ETH VRP sus → long | 464 | 4,09% | **1,10%** | 0,63% | 2021: 90, 2022: 69, 2023: 52, 2024: 83, 2025: 90, 2026: 80 |
| H4 ETH VRP jos → short | 462 | 3,41% | **0,92%** | 0,53% | 2021: 1, 2022: 108, 2023: 97, 2024: 102, 2025: 94, 2026: 60 |

Toate patru trec, deci **rulează**. Contorul urcă de la 316 la 320.

**Notă:** H1 are puterea porții (1,75%), dar nu poate confirma singur un efect de mărimea celui din CO (+0,23%). Un
rezultat pozitiv ar conta doar dacă trece toate cele 6 criterii.

## Notă: ideea 3 (deblocări > 1%), puterea la pragul de 1% pe toate categoriile
- Rulat nesemnat cu `lotDA_deblocari_mari_20261231/putere_prag1pct.py`, cu regula DA neschimbată în afară de prag
  (short la D−1, 72h). Rezultatul e în `mde_DA_prag1pct.json`.
- 1.673 de deblocări ≥ 1% la 110 tokeni, dintre care **460** pe perpetuă lichidă (403 zile-cluster).
- σ 72h 14,3%, **MDE 72h 3,23%** (deff 3), peste poarta de 2%. **Sărit fără putere, nenumărat.**
- Puterea lipsește din cauza volatilității: σ ~14% la 72h pe tokenii cu deblocări ar cere ≥ ~1.400 de evenimente pe
  perpetue lichide, de trei ori mai multe decât există.
