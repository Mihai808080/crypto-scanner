# Lot DD — preînregistrare: zidurile false din registrul de ordine (BTC/ETH), test pe date colectate live (30 dec. 2026)

**Stadiu:** colectare. Testul cu semn se face abia după faza de calibrare și după ce se strâng destule date. Contorul nu
crește până nu rulează nimic cu semn.

## De ce live
`bookDepth` (arhiva Binance) are fotografii la ~30 s, adunate pe benzi de ±1–5%. Din ele nu se vede un zid la un preț anume
și nu se deosebește anularea de umplere (vezi evaluarea din raportul BG–BM). Mihai a aprobat pe 30 dec. un colector pe
PC, cu următoarele condiții: doar BTC/ETH, doar evenimente, curățenie automată, consum mic, oprire dintr-un clic, fără
tranzacții și fără lane.

## Colectorul (codul în `tools/false_walls/`, rulează din `D:\FalseWalls`)
- Perpetuele Binance USDT-M BTCUSDT și ETHUSDT. Registrul local vine din fluxul de diferențe `@depth@100ms` plus
  fotografia REST de 1.000 de niveluri, după procedura oficială (`U ≤ lastUpdateId ≤ u`, continuitate `pu`), cu
  reîmprospătare la 15 minute. Fluxul `aggTrade` dă cantitatea tranzacționată exact la prețul zidului.
- **Zid (prag de colectare, larg):** un nivel ≥ 5 mil. $ (BTC) / 3 mil. $ (ETH), ≥ 20 × mediana nivelurilor din ±1%, la
  0,02%–2% de mijloc, prezent ≥ 5 s. Câmpul `nou` spune dacă nivelul a trecut pragul de jos în sus; `stiut_inainte`
  spune dacă starea anterioară a nivelului era cunoscută.
- **Evenimente:**
  - `apare`;
  - `dispare`, cu motivul: `retras` (nu era la prețul curent și s-a tranzacționat < 50% din scădere), `consumat`,
    `departat` (> 3% de preț), `oprire`, `dupa_resincronizare`;
  - durata, vârful, cantitatea tranzacționată, dacă prețul a atins zidul cât a trăit.
- **Urmărire:** pentru fiecare eveniment, la 1h / 4h / 24h / 72h, din lumânări de 1 minut: prețul de închidere,
  randamentul față de mijloc, maximul și minimul, dacă prețul a atins prețul zidului.
- **Acoperire:** fișierul `acoperire.jsonl` notează pornirile, opririle, deconectările și resincronizările.
- Pragurile pot fi doar **ridicate** pentru test (filtrele testului sunt un subset al colecției).

## Faza 1 — calibrare (primele 14 zile de colectare)
- Se privesc **doar mărimi nesemnate**: numărul de evenimente pe zi, duratele, mărimile, distanțele, proporția
  retras / consumat, acoperirea.
- **Nu** se privește urmărirea (randamentele) din această perioadă înainte să se publice pragurile finale.
- La sfârșitul calibrării se publică pe PR, înainte de orice cifră cu semn:
  - pragurile finale (mărime, durata maximă a unui zid „fals”, distanța);
  - regula de deduplicare;
  - etapa de putere pe numărătorile proiectate.
- Datele din calibrare **nu** intră în testul cu semn.

## Faza 2 — ipotezele (fixate acum, direcțiile nu se mai schimbă)
Intrarea e la deschiderea lumânării de 1 minut de după minutul evenimentului (o latență de ~1 minut). Ieșirea e la
orizontul primar. Costul e taker 2 × 0,05% plus alunecarea din evkit. Se ia o poziție pe simbol și ipoteză, cu o pauză
egală cu orizontul.

| | Eveniment | Poziție | Orizont primar | Ideea |
|---|---|---|---|---|
| H1 | zid **bid** `retras`, `nou`, neatins în viață | SHORT | 1h | cumpărarea falsă se retrage → presiunea dispare / spoofer-ul vinde |
| H2 | zid **ask** `retras`, `nou`, neatins în viață | LONG | 1h | oglinda lui H1 |
| H3 | zid **bid** `apare`, `nou` | LONG | 4h | „zidul ține prețul” (credința comună) |
| H4 | zid **ask** `apare`, `nou` | SHORT | 4h | oglinda lui H3 |

- **Null B:** momente aleatoare ale aceluiași simbol, din aceeași săptămână, același sens, aceeași execuție, din
  intervalele acoperite de colector.
- **Null C:**
  - pentru H1/H2: momente în care un zid din aceeași parte și aceeași clasă de mărime era activ și **n-a fost retras**
    în următoarele 10 minute, potrivite în timp (± 1 zi);
  - pentru H3/H4: momente fără zid nou în aceeași parte, cu randamentul din ultima oră apropiat.
- **Clustere:** ora UTC pe simbol.
- **Criteriile:** cele 6 obișnuite (Holm m = 4 în lot, null B ≥ 95%, diferențele față de null B și față de null C
  pozitive cu p < 0,05, săptămâni pozitive ≥ 2/3 în loc de ani, pozitiv fără primele 5%), plus Holm pe contorul cumulat
  de atunci.
- **Poarta de putere:** MDE nesemnat la orizontul primar ≤ costul dus-întors mediu (o ipoteză care nu poate detecta un
  efect cât costul nu rulează).
- **Confirmare:** dacă o ipoteză câștigă, se reconfirmă pe săptămânile colectate după test, cu aceleași reguli, înainte
  de orice altceva. Fără lane.
