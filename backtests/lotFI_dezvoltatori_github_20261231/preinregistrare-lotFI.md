# Preînregistrare — lot FI (31 dec. 2026): activitatea dezvoltatorilor pe GitHub, transversal (idee Mihai)

Scrisă și urcată **înainte** de rularea cu semn. Codul: `fetch_gh.py` (date) și `lotfi.py` (test, șablonul transversal din FF).

## Verificare în registru
- Nou. Nicio ipoteză din registru nu folosește activitatea de cod. Cele mai apropiate sunt BV/FF (adrese active), EA/FF-H3 (comisioane), BG/FK (TVL) și FJ (guvernanță Snapshot, sărit). Toate sunt date de utilizare, nu de dezvoltare.

## Date
- **Harta monedă → repo**, regulă mecanică fixată înainte de orice randament:
  - simbolul de bază al perpetuei;
  - id-ul CoinGecko: id unic pe simbol sau, la ambiguitate, cel mai bun rang de capitalizare din primele 1.500;
  - primul link GitHub din `links.repos_url.github`; la un link de organizație, repo-ul ne-fork cu cele mai multe stele.
- CoinPaprika a fost încercat și abandonat înainte de orice date, din cauza limitei de 60 de cereri pe oră.
- **Istoricul:** `GET /repos/{o}/{r}/stats/contributors` (GitHub API, prin `gh api` local). Dă commit-urile săptămânale ale primilor 100 de contributori, pe toată durata repo-ului.
- **Prețurile:** cache-ul CS (formări la 3 zile, 00:00 UTC, universul nevăzut de 613 perpetue), net de cost și funding real.

## Semnal
- Se folosesc doar săptămânile GitHub (care încep duminica la 00:00 UTC) încheiate până la F − 7 zile, ca decalaj de disponibilitate.
- C4 = commit-urile din ultimele 4 săptămâni. Cp = commit-urile din cele 8 săptămâni dinainte, împărțite la 2.
- Filtru de activitate: C4 + 2·Cp ≥ 12, iar prima săptămână cu commit-uri trebuie să fie înainte de fereastra de 12 săptămâni.
- c = ln((C4 + 1) / (Cp + 1)). Quintile la fiecare formare, cu minimum 20 de monede.

## Ipoteze (orizont primar 72h; 24h și 168h descriptive)
- **H1:** c în quintila de sus → LONG.
- **H2:** c în quintila de jos → SHORT.

## Testare
- Null B: formări aleatoare ale aceleiași monede, din același an, la > 14 zile, de aceeași parte a EMA200.
- Null C: quintila din mijloc la aceeași formare.
- Holm în lot (m = 2) și cumulat (M_CUM = 400). Câștigător = toate criteriile șablonului transversal.
- Contor: +2 dacă trec poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE
Etapa MDE a rulat fără semn (`lotfi.py mde`, `mde_FI.json`):
- Acoperire: 362 de monede cu repo și istoric (din 539 mapate), 626 de formări cu ≥ 20 de monede, între iunie 2020 și oct. 2026. Grosul evenimentelor e în 2021–2025: în 2026, cache-ul comun de prețuri are doar 40–60 de monede, ca în FF/FG.
- **H1:** 4.590 de evenimente; MDE 72h (deff 3) = **0,90%** în lot și 1,36% cumulat; MDE pe clustere = 1,07%.
- **H2:** 5.074 de evenimente; MDE 72h (deff 3) = **0,86%** în lot și 1,30% cumulat; MDE pe clustere = 1,05%.
- Ambele trec poarta de 2% → se numără amândouă (contor 362 → 364). Urmează rularea cu semn, fără nicio altă schimbare.
