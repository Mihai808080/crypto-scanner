# Lot CU — preînregistrare: pump / prăbușire orară pe volum uriaș, contra (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare (risc total alocat =
notionalul). Null-urile sunt în aceeași unitate.

## Verificarea registrului
- „Ziua extremă” a lucrat pe mișcarea unei zile întregi; BN a testat șocul de volum zilnic fără direcția prețului;
  V1/V2 au fost spargeri după expansiune ATR (în sensul mișcării); SFP a fost respingerea unui nivel.
- **Nicio ipoteză nu a luat o singură lumânare orară extremă pe volum uriaș, contra.** CU e nou și se socotește.

## Ideea
Pe monedele mici apar des „pump-uri” de o oră (știri false, grupuri de pompare, short squeeze) care se desumflă în
orele următoare. Oglinda: prăbușirea orară pe volum uriaș (lichidări în cascadă) ar trebui să revină.

## Regula (fără privire în viitor)
- Pe bara orară i a perpetuului: ret = close(i) / close(i−1) − 1; vx = volumul(i) / mediana volumului barelor
  i−24 … i−1. Barele i−1, i, i+1 trebuie să fie consecutive.
- **H1 (pump):** ret ≥ +8% și vx ≥ 5 → **SHORT** la deschiderea barei i+1.
- **H2 (prăbușire):** ret ≤ −8% și vx ≥ 5 → **LONG** la deschiderea barei i+1.
- **Ieșirea după 24h (primar)**; 4h și 72h se raportează descriptiv. Pauză de 24h pe monedă și ipoteză.
- Lichiditatea ≥ 10 mil. USDT/zi (mediana pe 30 de zile din evkit), slippage și funding din evkit.
- Universul A ∪ seif (613 perpetue Binance, fără monedele mari), fereastra 1 mar. 2020 – 23 nov. 2026.
- Pragurile (8%, 5×, 24h) sunt alese înainte de orice cifră, rotunde, fără optimizare.

## Null-uri
- **Null B (regim):** 100 de ore aleatoare ale aceleiași monede, din același an, la > 14 zile, de aceeași parte a
  EMA200 orare, același sens.
- **Null C (mișcare fără volum):** ore ale aceleiași monede cu mișcare de aceeași mărime și același sens (|ret| ≥ 8%),
  dar pe volum normal (vx < 3), la > 1 zi distanță, până la 20. Separă rolul volumului de mărimea mișcării.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferențele față de null B și față de
  null C pozitive cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%). Clusterele sunt zilele.
- Holm se raportează și pe contorul cumulat, **260** (conservator; contorul e 252 înainte de CU).

## Puterea testului
MDE 24h nesemnat (deff 3, Holm pe lot), cu `sigcore.stage_mde`. **O ipoteză se rulează doar dacă MDE 24h ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | monede | zile (clustere) | σ 24h | MDE 24h deff 3 | decizie |
|---|---|---|---|---|---|---|
| H1 pump orar → short | 4.522 | 537 | 1.602 | 19,8% | 1,57% | **rulează** |
| H2 prăbușire orară → long | 3.597 | 515 | 863 | 16,9% | 1,51% | **rulează** |

- Evenimente pe ani: H1 50 / 771 / 459 / 475 / 786 / 1.263 / 718 (2020–2026); H2 64 / 336 / 93 / 516 / 914 / 1.038 / 636.
- Null C (mișcare ≥ 8% pe volum normal) există la 4.066 din 4.522 (H1) și 3.021 din 3.597 (H2) evenimente.
- Corecție înainte de prima cifră: prima rulare a etapei de putere avea timpul semnalului pus pe 0 (toate evenimentele
  într-un singur cluster, anul 1970). L-am pus la închiderea barei extreme; nicio cifră cu semn nu s-a văzut.
- Ambele au putere → rulează cu semn, Holm m = 2; contorul urcă de la 252 la 254.

## Rezultatul (rulare cu semn): RESPINSE AMBELE
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 pump → short | 4.522 | +0,29% | 0,38 | +0,32% (p 0,36) | +2,11% (p 2·10⁻⁷) | ≥ 2/3 | −1,34% | **RESPINS** |
| H2 prăbușire → long | 3.597 | +1,92% | 0,065 | +2,21% (p 0,03) | −3,50% (p 0,00005) | ≥ 2/3 | −0,22% | **RESPINS** |

- **H1:** short-ul după pump câștigă des (mediana +3,3%, 62% câștigătoare), dar puținele pump-uri care continuă duc media
  la zero. Bate mișcările de aceeași mărime pe volum normal (care continuă în sus), dar nu bate o oră oarecare.
- **H2:** long-ul după prăbușire are cea mai mare medie din rundă (+1,92%/24h, +2,48%/72h), dar nu e semnificativ după
  Holm (p 0,065), e negativ fără cele mai bune 5% din tranzacții și, mai ales, **prăbușirile pe volum normal revin și mai
  mult** (null C), deci volumul uriaș nu aduce nimic. Ce rămâne e revenirea generică după o oră de −8% pe monedele
  mici, cu coadă grasă. Descriptiv, nepromovat.
- Contorul cumulat de ipoteze testate: 252 → **254**.
