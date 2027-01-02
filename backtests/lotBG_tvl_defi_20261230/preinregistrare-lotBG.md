# Lot BG — fluxuri de capital DeFi (TVL DeFiLlama) → perpetua tokenului (30 dec. 2026): SĂRIT fără putere

**Ideea:** o intrare (ieșire) bruscă de capital într-un protocol DeFi, peste mediana zilei, anunță o creștere
(scădere) a tokenului lui în 72h. Sursa e DeFiLlama, o sursă publică nouă, fundamentală, nefolosită de niciun lot.

**Datele:**
- Protocoalele au fost potrivite pe simbol și validate prin preț. Prețul DeFiLlama trebuie să fie în ±10% din
  închiderea Binance la 30 nov. 2026, 23:00 UTC.
- Au rămas 156 de protocoale (115 tokenuri), din care **85 în categorii DeFi**. Acolo TVL-ul e capital adus din
  afară, nu propriul token blocat.

**Semnalul:** schimbarea zilnică a TVL-ului, ponderată pe protocoalele tokenului. Se exclud salturile peste ×2
într-o zi, care sunt artefacte de adaptor. Din schimbare se scade mediana zilei, iar rezultatul se
standardizează pe 30 de zile. La z ≥ 2,5 → LONG, la z ≤ −2,5 → SHORT, cu intrare la D+1 01:00 UTC și ieșire
după 72h.

**Etapa MDE** (doar numărători și dispersie nesemnată; regula de putere e cea folosită pe altcoin-uri,
MDE 72h ≤ 2%):
- doar 43 de tokenuri au serii utilizabile, cu 45.381 de zile-token;
- H1 LONG: 256 de evenimente, **MDE 3,94%**;
- H2 SHORT: 251, **MDE 3,63%**.

**Concluzie: SĂRIT fără putere.** Etapa cu semn nu s-a rulat, iar contorul rămâne 166.

*Notă de proces:* MDE-ul a fost calculat înainte ca acest fișier să fie scris. Nu s-a văzut nicio medie cu
semn, iar decizia de a sări e strict pe putere.

**Limitări** (de reținut dacă ideea revine):
- DeFiLlama recalculează istoricul cu metodologia de azi, deci există bias de revizuire.
- Potrivirea pe simbol pierde protocoalele fără identificator de token.
