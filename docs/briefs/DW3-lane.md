# Brief lane DW3 — lane exploratoriu pe hârtie, paralel cu DCA1H

Data: 16 decembrie 2026. Decizia lui Mihai: lane DW3 pe hârtie, în paralel
cu DCA1H (nu înlocuire). DW3 = DCA-1H cu ponderi 1/2/5 pe nivelurile
0,5/0,618/0,786 (lotul 8: +0,162R, ΣR 161,5 vs 129,0 referință; câștigător
formal la Holm m=3, fără trecerea corecției cumulative m=78; datele OOS se
suprapun cu lotul 6 — lane-ul forward e testul de confirmare).

## Designul lane-ului

- **Aceleași armări ca DCA1H**: același builder (`mss_retrace`, niveluri
  standard), aceleași 12 monede core, aceeași scanare orară. Singura
  diferență: ponderile 1/2/5 în calculul R-ului la rezolvare (umplerea
  nivelurilor e identică; se schimbă doar greutatea fiecărui nivel în
  media și în R).
- **Jurnal separat**: rânduri `playbook=DW3`, chei de stare/posterior
  separate (`dw3_*`), rezolvare prin același replay stateless cu ponderile
  DW3. Suprimările se jurnalizează ca la DCA1H.
- **Alerte informative** ca la DCA1H (armată/umpleri/ieșire + grafic),
  etichetate exploratoriu: „DW3 EXPLORATORIU — ponderi 1/2/5, câștigător
  lot 8 pe date suprapuse, neconfirmat forward; sizing 0". Dedupe după
  trimitere reușită; blackout news ca la celelalte lane-uri; alerte
  învechite >8h sărite.
- **Era la deploy**, fără backfill (seen = ultima bară), ca la DCA1HX.
- **Porți de promovare identice**: raport la n=30 (verificare pauză
  P(edge>0)<0,6) și n=50; candidat la sizing ≤0,5% doar cu n≥50 +
  P(edge>0)≥0,90 + expectancy>0 și decizia lui Mihai. Comparația forward
  DW3 vs DCA1H pe aceleași setup-uri se raportează la n=50.
- Comutatoare `V2_DW3*` default on, ca celelalte lane-uri.

## Reguli ferme

1. Reutilizează `_scan_dca_lane` generalizat (parametru de ponderi), nu
   rescrie detectorul. Lane-urile existente (PB6, PB6X, DCA1H, DCA1HX)
   rămân byte-identice ca comportament — teste de regresie care o dovedesc.
2. Teste: paritate armări DW3 = DCA1H pe 30 de zile (aceleași setup-uri,
   doar R-ul diferă); R-ul DW3 pe un exemplu calculat manual; suita
   completă verde.
3. Actualizează `docs/briefs/CRYPTO-INTEL-SYNC.md` (lane nou DW3: reguli,
   etichetare onestă, porți) în același PR.
4. PR pentru merge-ul lui Mihai; nu porni workflow-uri manual. După merge,
   Mihai decide pornirea rulării v2 pentru activarea ereI.
5. Nu propune sizing; nu atinge parametrii înghețați.
