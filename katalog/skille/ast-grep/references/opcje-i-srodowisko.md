---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/opcje-i-srodowisko.md
temat: "Ścieżki, alias sg, pliki tymczasowe, podkomendy, opcje run i scan, kody wyjścia, pola reguły YAML"
---

# ast-grep – ścieżki, środowisko, opcje, kody wyjścia (sprawdzone 29.09.2026, 0.45.3)

Kiedy czytać ten plik: gdy potrzebna jest opcja spoza `SKILL.md`, znaczenie kodu wyjścia, lista języków, pola reguły YAML albo wiedza, gdzie ast-grep zapisuje pliki.

## Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `ast-grep` → `/danaco-nexus/danaco-programs/kod/node/bin/ast-grep` (dowiązanie, bez nakładki i bez zmiennych) |
| Program | `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/@ast-grep/cli/ast-grep` — ELF x86-64, 52 MB (wszystkie gramatyki w środku) |
| Alias `sg` | `/danaco-nexus/danaco-programs/kod/node/bin/sg` → osobna mała binarka (439 KB) z tego samego pakietu; wypisuje na stderr `WARNING: sg is deprecated. Use ast-grep instead.` i działa jak `ast-grep` |
| Systemowe `sg` | `/usr/bin/sg` → `newgrp` (zmiana grupy). Katalog `kod/node/bin` stoi w PATH przed `/usr/bin`, więc w sesji z `sciezki.sh` wygrywa ast-grep; w PATH bez programów Danaco `sg` to `newgrp` — w skryptach pisz `ast-grep` |
| Wersja | `ast-grep --version` → `ast-grep 0.45.3` (pakiet `@ast-grep/cli` 0.45.3) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, wpis `ast-grep` (`obowiazkowy_dla: kod, praca-rownolegla`); `sg` nie ma wpisu ani polecenia w `/danaco-nexus/danaco-programs/bin` |
| Konfiguracja projektu | `sgconfig.yml` w katalogu projektu lub wyżej (szukany w górę od katalogu bieżącego) albo `-c ŚCIEŻKA`; ścieżki `ruleDirs` liczone względem pliku konfiguracji |
| Języki (`-l`) | Bash, C, Cpp, CSharp, Css, Dart, Elixir, Go, Haskell, Hcl, Html, Java, JavaScript, Json, Kotlin, Lua, Markdown, Nix, Php, Python, Ruby, Rust, Scala, Solidity, Swift, Tsx, TypeScript, Yaml; akceptowane też skróty (`ts`, `py`, `js`) i nazwy małymi literami |

## Pliki tymczasowe i pamięć podręczna

- ast-grep nie ma pamięci podręcznej ani pliku stanu. Próba z `HOME` i `XDG_CACHE_HOME` ustawionymi na
  pusty katalog (29.09.2026): po `run` i `scan` katalog nadal pusty. Zapisuje tylko pliki źródłowe
  przy `-U`/`--update-all`, snapshoty testów (`ast-grep test -U`) i szkielety z `ast-grep new`.
- Eksperymenty z regułami i kopie kodu do próbnych przepisań trzymaj w `$TMPDIR`
  (`/danaco-nexus/danaco-cache/konta/$USER/tmp`, sprzątany po 2 dniach nieużywania), np.
  `mkdir -p "$TMPDIR/sg-proba" && cp -r src "$TMPDIR/sg-proba/"`. Nigdy w `~` (zamknięty do zapisu)
  i nie w repozytorium, jeśli to tylko próba.
- `ast-grep new project -y` wpisuje do `sgconfig.yml` **ścieżki bezwzględne** katalogu, w którym go
  uruchomiono (sprawdzone: `ruleDirs: - /danaco-nexus/danaco-cache/.../rules`). Szkielet założony w `$TMPDIR`
  i przeniesiony do projektu wskazywałby katalog, który za 2 dni zniknie — zamień na względne
  (`rules`, `rule-tests`, `utils`), przepis 9 w `references/przepisy.md`.
- Wynik do dalszej obróbki (JSON, SARIF) zapisuj w `$TMPDIR` albo w katalogu artefaktów projektu,
  nie obok źródeł.

## Przegląd opcji i podkomend

