---
name: git-cliff
description: "Generuje dziennik zmian (CHANGELOG.md) i następny numer wersji z historii git według Conventional Commits: grupy Features, Bug Fixes i inne, zmiany łamiące, sekcja niewydanych zmian (--unreleased), dopisywanie do istniejącego pliku (--prepend), wyliczenie wersji (--bumped-version, --bump), reguły dla wersji 0.x, własny szablon i grupy po polsku w cliff.toml, wynik JSON (--context). Używaj zawsze, gdy pada „wygeneruj CHANGELOG”, „notatki wydania z commitów”, „jaki będzie następny numer wersji”, „przygotuj wydanie”, także w zadaniu wydania just. Publikację wydania z plikami robi gh release albo goreleaser, egzekwowanie konwencji commitów commitlint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/git-cliff), offline dla lokalnego repozytorium; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0713
  program: git-cliff
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.14.2"
---

# git-cliff

Czyta commity od ostatniego tagu (albo całą historię), rozbiera ich komunikaty według Conventional
Commits (`typ(zakres)!: opis`), przypisuje do grup i renderuje szablon Tera z `cliff.toml` (bez pliku
— wbudowany szablon). Tylko przenosi tekst commitów: jakość dziennika zależy od jakości komunikatów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | git-cliff 2.14.2 |
| szablon domyślny | wbudowany; `git-cliff --init` zapisuje `cliff.toml` do edycji |
| commity spoza konwencji | pomijane z ostrzeżeniem „commit(s) were skipped due to parse error(s)” |
| zapis | `-o PLIK` nadpisuje, `--prepend PLIK` dopisuje na początek |

Kiedy co innego: publikacja wydania na GitHubie z plikami — `gh release create`, `goreleaser`;
egzekwowanie konwencji w haku `commit-msg` — `commitlint`; proces wydania jako jedno zadanie —
`just` (zadanie wywołujące git-cliff).

## Przepisy

Repozytorium z tagiem `v0.1.0` i czterema commitami (w tym jednym spoza konwencji i jedną zmianą
łamiącą) tworzy `scripts/repo-konwencja.sh`.

### Niewydane zmiany i commity pominięte

```bash przepis
bash "$SKILL_DIR/scripts/repo-konwencja.sh" repo >/dev/null && cd repo
git-cliff --unreleased > niewydane.md 2> ostrzezenia.log
grep -E '^- ' niewydane.md
grep -c 'zmiana bez konwencji' niewydane.md || true
grep -o 'skipped due to parse error' ostrzezenia.log | head -1
# oczekiwane: - *(api)* [**breaking**] Nowy format odpowiedzi
# oczekiwane: - Poprawka zaokrąglenia
# oczekiwane: - Porządki
# oczekiwane: 0
# oczekiwane: skipped due to parse error
```

Wbudowany szablon pisze opis wielką literą, dodaje zakres `*(api)*` i znacznik zmiany łamiącej,
a nagłówki grup (Features, Bug Fixes, Miscellaneous Tasks) zawierają emoji — dziennik dla klienta
rób własnym szablonem z `--init`. Commit „zmiana bez konwencji” po cichu znika z dziennika. Przed wydaniem przejrzyj ostrzeżenia
(`-v` pokazuje, które commity pominięto) i egzekwuj konwencję w haku `commit-msg`.

### Następny numer wersji i wersje 0.x

```bash przepis
bash "$SKILL_DIR/scripts/repo-konwencja.sh" repo >/dev/null && cd repo
git-cliff --bumped-version 2>/dev/null
git-cliff --init >/dev/null 2>&1
printf '\n[bump]\nbreaking_always_bump_major = false\n' >> cliff.toml
git-cliff --bumped-version 2>/dev/null
# oczekiwane: v1.0.0
# oczekiwane: v0.2.0
```

Domyślnie zmiana łamiąca w wersji 0.x podnosi numer główny (v1.0.0). `breaking_always_bump_major =
false` daje zachowanie zgodne z semver dla 0.x (zmiana łamiąca → minor), dopóki projekt nie ogłosi
stabilnego API.

### Zapis CHANGELOG i dopisanie nowej wersji

```bash przepis
bash "$SKILL_DIR/scripts/repo-konwencja.sh" repo >/dev/null && cd repo
git-cliff --bump -o CHANGELOG.md 2>/dev/null
grep -m1 -o '## \[1.0.0\]' CHANGELOG.md
git -c user.name=A -c user.email=a@example.com tag v1.0.0
echo x >> plik.txt && git -c user.name=A -c user.email=a@example.com commit -qam "feat: eksport do PDF"
git-cliff --unreleased --bump --prepend CHANGELOG.md 2>/dev/null
grep -o '^## \[[0-9.]*\]' CHANGELOG.md
# oczekiwane: ## [1.0.0]
# oczekiwane: ## [1.1.0]
# oczekiwane: ## [0.1.0]
```

`-o` zapisuje całą historię (tu sekcje 1.0.0 i 0.1.0) i nadpisuje plik; `--unreleased --prepend` dopisuje tylko nową sekcję na początku — ręcznie
poprawione starsze sekcje zostają nietknięte.

## Jakość dziennika

- Grupy po polsku i pomijanie porządków w dzienniku dla klienta: `commit_parsers` w `cliff.toml`
  (`{ message = "^feat", group = "Nowe funkcje" }`, `{ message = "^chore", skip = true }`).
- Komunikaty pisane dla użytkownika („Eksport faktur do PDF”), nie „poprawki”.
- `tag_pattern` w `cliff.toml`, gdy repozytorium ma tagi kilku komponentów (`api-v1.2.0`).
- `--context` wypisuje dane wydania jako JSON — wejście dla własnych narzędzi i notatek wydania.
- Tag i wypchnięcie wydania wykonuj tylko na zlecenie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zmiana nie trafiła do CHANGELOG | commit spoza konwencji | `commitlint`, `-v`, ewentualnie `filter_unconventional = false` |
| wersja 1.0.0 zamiast 0.x | zmiana łamiąca w 0.x | `[bump] breaking_always_bump_major = false` |
| zniknęły ręczne poprawki w CHANGELOG | `-o` nadpisał plik | `--unreleased --prepend` |
| puste notatki | brak commitów od ostatniego tagu albo tag z innym wzorcem | `git describe --tags`, `tag_pattern` |

## Pliki paczki

- `scripts/repo-konwencja.sh` — uruchom, gdy potrzebujesz repozytorium z tagiem i commitami w
  konwencji (oraz jednym spoza niej) do prób dziennika i numeracji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `git-cliff` · danaco-id-0713 · plik `SKILL.md`
