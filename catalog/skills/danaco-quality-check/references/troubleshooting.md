---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/troubleshooting.md
temat: "Objaw, przyczyna, naprawa: komunikaty kontroli, kody wyjścia, nieoczekiwane wyniki w Pythonie, JS/TS, Go i Ruście"
---

# Diagnoza

Kiedy czytać ten plik: gdy kontrola kończy się kodem 2, pokazuje `uruchomione 0`, zgłasza błąd, którego nie powoduje twój
kod, albo wynik wygląda zbyt dobrze lub zbyt źle. Najpierw ustal, czy narzędzie działa, na projekcie próbnym
(`scripts/sample-project.sh p good`, potem `cd p && danaco-quality-check --quality` ma dać `WYNIK: OK`); dopiero potem wnioskuj o
swoim projekcie.

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | wszystko przeszło |
| 1 | test, lint, typy albo próg jakości (powody w ostatnim wierszu `WYNIK`) |
| 2 | błąd użycia: zła opcja, zła rewizja `--base`, błąd `.quality-check.toml`, nierozpoznany projekt |

## Objawy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `uruchomione 0` przy zmianie, o której wiesz | czyste drzewo po commicie; zmiana w pliku danych lub szablonie, którego mapa importów nie widzi; zły katalog | `--base "$BAZA"`; `--no-cache`; `--full`; sprawdź katalog (`danaco-quality-check KATALOG`) |
| `pominięte (niedotknięte) N` bardzo duże, a zmiana szeroka | import dynamiczny lub plik danych | `--full` i porównaj liczby |
| `danaco-quality-check: nie rozpoznano typu projektu` (kod 2) | brak `pyproject.toml`, `package.json`, `go.mod`, `Cargo.toml` w katalogu | uruchom w korzeniu projektu albo podaj `--language` |
| `danaco-quality-check: .quality-check.toml: nieznany klucz [quality] mutation_score_mni` (kod 2) | literówka w konfiguracji | nazwy kluczy z `configuration.md` |
| `danaco-quality-check: git: nieznana rewizja odniesienia` (kod 2) | zła rewizja `--base`, płytki klon, brak `origin/main` | `git fetch --unshallow`, poprawna rewizja |
| `próba zerowa (kod bez mutacji) nie przechodzi`; w logu `file or directory not found` | pytest wziął konfigurację z katalogu nadrzędnego | dodaj `[tool.pytest.ini_options]` do `pyproject.toml` projektu |
| `BLAD ruff` na poprawnym kodzie, kod `I001` | ruff ocenia kolejność importów | `ruff check --fix <plik>`, uruchom ponownie |
| `BLAD tsc`, `TS2307: Cannot find module 'vitest'` | projekt bez `node_modules/vitest` | dowiązanie do instalacji globalnej, `languages.md` |
| JS/TS: `vitest: 0 testów (related)`, pokrycie 0%, mutacje 0/N po `--quality`, w logu „mixed versions” | brak `@vitest/coverage-v8` obok globalnego vitest albo inna wersja | usterka środowiska, nie testów: `languages.md`; zgłoś właścicielowi serwera |
| `pokrycie zmian: 0.0%` dla pliku, który ma testy | żaden test nie ładuje pliku (zła ścieżka importu, test w innym pakiecie) | popraw import w teście; sprawdź `uruchomione` |
| wynik mutacji zmienia się między przebiegami | test niestabilny (czas, losowość, kolejność); limity czasu liczone jako zabite | wstrzyknij zegar i ziarno, usuń `sleep` |
| przebieg trwa minutami | tysiące mutantów (cała zmiana) lub wolne testy | podziel pracę na kawałki; `[quality] mutants_max`; w trakcie pracy tylko tryb szybki |
| `PRZEŻYŁ`, mimo że test wygląda na dobry | test nie dotyka tej gałęzi albo asercja sprawdza coś innego | `effective-tests.md`: z mutanta do przypadku |
| mutanty w linii znikają bez testu | linia ma znacznik `quality-check: no-mutation`, który wycisza całą linię | usuń znacznik lub rozdziel linię: `equivalent-mutants.md` |
| `__pycache__`, `.hypothesis`, `target/` w projekcie | narzędzie runione ręcznie | uruchamiaj przez kontrolę; dopisz do `.gitignore` |
| w CI inny wynik niż lokalnie | CI uruchamia `--full`, lokalnie tryb szybki; płytki klon | `--full` lokalnie; `fetch-depth: 0` |
| Rust: pierwszy przebieg wolny | kompilacja zależności w pamięci kontroli | kolejne przebiegi korzystają z pamięci (`target` poza projektem) |
| Go: próba pobrania nowszego narzędzia przy starcie | `go.mod` wymaga nowszego Go niż zainstalowane | zgodna wersja w `go.mod`; `GOTOOLCHAIN=local` jak w przepisach paczki `ast-grep` |
| `danaco-quality-check --watch` nie kończy się | to pętla watchexec | uruchamiaj w tle z `timeout` albo wołaj zwykłe `danaco-quality-check` po każdej edycji |

## Czyszczenie pamięci projektu

```
grep -l "$(pwd)" "$XDG_CACHE_HOME"/quality-check/*/project.txt
rm -r "$XDG_CACHE_HOME/quality-check/<hash>"
```

Pamięć kontroli leży poza projektem, w `$XDG_CACHE_HOME/quality-check/<hash ścieżki>`. W sesji bez zmiennych serwera wczytaj
`. /etc/profile.d/51-danaco-cache.sh` przed `danaco-quality-check`.

## Zanim obwinisz narzędzie

1. Czy `danaco-quality-check --help | head -1` mówi `danaco-quality-check 2.0`?
2. Czy projekt próbny daje `WYNIK: OK` dla wariantu `good` i `WYNIK: BLAD` dla `weak`? Tak: narzędzie działa.
3. Czy test, który wydaje się dobry, ma asercję na konkretną wartość z wymagań? Wynik `PRZEŻYŁ` zwykle ma rację.
4. Czy wynik jest wynikiem *twojej* zmiany (`zmienione pliki`, `uruchomione`)? Wynik z pamięci dotyczy poprzedniej wersji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/troubleshooting.md`
