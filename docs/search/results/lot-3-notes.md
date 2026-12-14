## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* MSS3 (trigger 1h) e **mai puțin rău** decât MSS2 (trigger 15m): expectancy −0,051R vs −0,098R, brut ≈ 0,000R vs −0,022R, win-rate 59,1% vs 44,9%. Schimbarea de structură pe 1h filtrează o parte din zgomotul de 15m — direcția ipotezei lui Mihai e corectă.
- *Fapt:* dar brutul e **zero**, nu pozitiv: semnalul nu are avantaj, iar costurile (−0,052R: fees −0,037, slippage −0,015) produc rezultatul net negativ. CI95 [−0,109; +0,007] atinge zero doar la marginea superioară.
- *Fapt:* fold-urile sunt instabile: fold 2 = +0,101R, celelalte trei negative (−0,167 / −0,040 / −0,088). Un singur fold pozitiv din patru nu e o dovadă de regim favorabil, e varianță.
- *Presupunere (de verificat, nu concluzie):* treapta 15m → 1h a mișcat brutul de la −0,02 la 0,00. O treaptă următoare (MSS pe 4h, adică structură pe același timeframe cu piciorul) ar fi o ipoteză nouă (contor +1); dar cu brut zero la 1h, așteptarea rațională e că și 4h dă ≈0 brut, cu mult mai puține trade-uri (risc sub-powered). Decizia lui Mihai.

**Recomandare (decide Mihai):** MSS3 respins; nu intră în lane-ul forward. Familia MSS+retragere rămâne fără avantaj brut demonstrat pe orice trigger testat (15m: −0,02R brut; 1h: 0,00R brut).