| Podkomenda | Do czego |
|---|---|
| `run` (domyślna) | jednorazowe wyszukanie (`-p`) i przepisanie (`-r`, `-U`) z wiersza poleceń |
| `scan` | reguły z pliku (`-r reguła.yml`), z tekstu (`--inline-rules`) albo z projektu (`sgconfig.yml`) |
| `test` | testy reguł: przypadki `valid`/`invalid` i snapshoty w `rule-tests/__snapshots__` |
| `new project\|rule\|test\|util` | szkielety plików; `-y` bez pytań, `-l` język |
| `outline` | symbole plików: klasy, funkcje, importy, eksporty, sygnatury |
| `lsp` | serwer języka (stdio) dla edytorów — reguły projektu jako diagnostyka (w edytorze niesprawdzone) |
| `completions` | skrypt uzupełniania powłoki |

Najważniejsze opcje `run` i `scan` (z `--help` wersji 0.45.3):

| Opcja | Działanie |
|---|---|
| `-p, --pattern` | wzorzec; `$X` — jeden węzeł, `$$$X` — zero lub więcej węzłów, `$_` — węzeł bez przechwytywania |
| `-r, --rewrite` | zamiennik (`run`); w regułach pole `fix` |
| `-U, --update-all` | zapisz zmiany bez pytania (bez tej opcji tylko diff) |
| `-i, --interactive` | przegląd zmian po kolei w trybie pełnoekranowym — tylko dla człowieka przy terminalu |
| `-l, --lang` | język wzorca; wymagany przy `--stdin` i `--debug-query` |
| `-k, --kind` | szukaj po typie węzła gramatyki (`class_declaration`, `call_expression`…) |
| `--selector KIND` | z wzorca z kontekstem wybierz węzeł danego typu (przepis 5 w `references/przepisy.md`) |
| `--strictness` | `cst`, `smart` (domyślna), `ast`, `relaxed`, `signature`, `template` — jak ściśle porównywać |
| `--debug-query=ast\|cst\|pattern\|sexp` | drzewo wzorca — nauka nazw węzłów |
| `--json[=pretty\|stream\|compact]` | wynik strukturalny; `stream` — jeden obiekt w linii |
| `--files-with-matches` | tylko nazwy plików z trafieniem |
| `--globs '!**/gen/**'` | włącz/wyklucz ścieżki (można powtarzać) |
| `--no-ignore vcs\|hidden\|dot\|…` | nie respektuj `.gitignore`, plików ukrytych itd. |
| `-A/-B/-C N` | linie kontekstu wokół trafienia |
| `-j, --threads N` | liczba wątków (0 = automatycznie) |
| `--inspect summary` | na stderr: czy znaleziono projekt, ile plików przeskanowano i pominięto |
| `--stdin` | kod z wejścia standardowego |
| `scan -r/--inline-rules/--filter REGEX` | wybór reguł; `--min-severity` |
| `scan --error/--warning/--info/--hint/--off[=ID]` | nadpisanie wagi reguł z linii poleceń |
| `scan --format github\|sarif`, `--report-style rich\|medium\|short` | format raportu |
| `scan --max-results N`, `--include-metadata` | limit trafień, metadane reguły w JSON |

Kody wyjścia (sprawdzone): `run` — 0 są trafienia, 1 brak trafień; `scan` — 0 bez błędów (także gdy są
ostrzeżenia), 1 gdy jest diagnostyka o wadze `error`; 3 — błąd użycia (brak `sgconfig.yml` przy
`scan` bez `-r`, `--stdin` bez `--lang`); `test` — 4 przy nieudanym teście lub niezgodnym snapshocie.

Pola reguły YAML: `id`, `language`, `rule` (reguły atomowe `pattern`, `kind`, `regex`; relacyjne
`inside`, `has`, `precedes`, `follows` z `stopBy` i `field`; złożone `all`, `any`, `not`, `matches`),
`constraints` (warunki na meta-zmienne), `message`, `note`, `severity` (`error`, `warning`, `info`,
`hint`, `off`; bez pola raport pokazuje `help`), `fix`, `utils`, `files`/`ignores`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/opcje-i-srodowisko.md`
