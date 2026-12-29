# Pre-înregistrare — Lot AO: M1 față de null-ul de REGIM (2026-12-29)

**Scrisă și publicată înainte de rulare.** Null-ul B pentru M1 n-a fost
calculat niciodată, nici pe A, nici pe seif.

## De ce
În loturile AM (PR #102) și AN (PR #103), null-ul nou „de regim” a demontat
strategiile.
- **Null-ul vechi** (direcție aleatorie) era bătut de strategii doar pentru că
  ele intră în direcția trendului EMA, într-un univers care derivă.
- **Null-ul nou** (intrare la întâmplare, în același regim) le-a egalat sau
  le-a bătut.

M1 e singurul câștigător confirmat (lot A +0,189R, seif Z1 +0,176R), dar
null-ul lui a fost doar cel cu direcție aleatorie: null +0,012R / +0,010R.
**Întrebarea:** avantajul M1 vine din setup (ruperea structurii + retragerea
Fibonacci în trei trepte) sau doar din „intră în direcția EMA200, cu un stop
și o tintă de dimensiunea asta”? Răspunsul contează pentru 4 ianuarie.

## Null-ul B (fix, ales înainte)
Pentru fiecare tranzacție M1 reală (motorul M1 neschimbat, costurile reale ale
lotului A, `lota.run`), se fac **200 de replici**. Fiecare replică:
- **Aceeași direcție.** Stopul și ținta sunt la **aceeași distanță în %** față
  de intrare ca la tranzacția reală (intrarea medie M1 → stop, intrarea
  medie M1 → țintă).
- **Intrarea** e la piață, la open-ul barei 8h următoare. Bara se alege la
  întâmplare din **aceeași monedă și același an**, doar dintre barele cu
  închiderea de aceeași parte a EMA200 (8h) ca semnalul M1. Asta înseamnă
  același regim.
- **Ieșirile** urmează regulile M1:
  - stop pe gap la open;
  - stop înaintea țintei în aceeași bară;
  - ținta nu se ia în bara de intrare;
  - ieșire de timp după 100 de bare.
- **Costurile** sunt cele din lotul A: comision 0,05% pe parte, slippage după
  lichiditate la stop și la ieșirea de timp, funding real. Lichiditatea minimă
  e de $2 mil.
- **Diferențe față de M1, alese conștient:**
  - **Intrarea:** o singură umplere completă, nu trei limite. M1 nu e
    penalizat, pentru că limitele lui au comision taker în modelul lotului A,
    la fel ca aici.
  - **Funcția de cost** e aceeași, în R față de același stop.
- Eșantioanele sunt seeded per monedă (`AO-<simbol>`).

## Criteriile
1. **Primar, aceeași formă ca loturile A și Z:** media R netă a M1 bate
   ≥ 95% din cele 200 de medii null B. Trebuie să treacă **pe A și pe seiful B**.
2. **Raportat, mai strict:** diferența pereche pe tranzacție (R real − media
   celor 200 de replici ale ei), clusterizată pe lună. Se raportează pe A, pe
   B și pe A+B.
   - **Puterea**, estimată din erorile standard ale loturilor A și Z (fără date
     noi): eroarea standard ≈ 0,058R pe A și 0,055R pe B, deci **MDE
     ≈ 0,16R pe fiecare jumătate și ≈ 0,11R pe A+B** (80%, α=0,05).
   - **Avantajul M1 față de null-ul vechi** a fost ≈ 0,18R, deci o diferență
     de mărimea asta se vede pe A+B.
3. **Descriptiv:** null-ul B separat pe long și pe short.

## Ce înseamnă fiecare rezultat (decis acum)
- **Trece pe A și pe B:** M1 rămâne CONFIRMAT, iar setup-ul adaugă valoare
  peste regim. Merge în raportul de 4 ian. ca atare.
- **Pică pe una dintre jumătăți sau pe ambele:**
  - M1 rămâne pozitiv net (asta nu se schimbă), dar se **reclasifică**:
    avantajul e „beta de regim” (EMA200 + geometria stop/țintă), nu
    declanșatorul.
  - Pentru 4 ian. se raportează ca atare. Orice „variantă simplă de regim”
    trebuie testată separat, cu pre-înregistrare proprie. Nu se adoptă din
    acest lot.
  - Nu se caută alt null și nu se schimbă regulile după rezultat.

**Contorul:** testul poate doar să retrogradeze un câștigător, nu să creeze
unul. Nu se adaugă la contor (ca Z1), care rămâne 146.
