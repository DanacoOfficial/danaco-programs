---
name: pa11y
description: "Pakiet kompetencji: audyt dostępności WCAG 2.2 AA stron i aplikacji web na serwerze Danaco Nexus – pa11y 10 z dwoma silnikami (HTML CodeSniffer + axe-core 4.13), pa11y-ci dla wielu adresów, stany po interakcji (akcje: menu, okna modalne, kroki formularza), widok telefonu, test obsługi klawiaturą (kolejność i widoczność fokusu, elementy nieosiągalne, ucieczka fokusu z dialogu) oraz raport po polsku z deduplikacją, priorytetami P1–P3 i kryteriami WCAG dla klienta. Uczy, co wykrywa który silnik, czego nie wykryje żaden automat (przegląd ręczny), jak naprawiać typowe naruszenia i jakie są wymogi prawne (ustawa o dostępności cyfrowej, Europejski Akt o Dostępności od 28.06.2025). Użyj przy „sprawdź dostępność strony”, „audyt WCAG przed oddaniem”, „deklaracja dostępności”, „bramka a11y w CI”, „czy sklep spełnia EAA”, „formularz nie działa z czytnikiem ekranu”. Ogólna ocena strony (wydajność + SEO) – lhci; testy E2E z axe – playwright."
---

# pa11y – audyt dostępności WCAG

pa11y otwiera stronę w Chrome bez okna i sprawdza ją silnikami HTML CodeSniffer (`htmlcs`) i axe-core
(`axe`): wskazuje kryterium WCAG, selektor i fragment HTML każdego naruszenia. Na Nexusie: `pa11y`
10.0.0, `pa11y-ci` 4.1.1, `axe` (CLI) 4.13.0; nakładka sama wskazuje serwerowy Chrome.

## 1. Kiedy i po co

| Zadanie | Narzędzie |
|---|---|
| Audyt WCAG strony/szablonu przed oddaniem, raport dla klienta | **pa11y** (`scripts/audyt-a11y.sh`) |
| Bramka a11y w CI na liście kluczowych adresów | **pa11y-ci** (`threshold: 0`) albo `audyt-a11y.sh --prog 0` |
| Stany po interakcji (menu, modal, koszyk) | **pa11y** z `actions` |
| Obsługa klawiaturą, fokus, dialogi | `scripts/test-klawiatury.mjs` (Playwright) |
| Dostępność w trakcie testu E2E konkretnego przepływu | `playwright` + `@axe-core/playwright` |
| Błędy dostępności już w kodzie komponentów | `eslint` + `eslint-plugin-jsx-a11y` |
| Ogólna ocena (wydajność, SEO, a11y punktowo) | `lhci` / `lighthouse` |
| Dostępność PDF (PDF/UA) | `verapdf` |
| Ocena sensu treści, czytnik ekranu | człowiek (`references/przeglad-reczny.md`) |

## 2. Model mentalny specjalisty

1. **Automat znajduje 30–50 % problemów.** Zielony pa11y to warunek konieczny, nie dowód zgodności.
   Raport zgodności = automat + klawiatura + przegląd ręczny.
2. **Dwa silniki, bo widzą inaczej.** htmlcs zgłasza pola tylko z `placeholder` i sprawdza elementy
   ukryte; axe uznaje `placeholder` za nazwę i pomija ukryte, ale lepiej liczy kontrast w stanie
   widocznym. Surowe liczby z obu sumują się z duplikatami – licz problemy na element.
3. **Stan ma znaczenie.** Menu, okna, błędy formularza, kroki koszyka nie istnieją przy załadowaniu –
   audytuj je akcjami (przykład 02: kontrast menu tylko po otwarciu).
4. **Priorytet = wpływ na użytkownika.** P1 blokuje (brak nazwy pola/przycisku/obrazu, nieosiągalne
   z klawiatury, zablokowane powiększanie), P2 utrudnia (kontrast, język, tytuł), P3 porządkowe.
5. **Natywny HTML przed ARIA.** `<button>`, `<label for>`, `<dialog>`, `<nav>` dają semantykę i obsługę
   klawiaturą za darmo; ARIA tylko tam, gdzie HTML nie wystarcza – źle użyte szkodzi.
