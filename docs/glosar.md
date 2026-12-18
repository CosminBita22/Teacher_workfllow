# Glosar pentru asistent

Acest glosar ajută asistentul să transforme limbajul simplu al profesorului în valori canonice folosite de foldere și metadate.

## Clase

| Profesorul spune | Valoare canonică | Folder |
| --- | --- | --- |
| pregătitoare, preg, clasa 0, grupa mare | `Pregatitoare` | `Clasa_Pregatitoare` |
| I, 1, a I-a, întâi, prima | `I` | `Clasa_I` |
| II, 2, a II-a, doi, doua | `II` | `Clasa_II` |
| III, 3, a III-a, trei, treia | `III` | `Clasa_III` |
| IV, 4, a IV-a, patru, patra | `IV` | `Clasa_IV` |

Exemple: „cls 3” → `III`; „clasa a II-a” → `II`; „pregătitoare” → `Pregatitoare`.

## Materii

| Profesorul spune | Valoare canonică | Observații |
| --- | --- | --- |
| română, limba română, comunicare, citit, scris | `Romana` | Acoperă „Comunicare în limba română” (P–II) și „Limba și literatura română” (III–IV) |
| matematică, mate, calcul, matematică și explorarea mediului | `Matematica` | Acoperă și „Matematică și explorarea mediului” (P–II) |
| științe, științe ale naturii, natură, explorarea mediului | `Stiinte` | |
| istorie | `Istorie` | |
| geografie, geo | `Geografie` | |
| educație civică, civică | `Educatie_civica` | |
| dezvoltare personală, dp | `Dezvoltare_personala` | |
| religie | `Religie` | |
| muzică, muzică și mișcare | `Muzica` | |
| arte, arte vizuale, arte vizuale și abilități practice, desen | `Arte_vizuale` | |
| educație fizică, educație fizică și sport, sport, mișcare | `Educatie_fizica` | |
| altele, diverse | `Altele` | Doar după ce întreabă profesorul |

Numele exact al disciplinei din programa școlară se păstrează în titlul documentului, nu în numele folderului.

## Tipuri de document

| Profesorul spune | `tip` | Folder | Prefix fișier |
| --- | --- | --- | --- |
| planificare, planificare calendaristică, planificare anuală, proiectare | `planificare` | `Planificari` | `Planificare` |
| test inițial, testul inițial, evaluare inițială | `test_initial` | `Teste` | `Test_Initial` |
| test final, testul final, evaluare finală | `test_final` | `Teste` | `Test_Final` |
| test, lucrare, teză, lucrare de evaluare, lucrare de verificare | `test` | `Teste` | `Test` |
| evaluare, evaluare sumativă | `evaluare` | `Teste` | `Evaluare` |
| fișă, fișă de lucru | `fisa` | `Fise` | `Fisa` |
| proiect | `proiect` | `Proiecte` | `Proiect` |
| lecție, plan de lecție | `lectie` | `Lectii` | `Lectie` |
| barem, bareme, rezolvări | `barem` | `Bareme` | `Barem` |

Dacă profesorul spune doar „test”, se folosește `test`. Se întreabă „inițial, final sau de evaluare?” doar dacă răspunsul schimbă rezultatul (de exemplu, pentru un test de la începutul anului).

## Anul școlar

- Format canonic: `YYYY-YYYY`, de exemplu `2025-2026`.
- „anul 2025” → se confirmă: „Adică anul școlar 2025-2026?”
- „2025/2026”, „2025-2026”, „anul școlar 2025-2026” → `2025-2026`.
- Dacă nu este precizat, se folosește anul școlar curent (septembrie–august).

## Expresii frecvente

| Expresie | Ce înseamnă |
| --- | --- |
| „Am nevoie de...” | `CAUTĂ` |
| „Găsește-mi...” | `CAUTĂ` |
| „Descarcă-o” | `DESCARCĂ` |
| „Am pus un fișier în De_Aranjat” | `ARANJEAZĂ` |
| „Aranjază fișierele” | `ARANJEAZĂ` |
| „Fă-mi un test” | `GENEREAZĂ` |
| „Adaugă un exercițiu” | `MODIFICĂ` |
| „Scoate exercițiul 3” | `MODIFICĂ` |
| „Ce am la clasa a II-a?” | `LISTEAZĂ` |
| „Cu ce mă poți ajuta?” | `AJUTOR` |

## Ce să întrebe asistentul

Se întreabă doar dacă lipsește o informație necesară:

- clasa („Pentru ce clasă?”);
- materia („La ce materie?”);
- tipul („Planificare, test sau fișă?”);
- anul școlar, dacă este ambiguu („Adică anul școlar 2025-2026?”);
- pentru generare: punctajul, durata sau capitolele, doar dacă nu au fost precizate și contează.

Nu se întreabă:

- ce sub-agent să folosească;
- ce unealtă sau script să ruleze;
- în ce folder să salveze (se deduce din introducere).

## Exemple de normalizare

| Intrarea profesorului | Ieșirea canonică |
| --- | --- |
| „planificare mate cls 3, 2025” | `planificare`, `Matematica`, `III`, `2025-2026` |
| „test initial la romana pentru a II-a” | `test_initial`, `Romana`, `II` |
| „fișă de lucru la științe, pregătitoare” | `fisa`, `Stiinte`, `Pregatitoare` |
| „barem pentru testul de mate de clasa 4” | `barem`, `Matematica`, `IV` |
