# typos — materiały rozszerzone

Ten plik czytaj, gdy podstawowy `SKILL.md` nie wystarcza: pełny format `_typos.toml`, tabela
decyzyjna „które narzędzie językowe wybrać", kody wyjścia i typowe pułapki na projektach Danaco
(mieszanka polskiego tekstu i angielskiego kodu).

## Pełny format `_typos.toml`

Plik szukany automatycznie w katalogu bieżącym i w każdym katalogu nadrzędnym aż do korzenia gita
(podobnie jak `.gitignore`). Nazwa: `_typos.toml`, `typos.toml`, albo sekcja `[tool.typos]` w
`pyproject.toml` (dla projektów Python — wygodne, bo nie dodaje kolejnego pliku w repo).

```toml
# _typos.toml — pełny szablon dla projektu Danaco

[default]
# Zamień domyślny (bardzo obszerny) słownik na węższy — rzadko potrzebne.
# locale = "en-us"   # sugestie w amerykańskim, nie brytyjskim angielskim

[default.extend-words]
# słowo "błędne" (klucz) = "poprawne" (wartość); gdy oba takie same, to czysty wyjątek
danaco = "danaco"
nexus = "nexus"
readme = "readme"

[default.extend-identifiers]
# całe identyfikatory kodu (zmienne, funkcje) do pominięcia w całości, nawet jeśli
# rozbite na słowa wyglądałyby jak literówka
customAPIEndpoint = "customAPIEndpoint"

[type.py]
# nadpisania per-typ pliku — rzadko potrzebne, typos ma już sensowne domyślne ustawienia per język
extend-glob = ["*.pyi"]

[files]
extend-exclude = [
  "CHANGELOG.md",     # historyczne wpisy, nie poprawiaj wstecz
  "*.lock",            # pliki blokad zależności — nie tekst do czytania
  "vendor/",           # kod obcy, nie nasz do poprawiania
  "*.min.js",          # zminifikowany kod
]
ignore-hidden = true    # (domyślnie true) pomija pliki/katalogi zaczynające się od kropki
```

Kolejność pierwszeństwa: flaga `-c ŚCIEŻKA` w poleceniu > `_typos.toml` w katalogu bieżącym >
`_typos.toml` w katalogu nadrzędnym > wbudowane domyślne. `--isolated` wyłącza wszystkie pliki
konfiguracyjne (zostaje czysty słownik domyślny) — dobre do sprawdzenia „czy to config coś ukrywa".

## Kody wyjścia — pełna tabela

| Kod | Znaczenie | Co robić |
|---|---|---|
| 0 | Brak literówek (albo `--write-changes` powiodło się) | kontynuuj (np. pozwól na commit) |
| 2 | Znaleziono literówki | pokaż listę, nie blokuj automatycznie bez przeglądu |
| 1 | Błąd użycia (zła flaga, nieistniejąca ścieżka, zepsuty `_typos.toml`) | to błąd wywołania, nie wynik kontroli — napraw polecenie |

## Tabela decyzyjna: które narzędzie językowe/kodowe wybrać

| Potrzeba | Narzędzie | Dlaczego nie `typos` |
|---|---|---|
| Literówka w angielskim słowie w kodzie/komentarzu | **typos** | to jest dokładnie jego zadanie |
| Ortografia polskiego tekstu (treści portalu, UI) | **hunspell -d pl_PL** lub **languagetool** | `typos` nie zna polskiego słownika |
| Gramatyka i interpunkcja polska/angielska | **languagetool** (rozumie zdania) | `typos` sprawdza pojedyncze słowa bez kontekstu |
| Styl, terminologia, zakazane sformułowania | **vale** (reguły projektu) | `typos` nie ocenia stylu, tylko pisownię |
| Literówka w nazwie zmiennej vs. zła nazwa semantycznie | **typos** (literówka) / **code-review** (nazwa) | `typos` nie ocenia jakości nazw, tylko pisownię liter |
| Duplikaty kodu / martwy kod | **jscpd / knip / deadcode** | poza zakresem `typos` |

## Typowe pułapki na projektach Danaco (polski tekst + angielski kod w jednym repo)

1. **Komentarze i commit message po polsku z angielskimi terminami technicznymi w środku.**
   `typos` sprawdza całą treść pliku, nie tylko stringi — w pliku `.md` z mieszanym tekstem złapie
   literówkę w angielskim słowie osadzonym w polskim zdaniu (potwierdzone w teście: zdanie polskie
   nietknięte, angielskie literówki w tej samej linii złapane), ale nie tknie sąsiedniego polskiego
   błędu. To zamierzone, nie błąd.

2. **Nazwy klientów i marek brzmiące jak angielska literówka.** Krótkie, nietypowe nazwy własne
   czasem pasują do wzorca znanej literówki. Zamiast ignorować ostrzeżenie ręcznie przy każdym
   uruchomieniu, dodaj jednorazowo do `[default.extend-words]` — to jedyny trwały sposób.

3. **Pliki wygenerowane trafiające do repo** (np. `package-lock.json`, zminifikowany JS, zrzuty
   danych). Zawsze dodawaj je do `[files] extend-exclude`, bo skan takich plików jest bezcelowy
   (fałszywe pozytywy w losowych ciągach znaków) i marnuje czas przeglądu.

4. **`-w` bez wcześniejszego `--diff` na pliku z kodem, nie prozą.** W kodzie źródłowym literówka
   bywa częścią identyfikatora używanego w wielu miejscach (np. nazwa funkcji publicznego API) —
   automatyczna naprawa w jednym pliku nie zmieni wywołań w innych plikach i zepsuje kompilację.
   Dla kodu: najpierw `--diff`, potem ręczna decyzja, czy to bezpieczne globalne przemianowanie
   (do tego lepiej `ast-grep`/edytor z refaktoryzacją niż `-w`), czy lokalna literówka w komentarzu
   (bezpieczne dla `-w`).

## Skrypt pomocniczy: raport tylko nowych literówek względem gałęzi bazowej

```bash
#!/usr/bin/env bash
# scripts/typos-diff-branch.sh GAŁĄŹ_BAZOWA
# Sprawdza tylko pliki zmienione względem danej gałęzi — szybciej niż całe repo
# i nie krzyczy na stare, już zaakceptowane literówki w niezmienionych plikach.
set -euo pipefail
BAZA="${1:-main}"
git diff --name-only --diff-filter=ACMR "${BAZA}...HEAD" | typos --file-list -
```
Użycie: `bash scripts/typos-diff-branch.sh main` w katalogu repo — zwraca kod wyjścia 2 tylko gdy
literówka jest w linii zmienionej w tym PR, a nie gdzieś w reszcie (dużego, starszego) repozytorium.
