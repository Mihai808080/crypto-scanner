## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Primul câștigător al programului SEARCH: DCA-1H.** +0,120R net (CI95 [0,030; 0,211], n=1002), brut +0,173R, toate cele 4 fold-uri pozitive (+0,082/+0,122/+0,178/+0,098), top-5 doar 17,8% din ΣR, maxDD 17,65R. A trecut porțile standard și corecția Holm pe lot (m=3, p=0,0091 < 0,0167).

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* scara repară exact defectul lotului 5. Limitul singur la 0,786 avea brut −0,034R (selecție adversă pură); scara 0,5/0,618/0,786 are brut +0,112R (15m) și +0,173R (1h). Intrările mai devreme (0,5, 0,618) prind reluările care nu mai revin la 0,786; unitățile mari la 0,786 țin prețul mediu bun.
- *Fapt:* pe 15m, DCA-15 e +0,042R cu CI95 [−0,026; 0,111] — respins (intervalul include zero), dar brutul pozitiv arată că mecanismul nu e zgomot pur nici acolo; costurile și zgomotul 15m mănâncă marginea.
- *Fapt:* ieșirile SUPERSEDED (301 din 1002 pe 1h) fac parte din regulile testate: când un setup nou înlocuiește scara, poziția se închide la close-ul barei. Integrarea live trebuie să reproducă exact această ieșire, altfel măsoară altă strategie.
- *Avertisment onest:* sensibilitatea cumulativă (m=72) respinge DCA-1H (p=0,0091 > 0,05/72). Cu 72 de variante încercate, ~1,8 fals-pozitive sunt așteptate sub ipoteza nulă — DCA-1H ar putea fi unul. De aceea regula programului rămâne: câștigătorul intră DOAR în lane-ul exploratoriu (sizing 0), iar banii reali cer confirmare pe date viitoare (n≥50, P(edge>0)≥0,90). Backtestul a câștigat dreptul la testul forward, nu la capital.
- *Limitări:* funding estimat pe toate trade-urile (date spot); jurnalul forward pe perp va taxa funding real. Datele sunt spot Binance; execuția reală e pe perp (paritate spot–perp măsurată ~6,7 bps median în lotul 1).

**Recomandare (decide Mihai):** DCA-1H intră în lane-ul exploratoriu v2 (jurnal orb, sizing 0, alerte informative cu grafic — ca PB6), cu porțile pre-angajate n≥50 + P≥0,90 pentru promovare și pauză la P<0,6 (n≥30). Ritmul așteptat: ~35 trade-uri/lună → n=50 în ~6 săptămâni.
