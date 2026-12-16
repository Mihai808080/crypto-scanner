## Limitări specifice lotului 7

- Paritatea spot–perp nu a fost măsurată în acest lot (s-au încărcat doar 1h și 4h, fără M15); ultima măsurare e cea din loturile anterioare.
- Funding: API-ul MEXC păstrează doar ~1.620 de settle-uri (acum de la 2025-06-24); funding-ul estimat din antrenare depinde de momentul descărcării (σ DCA-1H pe fereastra lotului 6: 1,1065825 recalculat vs 1,1063772 comis). Tranzacțiile nu se schimbă. Toate trade-urile OOS au funding estimat (date spot).
- Trunchiere: excepția documentată în registru (18/518.760, CF1, open-ul barei 4h următoare = prețul la T). CF1 nu a consumat OOS; `check_train_parity` a trecut pentru CF3.
- Referința DCA-1H pe fereastra lotului 7 se suprapune aproape integral cu OOS-ul lotului 6 (date deja văzute): e o comparație pe aceleași fold-uri, **nu** o confirmare nouă a DCA-1H.
- Diferența CF3 − DCA-1H nu are un test statistic pereche (nu a fost pre-înregistrat): comparația e descriptivă, cum cere brief-ul.

## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Verdict:** CF1 și CF2 — SUB-POWERED ANTICIPAT (0,39× și 0,08×), fără nicio cifră OOS. CF3 — RESPINS: +0,067R net, CI95 [−0,058; 0,192], n=500, p=0,29 (nici porțile standard, nici Holm). Niciun câștigător; nimic nu intră în lane.

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* pe aceleași fold-uri, DCA-1H singur dă +0,129R (CI95 [0,039; 0,220], n=996), ΣR 128,96, 4,48 R/lună, maxDD 17,71R. CF3: +0,067R, ΣR 33,37, 1,16 R/lună, maxDD 30,29R. Poarta a tăiat 50,3% din armări (696 din 1383) și ~74% din ΣR. CF3 are expectancy sub referință în 3 din 4 fold-uri (peste doar în fold-ul 3: +0,242 vs +0,187).
- *Fapt:* criteriul scris înainte („îmbunătățire reală = expectancy peste DCA-1H fără prăbușirea ΣR/lună”) **nu** e îndeplinit pe niciuna dintre cele două condiții: și media, și ΣR/lună sunt mai mici.
- *Fapt:* ipoteza lotului („armările care coincid cu un breakout PB6 recent în aceeași direcție au expectancy mai mare”) nu e susținută; contra-ipoteza declarată (filtrul nu adaugă informație peste DCA) e compatibilă cu datele. Prin diferență aritmetică (seturile nu sunt exact complementare, din cauza interacțiunii poziție/înlocuire), armările *fără* breakout PB6 recent par să fi purtat cea mai mare parte din rezultatul DCA-1H.
- *Presupunere (netestată):* după un breakout Donchian proaspăt, retragerea Fibonacci adâncă în aceeași direcție poate fi mai des începutul unei reversări decât o pauză; DCA cumpără retragerile, PB6 cumpără extensiile — mecanismele nu se adună. Asta ar fi o ipoteză nouă, nu o concluzie a acestui lot.
- *Fapt:* forma cea mai pură a ideii lui Mihai (CF1, „amândouă dau semnal”) nu poate fi testată cu 12 simboluri × 36 de luni: intersecția e prea rară pentru a detecta +0,15R. Varianta de rezervă din brief (analiză de confluență pe jurnalul forward live, după acumulare) rămâne o decizie separată a lui Mihai.

**Implicații (decide Mihai):** DCA-1H rămâne singur, neatins (verdictul lui și lane-ul DCA1H nu se schimbă). Confluența cu PB6 nu justifică un lane nou. Contorul cumulativ al programului e 75; lotul 8 se decide separat, pe putere și mecanism.
