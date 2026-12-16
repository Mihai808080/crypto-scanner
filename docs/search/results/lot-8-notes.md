## Limitări specifice lotului 8

- **OOS-ul nu e independent de loturile 6–7.** Fereastra lotului 8 (sfârșit 2026-12-16) se suprapune aproape integral cu OOS-ul în care DCA-1H a fost deja găsit câștigător (lotul 6) și re-măsurat (lotul 7). Variantele DW sunt deformări ale aceluiași sistem, alese *după* ce se știa că DCA-1H funcționează pe aceste date. Selecția a fost doar pe putere și mecanism (fără cifre de performanță), dar regiunea parametrilor a fost aleasă știind că punctul central e câștigător — deci rezultatul e o **analiză de sensibilitate** a scării, nu o confirmare independentă.
- **Corelație puternică cu referința.** DW3 are exact aceleași armări ca DCA-1H (1383) și aproape aceleași trade-uri (994 vs 996): diferă doar ponderile umplerilor. DW1/DW2 schimbă armarea (0,618 / 0,886), deci și setul de trade-uri, dar pe aceleași picioare și MSS. Cele trei p-valori nu sunt teste independente.
- **Comparația în R presupune același risc pe trade (1R).** R-ul scării e media ponderată pe risc (Σ w·risc·R / Σ w·risc); compararea expectancy/ΣR între ponderări diferite e corectă doar la sizing de 1R pe trade (convenția programului). La sizing pe unități fixe, comparația s-ar schimba.
- Diferențele variantă − DCA-1H nu au test statistic pereche (nepre-înregistrat): comparația e descriptivă, cum cere brief-ul.
- Funding estimat pe toate trade-urile (date spot); σ de antrenare depinde de fereastra mobilă a funding-ului MEXC (notat la loturile 7–8). Paritatea spot–perp nu a fost măsurată în acest lot (doar 1h/4h încărcate).

## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Verdict formal:** DW1, DW2 și DW3 — CÂȘTIGĂTOR (lane exploratoriu) la porțile standard + Holm pe lot (m=3). **Niciuna** nu supraviețuiește sensibilității cumulative (m=78: pragul cel mai strict 0,05/78 ≈ 0,00064; cea mai mică p = 0,00076, DW3).

**Comparația decisivă (criteriu pre-înregistrat: expectancy > DCA-1H ȘI R/lună ≥ DCA-1H):**

- *Fapt:* **DW3 (ponderi 1/2/5)** e singura variantă care îndeplinește criteriul: +0,162R vs +0,129R, 5,61 vs 4,48 R/lună, maxDD 17,38 vs 17,71 — și îl îndeplinește în **toate cele 4 fold-uri**, pe ambele condiții. Aceleași armări și umpleri ca DCA-1H: diferența vine doar din mutarea greutății spre 0,786.
- *Fapt:* **DW2 (patru niveluri, armare 0,886)** are expectancy mai mare (+0,176R) dar R/lună mai mic (4,26 vs 4,48), maxDD 19,18 — **nu** îndeplinește criteriul agregat (condiția 2 cade); pe fold-uri: ambele condiții în 1–2, nu în 3–4. Armează mai rar (927 vs 1383 armări OOS): fiecare trade e mai bun, dar sunt mai puține.
- *Fapt:* **DW1 (scară mai puțin adâncă)** e sub DCA-1H pe ambele condiții agregat (+0,061R, 3,69 R/lună, maxDD 20,86); expectancy sub referință în toate fold-urile. Mai multe trade-uri (1738), fiecare mai slab: costurile mănâncă o parte mai mare (brut +0,098R).
- *Fapt:* ordinea DW1 < DCA-1H < DW3/DW2 pe expectancy e consistentă cu mecanismul declarat: cu cât greutatea stă mai adânc (aproape de stop, departe de țintă), cu atât R-ul pe trade e mai mare; cu cât armarea e mai adâncă, cu atât sunt mai puține trade-uri.
- *Avertisment onest:* toate trei sunt deformări ale lui DCA-1H pe date pe care DCA-1H era deja cunoscut câștigător; cu 78 de variante încercate, ~1,95 fals-pozitive sunt așteptate sub ipoteza nulă, iar niciuna nu trece m=78. Ce arată lotul e că rezultatul DCA-1H nu e un vârf îngust al geometriei scării (vecinii lui sunt și ei pozitivi) și că ponderarea spre 0,786 îl îmbunătățește pe aceste date — nu că DW3 are edge confirmat.

**Implicații (decide Mihai):** DW3 e candidatul natural pentru un lane exploratoriu nou, separat, pe hârtie (sizing 0, jurnal propriu, porți n≥50 + P(edge>0)≥0,90), alături de DCA1H — **nu** în locul lui și fără a se amesteca în verdictul DCA1H. Pentru că DW3 are aceleași armări ca DCA1H, un lane paralel ar produce o comparație directă forward pe aceleași setup-uri (diferă doar ponderile). DW2 nu trece criteriul comparativ; DW1 nu e mai bun decât DCA-1H. Nicio cifră de aici nu justifică bani reali.
