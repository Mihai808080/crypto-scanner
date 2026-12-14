# Brief executabil — Minare de strategii publice de pe GitHub (adăugare la programul SEARCH)

Data: 14 decembrie 2026. Cererea lui Mihai: Claude Code caută pe
GitHub cele mai populare / căutate strategii de trading, le încearcă
pe toate prin porțile noastre și raportează ce e cu adevărat bun de
tranzacționat.

## Principiu

Popularitatea pe GitHub (stele, fork-uri) e un semnal de DESCOPERIRE,
nu de adevăr. Repo-urile cele mai populare sunt adesea cele mai bine
promovate, nu cele mai profitabile; profiturile afișate acolo sunt
aproape întotdeauna supra-optimizate, fără costuri complete, uneori
cu look-ahead. De aceea: extragem REGULI, niciodată parametri
optimizați sau cifre de profit, și testăm totul prin porțile
programului SEARCH (docs/briefs/SEARCH-program.md). Ce supraviețuiește
porților + confirmării forward e „cu adevărat bun"; restul e zgomot
documentat.

## Protocol de minare

1. **Căutare GitHub** pe familii: trend/Donchian, momentum, mean
   reversion (VWAP, RSI, Bollinger), breakout/volatilitate (squeeze),
   funding/crowding, grid/DCA (doar ca ipoteze cu risc declarat —
   grid-ul fără stop e respins din oficiu ca necontrolat), sesiuni,
   lichidări/flow. Notează per repo: nume, stele, fork-uri, ultima
   actualizare, limbaj, licență.
2. **Citire și extragere:** pentru candidații de top (max ~30 de
   repo-uri examinate în lot), citește codul și extrage regula în
   formă simplă: semnal, filtre, entry, stop, ieșire, timeframe.
   Respinge cu motiv scris: reguli neexprimabile cauzal, parametri
   fără mecanism, dependență de date indisponibile (declară blocat,
   nu aproxima), licență care interzice reutilizarea ideii ca regulă
   (regulile ca idei nu sunt protejate, dar codul copiat da — nu
   copiem cod, reimplementăm regula).
3. **Conversie în ipoteze SEARCH:** fiecare regulă extrasă devine
   ipoteză în registru (docs/search/registry.md), cu: sursa (repo +
   stele), mecanismul economic, regulile înghețate în convențiile
   noastre (entry executabil, costuri declarate per timeframe,
   universul de 12 simboluri, o poziție per simbol). Parametrii
   structurali ai regulii (ex. canal 20) se păstrează ca atare;
   parametrii „optimizați" din repo se înlocuiesc cu valori
   canonice declarate sau se declară ca parte a ipotezei — niciodată
   nu se preiau valorile tunate ca adevăr.
4. **Deduplicare** față de PB1–PB6, PB2b, PB1X și registrul existent:
   o regulă deja testată nu se retestează sub alt nume.
5. **Testare:** screening MDE → OOS walk-forward purged → porți +
   corecție Holm–Bonferroni, exact ca în SEARCH-program. Contorul
   cumulativ de variante include toate ipotezele minate testate.
6. **Confirmare:** câștigătorii intră doar în lane-ul exploratoriu
   v2 (sizing 0, promovare la n ≥ 50 + P(edge>0) ≥ 0,90).

## Livrabil

PR către main cu:
- `docs/search/mining-lot-1.md`: repo-urile examinate (cu stele),
  regulile extrase, respingerile cu motiv, ipotezele adăugate în
  registru.
- Registrul actualizat (comis înainte de OOS), `SEARCH-mde.json`
  actualizat, raportul de testare al ipotezelor minate.
- Rezumat pentru Mihai, simplu: ce e popular pe GitHub, ce a
  supraviețuit porților noastre și ce a murit la test — cu cifre.

## Reguli permanente de minare (din 13 decembrie 2026)

- Extragem reguli, nu parametri optimizați și nu cifre de profit.
- Fiecare candidat primește brief/registru pre-înregistrat înainte
  de orice rulare pe datele noastre.
- Contorul cumulativ de variante se declară în fiecare raport.
- Candidatul cu istoric indisponibil (OI, lichidări) se declară
  blocat pe date, nu se aproximează cu proxy inventat.
