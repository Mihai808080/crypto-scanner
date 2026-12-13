# Convenția de brief-uri

Un fișier per sarcină în acest director (`docs/briefs/<NUME>.md`).
Brief-ul e contractul de execuție: cine îl implementează (Claude Code
sau Muse) trebuie să poată lucra **fără context suplimentar** — tot ce
contează e scris în brief.

## Secțiuni obligatorii

1. **Ipoteză / obiectiv** — ce se testează sau se construiește și de ce.
2. **Date** — surse exacte, simboluri, perioadă, cum se tratează
   eșecurile de acces (403/451, fallback-uri documentate).
3. **Specificație** — reguli exacte, fără ambiguități: definiții
   operaționale pentru fiecare concept (entry, invalidare, ieșire,
   ferestre, costuri). Dacă o regulă poate fi interpretată în două
   feluri, brief-ul alege unul și îl scrie.
4. **Livrabile** — cod (unde, rulat cu ce comandă), raport, PR (branch,
   base, ce trebuie să conțină corpul PR-ului).
5. **Porți de acceptare/respingere** — scrise **înainte** de rezultate:
   praguri numerice, MDE, număr minim de observații, ce înseamnă
   „sub-powered". Verdictul se dă față de porțile astea, nu față de
   impresii.
6. **Constrângeri** — anti-look-ahead, costuri complete, fără secrete,
   fără trading live, parametri înghețați care nu se ating.

## Rezultate

- Raport în `docs/briefs/results/<BRIEF>-results.md` (format minim în
  `docs/briefs/results/README.md`).
- PR stacked peste branch-ul indicat în brief.
- Coordonatorul verifică independent (teste, cifre reproduse, diff)
  înainte ca Mihai să merge-uiască.
- Numărul de variante încercate se raportează întotdeauna — selecția
  multiplă neraportată e overfit invizibil.
