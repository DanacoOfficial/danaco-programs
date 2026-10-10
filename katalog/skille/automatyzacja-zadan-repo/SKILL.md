---
name: automatyzacja-zadan-repo
description: "Automatyzacja w repozytorium: just 1.45 (justfile — zadania z zależnościami, argumentami, .env, bezpieczną powłoką i --list jako dokumentacją) i git-cliff 2.14 (CHANGELOG i następny numer wersji z historii Conventional Commits: --bump, --bumped-version, --unreleased, reguły dla wersji 0.x). Uczy, jak pisać czytelne zadania i porządny dziennik zmian, co psuje wynik (commity spoza konwencji, wersjonowanie 0.x). Sięgaj przy „zrób justfile/Makefile zadań”, „wygeneruj CHANGELOG”, „jaki będzie następny numer wersji”, „automatyzacja wydania”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# just i git-cliff — zadania i dziennik zmian

## 1. Kiedy które

| Potrzeba | Narzędzie | Alternatywa |
|---|---|---|
| Krótkie, nazwane polecenia projektu (test, lint, build, wydanie), czytelne dla ludzi i agentów | **just** | `make` (gdy potrzebne śledzenie plików i budowa przyrostowa), `mise run` (gdy projekt i tak ma `mise.toml`), skrypty `package.json` |
| CHANGELOG i numer wersji z historii commitów | **git-cliff** | ręczny CHANGELOG; `goreleaser` ma własny changelog dla wydań Go |
| Sprawdzanie formatu commitów | `commitlint` (skill) | — git-cliff jest odbiorcą, nie strażnikiem |

Wersje (02.10.2026): `just 1.45.0`, `git-cliff 2.14.2`.

## 2. just — zadania projektu

### 2.1 Wzorcowy justfile (sprawdzony 02.10.2026)

```just
set shell := ["bash", "-euo", "pipefail", "-c"]   # błąd w dowolnej linii przerywa zadanie
set dotenv-load                                    # zmienne z .env (sekrety poza repozytorium)

wersja := `git describe --tags --always`

# lista zadań
default:
    @just --list

# testy (argumenty przekazywane dalej)
test *args:
    echo "testy {{args}}"

# dziennik zmian dla następnego wydania
changelog:
    git-cliff --bump -o CHANGELOG.md

# wydanie: najpierw testy i changelog
wydanie: test changelog
    echo "wydanie {{wersja}}"
```

Wyniki:

- `just --list` — zadania z komentarzami nad nimi jako opisami: to dokumentacja projektu dla
  człowieka i agenta; każdemu zadaniu daj komentarz.
- `just wydanie` — zależności wykonują się najpierw (`test`, `changelog`), potem zadanie.
- `just test -k szybkie` — `*args` przekazuje dowolne argumenty (`testy -k szybkie`).
- Zadanie z błędną linią: `error: Recipe 'zepsute' failed on line 24 with exit code 1`, kod 1 —
  kolejne linie się nie wykonują.
- `just --dry-run wydanie` — pokazuje polecenia bez uruchamiania (zmienne z odwrotnymi apostrofami
  wypisuje nierozwinięte).

### 2.2 Zasady dobrego justfile

- Każda linia przepisu to osobna powłoka (zmiana katalogu nie przechodzi do następnej linii); dla
  wieloliniowej logiki użyj przepisu z shebangiem (`#!/usr/bin/env bash` w pierwszej linii) albo
  skryptu w `scripts/`.
- `set shell := ["bash", "-euo", "pipefail", "-c"]` — bez tego błąd w potoku przechodzi niezauważony.
- Zadania krótkie, nazwy czasownikowe; złożone procesy jako zależności (`wydanie: test changelog`).
- Narzędzia z PATH serwera, bez ścieżek bezwzględnych; wersje narzędzi projektu — `mise` (skill).
- Sekrety tylko przez `.env` (w `.gitignore`) albo zmienne środowiska; nigdy w justfile.
- Zadania niszczące oznacz `[confirm]` — bez potwierdzenia: „Recipe `usun` was not confirmed”, kod 1
  (sprawdzone); dla agenta to sygnał, że zadanie wymaga zgody właściciela.

## 3. git-cliff — dziennik zmian z historii

### 3.1 Przepis (sprawdzone 02.10.2026)

Repozytorium: `v0.1.0`, potem `chore: porządki`, `zmiana bez konwencji`, `feat(api)!: nowy format
odpowiedzi`, `docs: README`.

