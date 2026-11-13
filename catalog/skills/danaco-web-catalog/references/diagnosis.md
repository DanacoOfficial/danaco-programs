---
skill: danaco-web-catalog
danaco-id: danaco-id-0099
program: danaco-web-catalog
plik: references/diagnosis.md
temat: "Diagnoza: objaw, przyczyna, naprawa dla wyszukiwania, składania witryny, motywu, kontroli i szablonów z kolekcji"
---

# Diagnoza

Kiedy czytać ten plik: gdy wyszukiwanie niczego nie zwraca, budowa się zatrzymuje, wygląd odbiega od oczekiwania albo
`kontrola-witryny.cjs` zgłasza błąd. Najpierw objaw, potem przyczyna i naprawa; kolumna „Sprawdź” to polecenie, które potwierdza
przyczynę, zanim cokolwiek zmienisz.

| Objaw | Przyczyna | Sprawdź | Naprawa |
|---|---|---|---|
| `szukaj` zwraca 0 wyników albo kod 1 | zapytanie angielskie w polu polskim albo zbyt wąskie; brak `--kolekcja` | `danaco-web-catalog kategorie` | nazwa kategorii z listy, `--kolekcja`, krótsza fraza |
| wynik bez zrzutów | wynik tekstowy, nie `--json` | pole `zrzuty` w JSON | `--json`; szablon bez zrzutów: `podglad-szablonu.sh` |
| `arkusz-kandydatow.py`: `ModuleNotFoundError: PIL` | zwykły `python3` nie ma Pillow | `python3 -c "import PIL"` | `/danaco-nexus/danaco-programs/code/python/srodowiska/dane/bin/python -I` |
| `pnpm install --offline` kończy się błędem | brak metadanych w pamięci | komunikat `package mirror` | `--prefer-offline` (robi to `zloz-witryne.sh`) |
| budowa: `Cannot find ... sections` | niepoprawione ścieżki | `grep @source src/styles/global.css` | `zloz-witryne.sh` albo kroki 2–3 z `kit/core/README.md` |
| budowa zatrzymana z listą pól | `props` sekcji niezgodne ze schematem Zod | komunikat z nazwą pola | `pokaz ID --json`, pole `przyklad_props` |
| motyw w zrzucie inny niż `site.theme` | motywu nie skopiowano do `themes/` albo `defaultTheme` w `danaco.config.mjs` | `grep data-theme-name dist/index.html` | kopia motywu, spójne nazwy w `site.yaml` i `danaco.config.mjs` |
| tryb ciemny nie włącza się w pomiarze | przełącznik czyta `localStorage` `danaco-mode`, nie preferencję systemu | `grep danaco-mode dist/index.html` | `kontrola-witryny.cjs --tryb dark` ustawia klucz |
| `blok-marki.py` kod 1 | kolor za jasny albo za szary dla tła motywu: żaden stopień skali nie ma 4,5:1 | komunikat skryptu | ciemniejszy kolor wejściowy |
| kontrast linków poniżej 4,5:1 po zmianie koloru | `--color-primary` ustawiony ręcznie | wiersz „najsłabszy kontrast” w pomiarze | `blok-marki.py --motyw` |
| `podmien-marke.py` zgłasza pozostałe wystąpienia | odmienione formy nazwy („Soli”), nazwy w obrazach | wypisane `plik:linia` | ręczna poprawka, obrazy z nazwą wymień |
| pomiar: `zakazane` na własnym słowie | zakazane słowo występuje w poprawnej treści („sól”) | wiersz „zakazane napisy” | zakazuj całej nazwy, nie pojedynczego słowa |
| pomiar: puste pole w zrzucie | sekcja bez danych (kolekcja pusta) | zrzut; `content/` | dodaj treść albo usuń sekcję |
| pomiar: `konsola` z `żądanie:` | zasób z innego hosta, zablokowany w pomiarze | końcówka adresu w wierszu | zasób lokalny albo usunięcie |
| zrzut szablonu: czarny ekran błędu | nakładka Vite albo Next | `serwer.log` | napraw przyczynę, np. `npm install react-is` |
| `Clerk keys are missing` | szablon wymaga logowania | `serwer.log` | atrapy kluczy i kopia bez ochrony tras |
| szablon: wykres pusty | serwer deweloperski Next | wersja budowana | `podglad-szablonu.sh` buduje produkcję |
| `vnu`: setki błędów `CSS:` | nowoczesne właściwości CSS | filtr | `grep -v 'CSS:'` |

Gdy objaw nie pasuje do żadnego wiersza: uruchom `danaco-web-catalog statystyki`, sprawdź, czy `pnpm build` w katalogu witryny
kończy się kodem 0, i dopiero potem szukaj przyczyny w treści `site.yaml`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-catalog` · danaco-id-0099 · plik `references/diagnosis.md`
