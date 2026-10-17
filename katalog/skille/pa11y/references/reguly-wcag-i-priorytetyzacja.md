---
skill: pa11y
danaco-id: danaco-id-1042
program: pa11y
plik: references/reguly-wcag-i-priorytetyzacja.md
temat: "Wymogi prawne dostępności, kryteria WCAG 2.2 poza zasięgiem automatu, priorytety napraw, błędne przekonania"
---

# Reguły WCAG, priorytety napraw, wymogi prawne

Kiedy czytać ten plik: gdy piszesz raport dostępności dla klienta, ustalasz kolejność napraw,
odpowiadasz na pytanie, czy strona musi spełniać WCAG (ustawa o dostępności cyfrowej, Europejski
Akt o Dostępności), albo wybierasz między samodzielnym pa11y a axe-core w teście Playwright.

## Wymogi prawne i standard (stan na 10.2026)

- **WCAG 2.2 poziom AA** – punkt odniesienia; norma EN 301 549 (zamówienia publiczne UE) odwołuje się do WCAG.
- **Sektor publiczny w Polsce:** ustawa z 4 kwietnia 2019 r. o dostępności cyfrowej stron internetowych
  i aplikacji mobilnych podmiotów publicznych – wymóg WCAG 2.1 AA i **deklaracja dostępności** na stronie.
- **Firmy (handel elektroniczny, bankowość, usługi):** Europejski Akt o Dostępności (dyrektywa 2019/882),
  w Polsce ustawa z 26 kwietnia 2024 r., stosowana od **28 czerwca 2025 r.**; mikroprzedsiębiorcy
  świadczący usługi są zwolnieni. Sklep internetowy klienta Danaco najczęściej podlega.
- Wynik automatyczny ≠ zgodność: automaty wykrywają ok. 30–50 % problemów; deklaracja zgodności
  wymaga przeglądu ręcznego (`przeglad-reczny.md`).

## Nowe kryteria WCAG 2.2 (AA), których pa11y/axe w większości nie sprawdzą

| Kryterium | Wymóg | Jak sprawdzić |
|---|---|---|
| 2.4.11 Fokus niezasłonięty (min.) | element z fokusem nie jest całkowicie zakryty (przyklejony nagłówek, baner cookies) | Tab po stronie, zrzuty; `$SKILL_DIR/scripts/test-klawiatury.mjs` + oglądanie |
| 2.5.7 Przeciąganie | każda operacja przeciągania ma alternatywę jednym wskazaniem | ręcznie (suwaki, sortowanie) |
| 2.5.8 Rozmiar celu (min.) | cele dotyku ≥ 24×24 px (lub odstęp) | axe `target-size` (częściowo), pomiar elementów w programie `playwright` |
| 3.2.6 Spójna pomoc | pomoc/kontakt w tym samym miejscu na stronach | ręcznie |
| 3.3.7 Zbędne ponowne wpisywanie | nie każ wpisywać drugi raz tych samych danych | ręcznie (koszyk, adresy) |
| 3.3.8 Dostępne uwierzytelnianie (min.) | logowanie bez testów poznawczych (przepisywanie kodu dozwolone z wklejaniem, menedżery haseł) | ręcznie: `autocomplete`, wklejanie w polach hasła/kodu |


## Najczęstsze kategorie naruszeń WCAG AA w praktyce — jak priorytetyzować naprawę

Nie wszystkie naruszenia mają ten sam wpływ na realnych użytkowników technologii wspomagających.
Praktyczna kolejność priorytetów, od najbardziej blokujących:

1. **Brak alternatywy tekstowej dla treści nietekstowej** (`alt` na obrazach, transkrypcje dla
   audio/wideo) — bez tego użytkownik czytnika ekranu **w ogóle nie wie**, co jest na stronie w danym
   miejscu. Najwyższy priorytet, zwykle też najłatwiejsze do naprawienia.
2. **Formularze bez etykiet** — użytkownik czytnika ekranu nie wie, co ma wpisać w pole. Blokuje całkowicie
   możliwość wypełnienia formularza (zamówienie, kontakt, logowanie) — krytyczne dla stron
   transakcyjnych.
3. **Niewystarczający kontrast** — nie blokuje całkowicie, ale czyni treść nieczytelną dla osób
   słabowidzących (znacznie większa populacja niż użytkownicy czytników ekranu). Pa11y podaje
   konkretną sugestię koloru spełniającego wymóg (zweryfikowane: `#767676` dla kontrastu 4,5:1) — to
   jedna z najszybszych napraw do wdrożenia, bo nie wymaga zmiany struktury, tylko wartości koloru.