```bash
git-cliff --init                       # cliff.toml (conventional_commits = true, filter_unconventional = true)
git-cliff --unreleased                 # sekcje: Features, Documentation, Miscellaneous Tasks
git-cliff --bumped-version             # v1.0.0  ← breaking change w 0.x podniósł wersję główną
printf '\n[bump]\nbreaking_always_bump_major = false\n' >> cliff.toml
git-cliff --bumped-version             # v0.2.0  ← zgodnie z semver dla 0.x
git-cliff --bump -o CHANGELOG.md       # zapis z nadanym numerem
```

Ostrzeżenie „1 commit(s) were skipped due to parse error(s)” — commit `zmiana bez konwencji`
po cichu **znika z dziennika** (`filter_unconventional = true`). `-vv` pokazuje, które.

### 3.2 Co decyduje o jakości dziennika

- **Commity w konwencji** (`feat:`, `fix:`, `docs:`, `!` lub `BREAKING CHANGE:` dla zmian
  łamiących) — egzekwuj `commitlint` w haku `commit-msg`; inaczej część zmian nie trafi do CHANGELOG.
- **Opisy commitów pisane dla użytkownika** („Eksport faktur do PDF”), nie „poprawki” — git-cliff
  tylko przenosi tekst.
- **Wersje 0.x:** `breaking_always_bump_major = false` (zmiana łamiąca → minor), dopóki projekt nie
  ogłosi stabilnego API.
- **Szablon** (`[changelog] body` w Tera) — po polsku nagłówki grup (`commit_parsers` z `group =
  "Nowe funkcje"`), linki do commitów/PR, pomijanie `chore` w dzienniku dla klienta (`skip = true`).
- `tag_pattern` — gdy repozytorium ma tagi różnych komponentów (`api-v1.2.0`).
- CHANGELOG generuj **przy wydaniu** (zadanie `just changelog`), nie ręcznie edytuj wygenerowanych
  sekcji — poprawki wprowadzaj w szablonie albo komunikatach (`git-cliff` obsługuje też `commit_preprocessors`).

## 4. Przepis: wydanie jednym poleceniem

```just
# wydanie: wersja z historii, changelog, tag
wydanie:
    #!/usr/bin/env bash
    set -euo pipefail
    test -z "$(git status --porcelain)" || { echo "brudne drzewo"; exit 1; }
    just test
    v=$(git-cliff --bumped-version)
    git-cliff --bump -o CHANGELOG.md
    git add CHANGELOG.md && git commit -m "chore(release): $v"
    git tag "$v"
    echo "gotowe: $v (push tylko na zlecenie)"
```

Sprawdzone 02.10.2026: przy niezatwierdzonych zmianach zadanie kończy się kodem 1 („brudne drzewo”); po
commicie tworzy `CHANGELOG.md`, commit `chore(release): v0.2.0` i tag `v0.2.0`. Wypchnięcie tagu i
publikacja wydania (`gh release create`, goreleaser) — wyłącznie na zlecenie.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zmiana nie trafiła do CHANGELOG | commit spoza konwencji (`skipped due to parse error`) | `commitlint`, ewentualnie `filter_unconventional = false` |
| `--bumped-version` daje 1.0.0 w projekcie 0.x | domyślne podbijanie major przy breaking | `[bump] breaking_always_bump_major = false` |
| justfile „przechodzi” mimo błędu w potoku | domyślna powłoka `sh -c` bez pipefail | `set shell := ["bash", "-euo", "pipefail", "-c"]` |
| `cd` w jednej linii nie działa w następnej | każda linia to osobna powłoka | shebang w przepisie albo `cd x && …` |
| zadanie nie widzi zmiennych z `.env` | brak `set dotenv-load` | dodaj ustawienie |
| `just` bez argumentu robi coś niebezpiecznego | pierwsze zadanie jest domyślne | pierwsze zadanie: `@just --list` |

## 6. Łączenie z innymi programami

- `commitlint`, `lefthook` — konwencja commitów i haki.
- `mise` — wersje narzędzi i alternatywny uruchamiacz zadań.
- `make` — gdy potrzebna budowa przyrostowa plików.
- `goreleaser`, `cargo-pakowanie`, `gh` — dalsze kroki wydania.
- `bramka` — szybkie testy w zadaniu `just test`.
