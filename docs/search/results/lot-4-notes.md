## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* MSS4 produce aproape zero trade-uri: **5 trade-uri în blocul de antrenare** (12 simboluri, ~7 luni) din 2404 evenimente de setup. Proiecția OOS e 20 de trade-uri față de 503 necesare pentru a detecta +0,15R (raport 0,04×). Conform regulii pre-angajate, OOS nu a fost consumat — nu există nicio cifră OOS pentru MSS4 și nu trebuie inventată una.
- *Fapt:* cauza e mecanică, nu de piață: pe 4h, piciorul e cunoscut abia la 3 bare după extrem, retragerea la 0,68 + un pivot confirmat k=2 + close peste el trebuie să încapă în 18 bare, iar fiecare picior nou anulează setup-ul în curs. Setup-urile mor (expirate/înlocuite/invalidate) înainte să declanșeze.
- *Fapt:* nici lărgirea universului nu rezolvă: la 50 de monede, proiecția ar fi ~80–100 de trade-uri, tot sub pragul de consum OOS (0,8×503 ≈ 400). Varianta 4h e netestabilă la +0,15R cu datele disponibile.
- *Presupunere (de verificat, nu concluzie):* scara 15m → 1h a mișcat brutul de la −0,02R la 0,00R; chiar dacă 4h ar fi ușor pozitiv brut, nu poate fi dovedit aici. Un jurnal forward la sizing 0 ar acumula ~7 trade-uri/lună pe univers — n=50 în ~7 luni — dar intrarea în lane-ul forward cere porți trecute, nu curiozitate.

**Recomandare (decide Mihai):** familia MSS+retragere se închide pe toate timeframe-urile testate (15m: respins cu dovadă negativă; 1h: respins, brut zero; 4h: sub-powered anticipat, netestabil). Efortul merge spre dovada forward Donchian (PB6/PB6X), singura direcție cu puls.