6. **Naprawiaj komponent, nie stronę.** Problem „na N stronach” to szablon – jedna poprawka.

## 3. Środowisko Nexusa (sprawdzone 02.10.2026)

- `pa11y --version` 10.0.0; audyt strony lokalnej dwoma silnikami 1,5–2 s; 2 strony w skrypcie 3,2 s.
- Nakładka ustawia `PUPPETEER_EXECUTABLE_PATH` na serwerowy Chrome; skrypty pakietu dodają
  `--no-sandbox` i `env -u DISPLAY`.
- Strony testowe przez `python3 -m http.server PORT --bind 127.0.0.1 --directory KATALOG` (PID zapisz
  od razu: `& SRV=$!` – nie przez podpowłokę, bo zostanie proces-sierota).
- Komunikaty axe po angielsku z linkiem do dequeuniversity – raport dla klienta generuj po polsku
  (`scripts/raport-a11y.py`).

## 4. Przepisy

### A. Audyt strony/serwisu i raport dla klienta
1. Wybierz szablony: strona główna, lista, karta produktu, koszyk, formularze, logowanie, artykuł.
2. `scripts/audyt-a11y.sh --lista adresy.txt` (lub `--sitemap URL`; `--telefon` dla widoku 390 px;
   `--korzen main` dla samej treści) → `wyniki/a11y/raport.md`, `zadania.csv`, JSON per strona.
3. Dla każdego szablonu `node scripts/test-klawiatury.mjs URL` (i z `--telefon`).
4. Stany po interakcji: konfiguracja z `actions` (przepis B), dialogi – `test-klawiatury.mjs --klik … --kontener …`.
5. Przegląd ręczny wg `references/przeglad-reczny.md` §2 (15–30 min na szablon).
6. Raport: tabela P1/P2/P3 z kryterium, elementem i poprawką; zrzuty; wynik klawiatury; ustalenia
   ręczne; status zgodności (pełna/częściowa/brak) – nie na podstawie samego automatu.
   Wzorzec: `examples/01-formularz-zamowienia` (25 ustaleń surowych → 12 elementów → 0 po poprawkach).

### B. Stany po interakcji
`pa11y --config stan.json URL` z `"actions": ["click element #otworz-menu", "wait for element #menu to be visible", "screen capture wyniki/menu.png"]`,
opcjonalnie `"viewport": {"width": 390, "height": 844, "isMobile": true}`. Inne akcje: `set field #email to …`,
`check field #zgoda`, `press key Enter`, `navigate to …`, `wait for url to be …`. Wzorzec:
`examples/02-stany-interakcji`.

### C. Bramka w CI
`pa11y-ci --config .pa11yci.json` (lista adresów, `defaults.runners: ["axe","htmlcs"]`, `threshold: 0`)
albo `scripts/audyt-a11y.sh --lista … --prog 0` (kod 1 przy P1/P2). Nowe projekty: próg 0 od początku;
przejmowane: zmierz stan, zapisz jako próg, obniżaj co wydanie. `ignore` tylko z uzasadnieniem
(element zewnętrzny poza kontrolą) – w pliku konfiguracji z komentarzem w PR.

### D. Naprawa typowych naruszeń
| Ustalenie | Poprawka |
|---|---|
| obraz bez `alt` (1.1.1) | opis funkcji/treści; dekoracja `alt=""`; ikona w przycisku: `alt=""` + `aria-label` przycisku |
| pole bez etykiety (1.3.1, 4.1.2) | widoczne `<label for>`; `autocomplete`; placeholder tylko jako przykład |
| przycisk/link bez nazwy (4.1.2, 2.4.4) | tekst albo `aria-label`; link opisowy („Regulamin sklepu (PDF, 120 KB)”) |
| kontrast (1.4.3) | tekst ≥ 4,5:1, duży ≥ 3:1; htmlcs podaje kolor zastępczy; elementy UI i fokus ≥ 3:1 (1.4.11) |
| brak `lang` (3.1.1), tytułu (2.4.2) | `<html lang="pl">`, unikalny `<title>` |
| `div onclick` (2.1.1) | `<button type="button">` |
| `outline:none` (2.4.7) | `:focus-visible { outline: 3px solid …; outline-offset: 2px }` |
| okno modalne (2.4.3, 4.1.2) | `<dialog>` + `showModal()`, `aria-labelledby`, powrót fokusu do wyzwalacza |
| `bypass` (2.4.1) | landmark `<main>` i link „Przejdź do treści” |

