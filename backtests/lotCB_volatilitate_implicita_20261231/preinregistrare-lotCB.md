# Lot CB — preînregistrare: șocurile de volatilitate implicită (Binance BVOL) pe BTC și ETH (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
- Volatilitatea implicită din opțiuni nu a fost testată niciodată. Ideea DVOL (Deribit) din 31 dec. a rămas „fără
  date”, pentru că API-ul Deribit e oprit. Arhiva publică Binance are indicele echivalent **BVOL** din 20 iun. 2023.
- Fear & Greed (testat negativ pe 22 dec.) e un indice compus: volatilitate realizată, momentum, rețele sociale,
  dominanță. Nu folosește prețul opțiunilor.
- „Ziua extremă” a testat mișcarea de preț. Null C de mai jos scoate exact efectul mișcării de preț din ziua
  semnalului.
- CB se socotește în contor.

## Ideea (DVOL, cu datele găsite acum)
Când opțiunile se scumpesc brusc, piața plătește pentru protecție: e frică. Ipoteza clasică (ca VIX pe acțiuni):
frica din opțiuni e exagerată, iar după un salt brusc al volatilității implicite prețul **urcă** în următoarele 24h.

## Datele
- Sursa: data.binance.vision, `option/daily/BVOLIndex`, BTCBVOLUSDT și ETHBVOLUSDT, la secundă, 20 iun. 2023 –
  30 nov. 2026. Se păstrează doar valoarea de la sfârșitul fiecărei zile UTC.

## Semnalul (fără privire în viitor)
- x(D) = ln(BVOL la sfârșitul zilei D / BVOL la sfârșitul zilei D−1): saltul fricii într-o zi.
- p(D) = proporția din cele 90 de zile anterioare (minimum 60 valide) cu x < x(D). Ziua D nu intră în propria
  fereastră.
- **H1:** BTC, p(D) ≥ 0,90 → **LONG BTC** (perpetual Binance BTCUSDT).
- **H2:** ETH, p(D) ≥ 0,90 → **LONG ETH** (ETHUSDT).
- Intrarea e la D+1 01:00 UTC. **Ieșirea e după 24h (primar)**; 72h se raportează descriptiv.
- Pauza e de 1 zi. Fereastra semnalului e de la primele 60 de zile valide (aug. 2023) până la 23 nov. 2026.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, de aceeași parte a
  EMA200 orare, aceeași direcție.
- **Null C (potrivit):** până la 20 de zile cu salt normal (0,25 ≤ p ≤ 0,75), la mai mult de 7 zile distanță, cu
  randament în ziua D apropiat (bandă max(1%, 25% din |ret D|)), aceeași direcție. Null C răspunde la întrebarea
  centrală: frica din opțiuni adaugă ceva peste căderea de preț care a provocat-o?

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3 din anii cu ≥ 20 de evenimente, pozitiv fără primele 5%).
- Holm se raportează și pe contorul cumulat, **195** (conservator; contorul real e 189 înainte de BU, CA și CB).

## Puterea testului
MDE 24h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.** Istoricul e scurt (~3,4 ani),
deci puterea e la limită și se decide strict după MDE.

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
| Ipoteza | evenimente | σ 24h | MDE 24h (deff 3, m = 2) | decizie |
|---|---|---|---|---|
| H1 BTC salt BVOL → long | 124 | 2,9% | 1,39% | se rulează |
| H2 ETH salt BVOL → long | 140 | 4,1% | 1,83% | se rulează |

- Datele: 1.234 de zile pe fiecare activ (20 iun. 2023 – 30 nov. 2026), fără goluri. Evenimente pe ani: BTC 13 / 35 /
  44 / 32 (2023–2026), ETH 15 / 44 / 38 / 43. Anul 2023 are sub 20 de evenimente, deci nu intră în criteriul „ani”.
- MDE pe 72h e 2,1% / 2,8%, deci 72h rămâne descriptiv.

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 BTC → long | 124 | +0,30% | 0,25 | +0,38% (p 0,15) | +0,36% (p 0,15) | 2/3 | −0,15% | **RESPINS** |
| H2 ETH → long | 140 | +0,08% | 0,81 | +0,30% (p 0,39) | +0,11% (p 0,75) | 2/3 | −0,45% | **RESPINS** |

- BTC bate media zilelor aleatoare (percentila 96% față de null B), dar diferența nu e semnificativă și dispare fără
  primele 5% din zile. Pică 4 din 6 criterii.
- **Observație descriptivă, nepromovată:** BTC pe 72h face +0,75% (p 0,057), +1,12% peste zilele cu aceeași mișcare de
  preț (null C, p 0,006) și rămâne pozitiv fără primele 5% (+0,13%). Dar 72h nu e orizontul primar, 2026 e negativ
  (−0,62%), iar istoricul are doar 3,4 ani. Nu devine regulă și nu se reia pe aceleași date. O confirmare ar cere
  date noi (forward), nu altă variantă pe istoric.
- Contorul cumulat de ipoteze testate: 189 → **191** (fără BU și CA, încă în descărcare).
