---
skill: global
danaco-id: danaco-id-0717
program: global
plik: references/labels-languages-and-htags.md
temat: "GNU GLOBAL: etykiety parserów, obsługiwane języki, opcje global i gtags, htags, porównanie z rg, ast-grep i OpenGrok"
---

# Etykiety, języki i opcje GNU GLOBAL

## Kiedy czytać ten plik

Czytaj go, gdy dobierasz sposób indeksowania wielojęzycznego repozytorium, potrzebujesz opcji spoza podstawowych albo wybierasz między GLOBAL a innymi narzędziami wyszukiwania kodu.

## Spis treści

1. Etykiety parserów
2. Opcje global
3. Opcje gtags
4. htags
5. Dobór narzędzia

## 1. Etykiety parserów

| Etykieta | Działanie |
|---|---|
| `native` (domyślna) | wbudowany parser: C, C++, Java, PHP; inne pliki pomija |
| `native-ctags` | wbudowany parser dla swoich języków, a dla reszty Universal Ctags (Python, Go, JavaScript, Rust, Kotlin i inne) |
| `new-ctags` | Universal Ctags dla wszystkich języków, także C |
| `pygments`, `native-pygments` | niedziałające na tym serwerze (parser Pygments szuka skryptu w ścieżce, której brak) |

Etykiety wskazuje zmienna `GTAGSLABEL` albo opcja `--gtagslabel`. Etykieta jest zapamiętywana w bazie: późniejsze
`global -u` wykorzystuje tę samą. Konfiguracja z etykietami leży w pliku wskazanym przez `GTAGSCONF` (ustawia go nakładka).
Universal Ctags daje głównie definicje; baza odwołań `GRTAGS` bywa pusta dla Pythona i Go.

## 2. Opcje global

| Opcja | Działanie |
|---|---|
| `-x`, `--cxref` | format rozszerzony: symbol, numer wiersza, plik, treść wiersza |
| `-r`, `--reference` | odwołania zamiast definicji |
| `-c`, `--completion` | symbole zaczynające się od prefiksu |
| `-f`, `--file` | symbole zdefiniowane w pliku |
| `-g`, `--grep` | wiersze pasujące do wzorca w zaindeksowanych plikach |
| `-P`, `--path` | lista plików w indeksie (z wzorcem – dopasowanie ścieżek) |
| `-a`, `--absolute` | ścieżki bezwzględne |
| `-i`, `--ignore-case` | ignorowanie wielkości liter |
| `-u`, `--update` | aktualizacja przyrostowa indeksu |
| `-p`, `--print-dbpath` | położenie bazy `GTAGS` |
| `--print name` | położenie `root`, `dbpath` albo `conf` |
| `-C KATALOG` | zmień katalog przed wykonaniem pracy |

## 3. Opcje gtags

| Opcja | Działanie |
|---|---|
| `gtags [KATALOG_BAZY]` | indeks bieżącego katalogu; baza w podanym katalogu |
| `gtags -C KATALOG_ZRODEL [BAZA]` | indeksuj wskazany katalog źródeł |
| `-i`, `--incremental` | aktualizacja przyrostowa (jak `global -u`) |
| `-f PLIK`, `--file PLIK` | lista plików-kandydatów (jedna ścieżka w wierszu, `-` czyta ze stdin) |
| `--accept-dotfiles` | indeksuj także pliki i katalogi z kropką na początku (domyślnie pomijane, np. `.git`) |
| `--explain` | wypisz, które pliki są pomijane i dlaczego |
| `--gtagslabel=ETYKIETA` | etykieta parsera |
| `-v` | komunikaty o postępie |

Z konfiguracji (`skip=`) pomijane są m.in. katalogi `HTML/`, pliki tymczasowe i kopie (`*.orig`, `*.bak`, `*~`), obiekty i archiwa (`*.o`, `*.a`, `*.so`, `*.zip`, `*.gz`) oraz `*.min.js`; katalogi z kropką, jak `.git`, są pomijane domyślnie. `node_modules` nie jest na liście — wskaż pliki do indeksu przez `-f` lub wykluczenia w konfiguracji.

## 4. htags

`htags` generuje z indeksu statyczny serwis HTML w katalogu `HTML/` (`index.html`, `files.html`, `defines.html`,
strony źródeł z odnośnikami do definicji i odwołań). Nie potrzebuje serwera: otwierasz `HTML/index.html`. Opcje:
`-a` (alfabetyczny wykaz), `-f` (wyszukiwanie przez CGI, wymaga serwera WWW), `-F` (przeglądanie plików), `--tree-view`.
Program ma zaszytą ścieżkę `/usr/share/global/gtags/style.css`, której na serwerze nie ma, i bez poprawki kończy się kodem 1; nakładka `bin/htags` dokłada `style.css` z katalogu programu do wyniku.

## 5. Dobór narzędzia

| Potrzeba | Narzędzie |
|---|---|
| jedno szybkie szukanie tekstu | `rg` |
| struktura kodu, wzorce do refaktoryzacji | `ast-grep` |
| wiele pytań o definicje i wywołania w C, C++, Java, PHP | `global` |
| odwołania semantyczne z rozróżnieniem modułów | serwer języka (LSP) albo indeks SCIP |
| wspólna wyszukiwarka z REST i przeglądarką dla wielu osób | `opengrok-indexer` (osobny skill) |
| plik `tags` dla edytora | `ctags` |

Pomiar na bibliotece standardowej Pythona (1037 plików): `rg` odpowiada w 6–10 ms bez przygotowania, `gtags` buduje
indeks w 0,3 s i odpowiada w 1 ms, ale daje tylko definicje; do liczenia prawdziwych wywołań lepszy jest `ast-grep`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `global` · danaco-id-0717 · plik `references/labels-languages-and-htags.md`