4. **Brak fokusu klawiaturowego / zła kolejność tabulacji** — blokuje użytkowników niekorzystających z
   myszy (niepełnosprawność ruchowa, ale też część użytkowników technicznych z wyboru). Pa11y częściowo
   to wykrywa, ale pełna weryfikacja wymaga ręcznego testu nawigacji klawiaturą (Tab/Shift+Tab) po
   całej stronie — automatyzacja nie zastępuje tego całkowicie.
5. **Brak landmarków/nagłówków strukturalnych** (`<nav>`, `<main>`, hierarchia `<h1>`-`<h6>`) —
   utrudnia, ale nie blokuje całkowicie nawigację przez czytnik ekranu (użytkownicy zaawansowani mają
   sposoby obejścia, ale doświadczenie jest znacznie gorsze).

## Częste błędne przekonania przy naprawianiu dostępności

- **„Dodanie `alt=''` wszędzie naprawia problem"** — puste `alt=""` jest poprawne **tylko** dla
  obrazów czysto dekoracyjnych (bez informacyjnej treści); dla obrazów niosących informację (logo,
  zdjęcie produktu, wykres) potrzebny jest opisowy tekst. Pa11y zgłasza sam brak atrybutu, nie ocenia
  jakości treści opisu — ludzka weryfikacja treści `alt` pozostaje konieczna.
- **„`aria-label` naprawia wszystko"** — nadużywanie ARIA bez zrozumienia semantyki bywa gorsze niż
  brak ARIA (błędnie użyty `role` może **ukryć** poprawną, natywną semantykę elementu HTML przed
  technologią wspomagającą). Zasada: preferuj natywne elementy HTML o właściwej semantyce (`<button>`
  zamiast `<div onclick>` z dorobionym `role="button"`) nad ARIA jako łatką na źle dobrany element.
- **„Wysoki kontrast wystarczy, nie trzeba testować z prawdziwym czytnikiem ekranu"** — automatyczne
  narzędzia (pa11y, axe, lighthouse) wykrywają wg różnych szacunków 30–50% realnych problemów
  dostępności — resztę (logiczna kolejność czytania, sensowność opisów, użyteczność w praktyce)
  wykrywa tylko ręczny test z rzeczywistym czytnikiem ekranu (np. NVDA/VoiceOver) albo z udziałem
  użytkowników korzystających z technologii wspomagających na co dzień. Traktuj `pa11y` jako **pierwszą
  linię obrony i kontrolę automatyczną**, nie jedyny, wystarczający test dostępności przed oddaniem
  ważnego projektu klienta.

## Audyt wielu podstron

Zamiast ręcznej pętli: `$SKILL_DIR/scripts/audyt-a11y.sh --lista adresy.txt` (albo `--sitemap URL`) – oba silniki,
JSON per strona, raport po polsku z deduplikacją (jeden wiersz na element), priorytetami i oznaczeniem
problemów powtarzających się na wielu stronach („[na N stronach]” = komponent wspólny, naprawa raz).
Wybieraj reprezentatywne szablony: strona główna, lista i karta produktu, koszyk, formularze, logowanie,
artykuł – nie wszystkie 200 podstron.

## Różnica względem testu dostępności wewnątrz Playwright

Program `playwright` pozwala wpiąć `@axe-core/playwright` bezpośrednio w
teście funkcjonalnym. Różnica względem samodzielnego `pa11y`:

| | `pa11y` samodzielnie | `axe-core` w teście Playwright |
|---|---|---|
| Kiedy używać | Dedykowany, cykliczny audyt dostępności całej strony w danym stanie (po załadowaniu) | Kontrola dostępności w konkretnym **stanie interakcji** (np. po otwarciu modala, po wypełnieniu formularza) w ramach istniejącego testu E2E |
| Silniki | htmlcs + axe (dwa niezależne, lepsze pokrycie) | tylko axe |
| Wygoda raportowania | Gotowy format CLI/JSON/CSV od razu | Trzeba samemu przetworzyć wynik `analyze()` |
| Typowe miejsce w kontroli | Osobny krok w kontroli web, obok lighthouse | Wewnątrz istniejącego zestawu testów E2E, przy okazji sprawdzania konkretnego przepływu |

Dla pełnego przekonania o dostępności złożonej aplikacji (nie tylko strony statycznej, ale stanów
interaktywnych: otwarte menu, rozwinięty formularz wieloetapowy) warto łączyć oba podejścia — `pa11y`
dla stanu spoczynkowego każdej podstrony, `axe-core` w Playwright dla konkretnych stanów interakcji
nieosiągalnych przez samo załadowanie strony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pa11y` · danaco-id-1042 · plik `references/reguly-wcag-i-priorytetyzacja.md`
