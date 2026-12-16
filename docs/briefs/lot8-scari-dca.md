# Brief lot 8 — variante de scară DCA (niveluri și ponderi)

Data: 16 decembrie 2026. Origine: Mihai a dat libertate lui Muse să propună
variante de parametri (inclusiv nivelul Fibonacci 0,886); preview-urile de
putere pe blocul de antrenare (lot8-preview.json) au selectat candidații cu
putere suficientă. Selecția s-a făcut doar pe putere și mecanism — nicio
cifră de performanță de antrenare nu a fost raportată sau folosită.

## Întrebarea

Scara DCA-1H câștigătoare (niveluri 0,5/0,618/0,786, ponderi 1/2/3) e
optimă ca formă, sau o altă geometrie a scării aduce mai mult profit lunar
fără risc mai mare?

## Variantele (3, contor 75 → 78)

- **DW1 — scară mai puțin adâncă:** niveluri 0,382/0,5/0,618, ponderi
  1/2/3. Armarea la atingerea zonei celei mai adânci a scării (0,618);
  restul regulilor DCA-1H identice (MSS 1h, leg 4h, stop dincolo de
  origine +0,1×ATR, TP la extrem, fără expirare, SUPERSEDED/INVALID ca în
  lotul 6). Preview: n_train=458, σ=0,851, raport 7,24.
- **DW2 — scară cu patru niveluri incl. 0,886:** niveluri
  0,5/0,618/0,786/0,886, ponderi 1/2/3/4. Armarea la atingerea zonei
  0,886; restul identic. Preview: n_train=168, σ=1,289, raport 1,16.
- **DW3 — ponderi grele la adâncime:** niveluri standard 0,5/0,618/0,786,
  ponderi 1/2/5. Restul identic. Preview: n_train=249, σ=1,143, raport
  2,18.

Referință (nu e variantă, nu intră în contor/Holm/verdict): DCA-1H singur,
rulat pe aceleași fold-uri, ca în lotul 7.

## Criterii de decizie (pre-înregistrate)

- Verdictul formal: `stats.decide` (expectancy>0, CI_lo>0, expectancy>
  MDE_R(n)), Holm pe lot (m=3) + sensibilitate cumulativă (m=78).
- Comparația decisivă vs DCA-1H pe aceleași fold-uri: expectancy, ΣR
  total, R/lună, maxDD, n. O variantă e „mai bună decât DCA-1H" doar dacă
  expectancy depășește referința ȘI ΣR/lună nu scade sub referință (aceeași
  regulă ca lotul 7). Ambele condiții se raportează explicit, pe fold-uri.
- Câștigătorul formal intră doar într-un lane exploratoriu nou pe hârtie,
  la decizia separată a lui Mihai. Nicio propunere de sizing.

## Reguli ferme

1. Componentele DCA-1H rămân înghețate; se schimbă doar nivelurile și/sau
   ponderile declarate mai sus. Builder = `mss_retrace` existent cu
   parametrii de scară ai variantei.
2. Teste de regresie înainte de MDE: cu parametrii standard (0,5/0,618/
   0,786, 1/2/3) builder-ul reproduce jurnalul DCA-1H lotul 6 pe blocul de
   antrenare (n_train=250, n_signals=2403; σ cu funding-ul curent notat,
   ca la lotul 7). Test de trunchiere pe builder-ul de scară.
3. Flux: `--stage registry` → PR (merge Mihai) → `--stage mde` → commit
   `SEARCH-mde.json` → `--stage oos` doar `consume_oos=true` → raport
   `docs/search/results/lot-8.md` în formatul loturilor 6–7.
4. Nu atinge lane-urile live, nu schimba parametri înghețați în afara
   scării declarate. Interpretarea se scrie separat de verdict.
5. Raport final: verdict per variantă, comparația decisivă, hash-uri de
   jurnale, fișiere modificate. Orice eșec de test/paritate se raportează
   înainte de continuare.
