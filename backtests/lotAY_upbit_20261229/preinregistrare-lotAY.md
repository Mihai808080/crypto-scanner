# Lot AY — preînregistrare: revenirea după listarea pe piața KRW a Upbit (29 dec. 2026)

**Unitatea de raportare:** bani reali. O singură intrare, fără stop, deci P&L = % din notional, net de
comision, slippage și funding real (evkit). E aceeași unitate cu riscul total alocat: o singură poziție, toată
umplută. Null-ul e în aceeași unitate.

## De ce e o idee nouă
Registrul și loturile anterioare nu conțin niciun eveniment de listare pe o bursă spot. Am verificat cu
`git log --all` (upbit, korea, listing). Am testat deja „ziua extremă”, „squeeze funding” și „numere rotunde”,
care sunt mișcări de preț fără un catalizator extern datat. Aici catalizatorul e extern, datat și public: ora
deschiderii pieței KRW-XXX pe Upbit. Ora e anunțată dinainte, deci intrarea e executabilă fără privire în viitor.

**Mecanism presupus:** un val de cerere de retail coreean (adesea „pompa de listare”), cumpărat la anunț și la
deschidere, se dezumflă în zilele următoare. Perpetua Binance arbitrează prețul, deci un short pe perpetuă
prinde dezumflarea.

## Eveniment și regulă (fixate înainte de orice rezultat)
- Date: `fetch_upbit.py`. Ora evenimentului t0 = prima lumânare 1h a pieței KRW-XXX pe Upbit (API public de
  cotații). Fereastră: 1 mar. 2020 – 23 nov. 2026.
- Monedă eligibilă: are perpetuă USDT pe Binance în universul A ∪ seif (`XXXUSDT` sau `1000XXXUSDT`), cu date
  începute cu ≥ 30 de zile înainte de t0 și lichiditate mediană pe 30 de zile ≥ 10 mil. USDT/zi.
- **Intrare SHORT** la open-ul barei Binance 1h de după t0 (prima oră întreagă după deschidere).
  **Ieșiri** la open după 24h și 72h (familia primară) și 168h (descriptiv).
- Costuri: 2 × 0,05% comision + 2 × slippage pe benzi de lichiditate + funding real. O poziție per eveniment.

## Ipoteze (familia lotului: 2) și contor
- H1: media netă short 24h > 0. H2: media netă short 72h > 0.
- IC pe clustere (ziua evenimentului). Holm pe 2 în lot și pe contorul cumulat 160 → **162**.

## Null B (regim, obligatoriu, aceeași unitate)
Pentru fiecare eveniment, 200 de ore aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h
ca la intrare, la cel puțin 14 zile de eveniment, cu același sens, aceleași orizonturi și aceleași costuri.
Pe aceleași niveluri se compară media evenimentelor cu distribuția mediilor null și diferența pereche
(eveniment − media null a lui), cu IC pe clustere.

## Criteriul de câștigător (toate, pentru H1 sau H2)
1. Holm pe 2 respins și media netă > 0.
2. Media bate percentila 95 a mediilor null B.
3. Diferența pereche față de null B > 0, cu p < 0,05.
4. ≥ 2/3 dintre anii cu ≥ 10 evenimente au media pozitivă.
5. Media fără primele 5% cele mai bune evenimente e încă > 0.

Holm pe contorul cumulat se raportează separat. Un câștigător doar pe lot rămâne „de confirmat”, nu „pentru
4 ianuarie”.

## Descriptiv (nu decide nimic)
- Creșterea din cele 24h dinainte de intrare. Rezultatul la 72h pentru creștere peste / sub mediană.
- Cea mai rea excursie împotriva short-ului în 72h (mediană, p90, maxim), care arată riscul real fără stop.

## Puterea testului
MDE calculat **doar din numărul de evenimente și dispersia nesemnată** (`mde.json`, etapa `mde`, fără medii cu
semn), înainte de rulare. Dacă MDE la 72h (deff 3, lot) e peste 3%, lotul se declară subdimensionat și
raportez doar descriptiv.

## Limitări declarate dinainte
- **Bias de supraviețuire:** API-ul Upbit nu listează piețele delistate. Monedele delistate de pe Upbit lipsesc,
  iar acelea sunt probabil cele care au scăzut cel mai mult după listare. Bias-ul ar favoriza ipoteza short doar
  dacă ar lipsi câștigătorii. Lipsesc perdanții, deci bias-ul e **împotriva** ipotezei.
- Universul de perpetue e cel de azi. O monedă fără perpetuă vie azi nu intră.
- Anunțul Upbit precede deschiderea cu ore. Pompa de la anunț nu e prinsă; testăm doar ce urmează deschiderii.

## Rezultatul etapei MDE (29 dec. 2026, doar numărători și dispersie nesemnată): SĂRIT, fără putere
- 247 de listări KRW în fereastră. 83 nu au perpetuă Binance în univers; 71 aveau perpetua prea nouă
  (< 30 de zile); 42 sub pragul de lichiditate sau fără date. Rămân **51 de evenimente** (2020: 1 … 2025: 15).
- σ 72h = 18,5%. **MDE 72h (deff 3, lot) = 13,8%** (cu ICC 0,2: 8,0%), peste pragul preînregistrat de 3%.
- Conform regulii de mai sus, etapa cu semn **nu se rulează**. Contorul rămâne 160, ca la loturile K, O, Q, U, AJ.