## 5. Kryteria jakości efektu

- Oba silniki, WCAG2AA, widok desktop i telefon dla stron publicznych; stany interakcji kluczowych komponentów.
- Raport: ustalenia zdeduplikowane na element, priorytety P1–P3, kryterium WCAG, element, poprawka,
  problemy wspólne oznaczone jako komponent.
- Test klawiatury bez problemów albo opisane wyjątki; przegląd ręczny wykonany i opisany.
- Po poprawkach: 0 ustaleń P1/P2 w automacie i w teście klawiatury (liczby z bieżącego przebiegu).
- Żadne `ignore` bez pisemnego uzasadnienia; status zgodności zgodny ze stanem po przeglądzie ręcznym.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] `audyt-a11y.sh` (oba silniki) na wszystkich szablonach; wynik i ścieżka raportu podane.
- [ ] `test-klawiatury.mjs` na szablonach i dialogach.
- [ ] Stany po interakcji (menu, modal, błędy formularza, koszyk) sprawdzone akcjami.
- [ ] Przegląd ręczny (klawiatura, czytnik, 200 %/320 px, kolor, treści) – ustalenia w raporcie.
- [ ] Raport po polsku z priorytetami; komunikaty axe przetłumaczone/streszczone.
- [ ] Serwery testowe zatrzymane (`ss -ltn`), pliki prób usunięte (`rm -r`).

## 7. Łańcuchy z innymi programami katalogu

- **Bramka web:** `eslint` (+ jsx-a11y) → `vitest` (komponenty z Testing Library – zapytania po roli) →
  build → `playwright` (E2E + axe w stanach) → `lhci` → **pa11y** → `regresja-wizualna`.
- **Responsywność i cele dotyku:** `playwright/scripts/przeglad-responsywny.mjs` (overflow, cele < 24 px).
- **Kontrast w systemie projektowym:** tokeny kolorów (`tokeny-projektowe`, `style-dictionary`) – kontrast
  sprawdzaj na parach tokenów, nie na pojedynczych stronach.
- **Dokumenty:** PDF dostępne – `verapdf` (PDF/UA); treści – `languagetool`, `vale` (prosty język).
- **Raport:** CSV → arkusz/`duckdb`; Markdown → `pandoc` (DOCX/PDF dla klienta).

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Opcje pa11y, 17 sprawdzonych przepisów (silniki, JSON/CSV/HTML, ignore, threshold, config, akcje, telefon, pa11y-ci, czasy) | `references/opcje-i-przepisy.md` |
| Wymogi prawne, nowe kryteria WCAG 2.2, priorytety napraw, błędne przekonania, pa11y vs axe w Playwright | `references/reguly-wcag-i-priorytetyzacja.md` |
| Czego automat nie wykryje: test klawiatury, lista przeglądu ręcznego, zapis wyniku | `references/przeglad-reczny.md` |
| Audyt wielu stron + raport po polsku | `scripts/audyt-a11y.sh [--lista F | --sitemap URL | URL…] [--telefon] [--korzen SEL] [--czekaj ms] [--standard WCAG2AA] [--prog 0] [--wyniki W]` |
| Raport z istniejących JSON-ów pa11y | `python3 scripts/raport-a11y.py wyniki/*.json [--md R.md] [--csv Z.csv] [--prog 0]` |
| Test klawiatury, dialogi | `node scripts/test-klawiatury.mjs URL [--maks 60] [--telefon] [--klik SEL] [--kontener SEL]` |
| Formularz: audyt → raport → poprawki → 0 | `examples/01-formularz-zamowienia/` |
| Menu i okno modalne: akcje, różnice silników, `<dialog>` | `examples/02-stany-interakcji/` |

Licencje: pa11y LGPL-3.0 (użycie jako narzędzia bez ograniczeń), axe-core MPL-2.0, HTML CodeSniffer BSD-3.
