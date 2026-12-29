# Lot AX — M1 ca portofoliu cu plafon de poziții — 2026-12-29

**Preînregistrare:** `backtests/lotAX_m1_portofoliu_20261229/preinregistrare-lotAX.md`, commit `741c0cc`.
Cod: `lotax.py`, `levels.py`, `breakdown.py`, `pieces.py`; rezultate: `results_lotAX.json` și jurnalele
`run.log`, `breakdown.log`, `pieces.log`. **Contor:** 159 → **160**.

## Pe scurt: criteriul preînregistrat TRECE, dar în bani M1 aproape nu câștigă nimic
**Asta schimbă concluzia despre M1 pentru 4 ianuarie.**

1. **Criteriul preînregistrat (R pe partea umplută, plafon 20) trece:**
   - +0,205R, p = 2·10⁻⁵, n = 3.742;
   - 7 ani din 7 pozitivi;
   - +0,063R fără cele mai bune 5%;
   - trece și Holm cumulat m = 160.

   La 100 de departajări aleatorii, media rămâne între +0,18R și +0,25R.
2. **În bani, R-ul e unitatea greșită.** Un trader dimensionează scara de 3 ordine limită dinainte, astfel
   încât o umplere completă să piardă 1 unitate la stop. Măsurat așa (Rp = P&L în unități de risc
   planificat), M1 face **+0,03 pe setup (p = 0,51)**:

| plafon | n | R pe partea umplută | **Rp = P&L în risc planificat** | p (Rp) | Rp/an | DD max (Rp) | risc/setup pentru DD 20% → randament/an |
|---|---:|---:|---|---:|---:|---:|---|
| 5 | 1.015 | +0,179 | **+0,019** | 0,71 | 2,8 | 55 | 0,36% → ~1%/an |
| 10 | 1.961 | +0,197 | **+0,037** | 0,37 | 11,0 | 89 | 0,23% → ~2%/an |
| **20 (primar)** | 3.742 | +0,205 | **+0,045** | 0,26 | 25,3 | 126 | 0,16% → ~4%/an |
| 40 | 6.979 | +0,253 | **+0,082** | 0,052 | 86,1 | 140 | 0,14% → ~12%/an |
| fără plafon | 21.228 | +0,183 | **+0,031** | 0,51 | 98,5 | 1.013 | 0,02% → ~2%/an |

## De unde vine diferența (descriptiv, `breakdown.log`)
| adâncimea umplerii | cotă | R pe partea umplută | Rp | câștigătoare | ieșiri |
|---|---:|---:|---:|---:|---|
| doar 0,382 (30% din poziție) | 9% | +1,74 | +0,64 | 99% | țintă 81%, timp 19%, **stop 0%** |
| 0,382 + 0,5 (60%) | 9% | +1,88 | +1,26 | 99% | țintă 75%, timp 25%, **stop 0%** |
| toate trei (100%) | **82%** | **−0,16** | −0,16 | 27% | stop 70%, țintă 19% |

- O umplere parțială înseamnă că prețul s-a întors înainte de nivelurile adânci. Ca să atingă stopul, ar
  fi trebuit să umple și restul. Deci **umplerile parțiale câștigă aproape mereu, prin construcție**: e o
  selecție făcută după rezultat.
- Media „pe tranzacție” în R pune aceste câștiguri sigure, dar mici în bani (poziție de 30–60%), la egal
  cu umplerile complete. De aici vin cele +0,18R.
- În bani, 82% din setup-uri pierd în medie 0,16, iar 18% câștigă 0,6–1,3 din riscul planificat.
  Rezultatul e ≈ +0,03.
- **Niciun mod de dimensionare nu recuperează media în R**, pentru că adâncimea umplerii nu se știe
  dinainte. Luat separat (`pieces.log`), fiecare ordin limită dă:
  - 0,382: **+0,044R** (p = 0,38, umplut în 100% din setup-uri);
  - 0,5: **+0,043R** (p = 0,43, 91%);
  - 0,618: **+0,029R** (p = 0,60, 82%).

## Consecințe pentru loturile anterioare (spuse cinstit)
- **Loturile A, Z, AQ, AS** au raportat media în R pe partea umplută. Cifrele sunt corecte aritmetic, dar
  nu sunt P&L tranzacționabil. Robustețea pe ani, timeframe-uri și execuție rămâne valabilă **pentru
  această metrică**, nu pentru bani.
- **Lotul AO** (null de regim): compara R-ul umflat al M1 (+0,18R) cu un null cu o singură intrare
  (+0,013R), care e deja în bani. Comparația corectă, în bani:
  - M1 Rp **+0,031** vs. null B **+0,013**, adică **≈ +0,02 peste regim**.

  „+0,17R peste regim” se explică aproape în întregime prin metrică. (Null-ul A din lotul A folosea
  același motor și aceeași metrică, deci acolo comparația era consecventă. Dar un null cu direcție
  aleatorie e un reper prea slab.)
