---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/options-and-environment.md
temat: "Polecenie, wersja, języki, podkomendy i opcje run i scan, kody wyjścia, pola reguły YAML, pliki tymczasowe"
---

# Opcje, środowisko, języki, kody wyjścia

Kiedy czytać ten plik: gdy potrzebna jest opcja spoza `SKILL.md`, lista języków, pola reguły YAML albo
wiedza, gdzie ast-grep zapisuje pliki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ast-grep` (`/danaco-nexus/danaco-programs/bin/ast-grep`), wersja `ast-grep 0.45.3` |
| alias `sg` | działa z ostrzeżeniem o wycofaniu; bez PATH Danaco `/usr/bin/sg` to `newgrp`, więc w skryptach pisz `ast-grep` |
| pamięć podręczna | brak; zapisuje tylko pliki źródłowe przy `-U`, snapshoty testów i szkielety z `new` |
| konfiguracja | `sgconfig.yml` szukany w górę od bieżącego katalogu albo `-c ścieżka`; ścieżki liczone względem pliku |
| próby i klony | `$TMPDIR`; `~` jest zamknięty do zapisu |

Języki (`-l`): Bash, C, Cpp, CSharp, Css, Dart, Elixir, Go, Haskell, Hcl, Html, Java, JavaScript, Json,
Kotlin, Lua, Markdown, Nix, Php, Python, Ruby, Rust, Scala, Solidity, Swift, Tsx, TypeScript, Yaml; skróty
`ts`, `py`, `js`, `rs`, `go` działają.

## Podkomendy

| Podkomenda | Do czego |
|---|---|
| `run` (domyślna) | jednorazowe wyszukanie `-p` i przepisanie `-r`, zapis `-U` |
| `scan` | reguły z pliku (`-r`), tekstu (`--inline-rules`) lub projektu (`-c sgconfig.yml`) |
| `test` | testy reguł: `valid`/`invalid`, snapshoty |
| `new project\|rule\|test\|util` | szkielety plików (`-y` bez pytań, ścieżki bezwzględne w `sgconfig.yml`) |
| `outline PLIK` | symbole pliku: klasy, funkcje, importy, sygnatury (mapa dużego pliku przed czytaniem) |
| `lsp` | serwer języka dla edytorów |

## Najważniejsze opcje run i scan

| Opcja | Działanie |
|---|---|
| `-p`, `-l` | wzorzec i język; `-l` wymagany przy `--stdin` i `--debug-query` |
| `-r`, `-U` | zamiennik (diff), zapis bez pytania |
| `-k KIND`, `--selector KIND` | szukaj po typie węzła; wybór węzła z wzorca z kontekstem |
| `--strictness` | `cst`, `smart` (domyślny), `ast`, `relaxed`, `signature`, `template` |
| `--debug-query=ast\|cst\|pattern\|sexp` | drzewo wzorca lub kodu |
| `--json[=stream\|compact\|pretty]` | wynik strukturalny; `stream` — obiekt na wiersz z `file`, `range` (od 0), `text`, `lines`, `metaVariables` |
| `--globs`, `--no-ignore vcs\|hidden\|dot` | zakres plików |
| `-A/-B/-C N`, `--files-with-matches` | kontekst, tylko nazwy plików |
| `-j N`, `--inspect summary` | wątki; statystyka skanu na stderr |
| `scan --filter REGEX`, `--error[=ID]`, `--warning`, `--off` | wybór reguł i nadpisanie wagi |
| `scan --format github\|sarif`, `--report-style rich\|medium\|short` | format raportu |
| `scan --max-results N`, `--include-metadata` | limit i metadane reguły w JSON |

Kody wyjścia: `run` 0 są trafienia, 1 brak; `scan` 0 bez diagnostyki `error` (także przy ostrzeżeniach), 1 jest
diagnostyka `error`; `test` 4 przy nieudanym teście lub niezgodnym snapshocie; 3 błąd użycia.

## Pola reguły YAML

`id`, `language`, `rule` (`pattern`, `kind`, `regex`, `nthChild`; relacje `inside`, `has`, `follows`,
`precedes` z `stopBy` i `field`; `all`, `any`, `not`, `matches`), `constraints`, `transform`, `message`, `note`,
`severity` (`error`, `warning`, `info`, `hint`, `off`), `fix`, `utils`, `files`, `ignores`, `url`, `metadata`.
Komentarz `ast-grep-ignore: ID` w wierszu poprzedzającym trafienie wycisza regułę dla tego wiersza.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/options-and-environment.md`
