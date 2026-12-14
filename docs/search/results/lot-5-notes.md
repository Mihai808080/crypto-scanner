## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* MSS-L15 (15m, limit la 0,786) e **mai rău** decât intrarea la MSS: −0,123R net (CI95 [−0,245; −0,002], n=1602) față de −0,098R (MSS2) și −0,051R (MSS3 pe 1h). Brut −0,034R: nici prețul mai bun de intrare nu creează avantaj.
- *Fapt:* win-rate-ul a căzut la 20,4% (1275 STOP vs 324 TP): geometria 3,7R (țintă la extrem, stop dincolo de origine) cere o reluare completă a piciorului, care se întâmplă rar după o retragere la 0,786.
- *Fapt:* 946 de semnale OOS nu s-au umplut niciodată (prețul nu s-a întors la 0,786) — iar cele umplute sunt selectate advers: limitul se umple tocmai când prețul cade înapoi prin zonă, adică momentum împotriva poziției. E selecția adversă clasică a intrărilor limit după confirmare.
- *Fapt:* MSS-L1H (proiecție 0,54×) și MSS-L4H (0 trade-uri) sunt sub-powered anticipat — OOS neconsumat, fără cifre. σ mare (1,8–1,9R) din geometria largă cere >1100 de trade-uri pentru +0,15R; limitul rar umplut pe 1h/4h nu le produce.
- *Presupunere (de verificat, nu concluzie):* intrarea limit la 0,786 după MSS cumpără exact mișcarea de eșec al MSS-ului. O scară DCA (0,5/0,618/0,786) ar distribui același risc pe trei niveluri — geometria medie se îmbunătățește (intrări mai devreme, preț mediu mai bun), dar selecția adversă rămâne de testat, nu de presupus.

**Recomandare (decide Mihai):** MSS-L15 respins; familia MSS rămâne fără avantaj brut pe orice intrare testată (la MSS: −0,02R brut pe 15m, 0,00R pe 1h; limit 0,786: −0,034R brut pe 15m). Următorul test rațional e scara DCA propusă de Mihai, ca lot nou pre-înregistrat.