- **DW3 / DCA-1H** (loturile AD, AP) folosesc tot intrări în trepte. Motorul lor
  (`backtests/search/engine.py`, `resolve_ladder`) normalizează R la riscul **umplut**
  (Σ w·risc·R / Σ w·risc, doar pe nivelurile umplute), deci au aceeași problemă de construcție. Calculul în
  bani pentru ele e secțiunea următoare (AX-b).

## Verdict pentru 4 ianuarie (M1; pentru DW3 / DCA-1H vezi AX-b)
- **M1 NU e un edge demonstrat în bani.** În bani face +0,03 pe setup (nesemnificativ), cât un trade la
  întâmplare în direcția regimului (+0,01).
- Plafonul 40 arată +0,08 (p = 0,05), cel mai bun dintre plafoane. E însă o singură valoare din cinci,
  descriptivă; nu e o ipoteză confirmată.
- La un DD maxim de 20%, randamentul așteptat ar fi 1–12% pe an, iar estimarea e statistic
  nesigură.
- Recomandarea mea pentru discuția din 4 ianuarie: M1 rămâne o observație interesantă despre structură
  (semnal în R), **nu o strategie de pus pe bani**.

## Limitări
- DD-ul e pe equity realizată, la ieșiri; DD-ul intra-lună real e mai mare.
- La o tranzacție sărită din cauza plafonului, moneda nu se „redeschide” pentru alt setup.
- Corecția de unitate (`levels.py`, Rp) am făcut-o **după** ce am văzut Rw, aproximarea din codul
  inițial. Preînregistrarea definea intenția („P&L în unități de risc PLANIFICAT, o umplere completă
  riscă 1 unitate”); Rp e implementarea exactă a acestei definiții. Tranzacțiile regenerate sunt
  identice cu cele din AS (verificat: 11.546 / 9.682, aceleași semnale, ieșiri și R).

## AX-b — DW3 și DCA-1H măsurate în bani (descriptiv, fără contor; `dca_money.py`, `dca_money.log`)
Am refăcut tranzacțiile din lotul AP cu același motor, aceleași filtre și aceleași costuri. Sunt
identice: n și media R net se potrivesc exact (DCA-1H 14.526 / 12.605, R +0,100 / +0,089; DW3 14.524 /
12.605, R +0,127 / +0,116).

În plus am calculat riscul planificat al scării complete. Rp = R × riscul umplut / riscul planificat,
adică P&L-ul când scara e dimensionată astfel încât o umplere completă oprită să piardă 1.

| | n | R pe partea umplută (cum s-a raportat) | **Rp = P&L în risc planificat** | p (zi / lună) | null B din AP (o intrare, deja în bani) | Rp − null B |
|---|---:|---:|---|---|---:|---:|
| DCA-1H A | 14.526 | +0,100 | **−0,046** [−0,069; −0,022] | 0,0002 / 0,0001 | −0,064 | +0,018 |
| DCA-1H seif B | 12.605 | +0,089 | **−0,055** [−0,078; −0,032] | 3·10⁻⁶ / 1·10⁻⁶ | −0,059 | +0,004 |
| DW3 A | 14.524 | +0,127 | **−0,047** [−0,071; −0,022] | 0,0002 / 0,0002 | −0,066 | +0,019 |
| DW3 seif B | 12.605 | +0,116 | **−0,056** [−0,080; −0,033] | 3·10⁻⁶ / 2·10⁻⁶ | −0,061 | +0,005 |

**Pe adâncimea umplerii (DW3 A):**
- 1 nivel: 17% din tranzacții, R +0,70, Rp **+0,14**;
- 2 niveluri: 25%, R +0,72, Rp **+0,37**;
- toate 3: **58%**, R −0,29, Rp **−0,28**.

La DCA-1H imaginea e aceeași.

**Ce înseamnă:**
- **În bani, DW3 și DCA-1H pierd ~0,05 din riscul planificat pe tranzacție, pe ambele jumătăți**
  (semnificativ, p ≤ 0,0002).
- „+0,19R peste null-ul de regim” din AP compară, ca la M1, metrica umflată cu un null în bani. În bani,
  avantajul față de regim e de doar +0,004…+0,019.
- Pentru **lane-urile live** (DW3, DCA1H pe Telegram/CryptoIntel): dacă statistica live calculează R tot
  pe riscul umplut, cifrele afișate sunt umflate la fel. Nu am schimbat nimic la lane-uri; **decizia e a
  lui Mihai**.
