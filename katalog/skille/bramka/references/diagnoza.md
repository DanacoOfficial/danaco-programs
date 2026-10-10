---
skill: bramka
danaco-id: danaco-id-0643
program: bramka
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: komunikaty bramki, kody wyjścia, nieoczekiwane wyniki w Pythonie, JS/TS, Go i Ruście"
---

# Diagnoza

Kiedy czytać ten plik: gdy bramka kończy się kodem 2, pokazuje `uruchomione 0`, zgłasza błąd, którego nie powoduje twój
kod, albo wynik wygląda zbyt dobrze lub zbyt źle. Najpierw ustal, czy narzędzie działa, na projekcie próbnym
(`scripts/projekt-probny.sh p dobry`, potem `cd p && bramka --jakosc` ma dać `WYNIK: OK`); dopiero potem wnioskuj o
swoim projekcie.

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | wszystko przeszło |
| 1 | test, lint, typy albo próg jakości (powody w ostatnim wierszu `WYNIK`) |
| 2 | błąd użycia: zła opcja, zła rewizja `--od`, błąd `.bramka.toml`, nierozpoznany projekt |

## Objawy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `uruchomione 0` przy zmianie, o której wiesz | czyste drzewo po commicie; zmiana w pliku danych lub szablonie, którego mapa importów nie widzi; zły katalog | `--od "$BAZA"`; `--bez-cache`; `--pelna`; sprawdź katalog (`bramka KATALOG`) |
| `pominięte (niedotknięte) N` bardzo duże, a zmiana szeroka | import dynamiczny lub plik danych | `--pelna` i porównaj liczby |
| `bramka: nie rozpoznano typu projektu` (kod 2) | brak `pyproject.toml`, `package.json`, `go.mod`, `Cargo.toml` w katalogu | uruchom w korzeniu projektu albo podaj `--jezyk` |
| `bramka: .bramka.toml: nieznany klucz [jakosc] mutacje_mni` (kod 2) | literówka w konfiguracji | nazwy kluczy z `konfiguracja.md` |
| `bramka: git: nieznana rewizja odniesienia` (kod 2) | zła rewizja `--od`, płytki klon, brak `origin/main` | `git fetch --unshallow`, poprawna rewizja |
| `próba zerowa (kod bez mutacji) nie przechodzi`; w logu `file or directory not found` | pytest wziął konfigurację z katalogu nadrzędnego | dodaj `[tool.pytest.ini_options]` do `pyproject.toml` projektu |
| `BLAD ruff` na poprawnym kodzie, kod `I001` | ruff ocenia kolejność importów | `ruff check --fix <plik>`, uruchom ponownie |
| `BLAD tsc`, `TS2307: Cannot find module 'vitest'` | projekt bez `node_modules/vitest` | dowiązanie do instalacji globalnej, `jezyki.md` |
| JS/TS: `vitest: 0 testów (related)`, pokrycie 0%, mutacje 0/N po `--jakosc`, w logu „mixed versions” | brak `@vitest/coverage-v8` obok globalnego vitest albo inna wersja | usterka środowiska, nie testów: `jezyki.md`; zgłoś właścicielowi serwera |
| `pokrycie zmian: 0.0%` dla pliku, który ma testy | żaden test nie ładuje pliku (zła ścieżka importu, test w innym pakiecie) | popraw import w teście; sprawdź `uruchomione` |
| wynik mutacji zmienia się między przebiegami | test niestabilny (czas, losowość, kolejność); limity czasu liczone jako zabite | wstrzyknij zegar i ziarno, usuń `sleep` |
| przebieg trwa minutami | tysiące mutantów (cała zmiana) lub wolne testy | podziel pracę na kawałki; `[jakosc] mutacje_max`; w trakcie pracy tylko tryb szybki |
| `PRZEŻYŁ`, mimo że test wygląda na dobry | test nie dotyka tej gałęzi albo asercja sprawdza coś innego | `testy-ktore-lapia-bledy.md`: z mutanta do przypadku |
| mutanty w linii znikają bez testu | linia ma znacznik `bramka: bez-mutacji`, który wycisza całą linię | usuń znacznik lub rozdziel linię: `mutanty-rownowazne.md` |
| `__pycache__`, `.hypothesis`, `target/` w projekcie | narzędzie uruchomione ręcznie | uruchamiaj przez bramkę; dopisz do `.gitignore` |
| w CI inny wynik niż lokalnie | CI uruchamia `--pelna`, lokalnie tryb szybki; płytki klon | `--pelna` lokalnie; `fetch-depth: 0` |
| Rust: pierwszy przebieg wolny | kompilacja zależności w pamięci bramki | kolejne przebiegi korzystają z pamięci (`target` poza projektem) |
| Go: próba pobrania nowszego narzędzia przy starcie | `go.mod` wymaga nowszego Go niż zainstalowane | zgodna wersja w `go.mod`; `GOTOOLCHAIN=local` jak w przepisach paczki `ast-grep` |
| `bramka --czuwaj` nie kończy się | to pętla watchexec | uruchamiaj w tle z `timeout` albo wołaj zwykłe `bramka` po każdej edycji |

## Czyszczenie pamięci projektu

```
grep -l "$(pwd)" "$XDG_CACHE_HOME"/bramka/*/projekt.txt
rm -r "$XDG_CACHE_HOME/bramka/<hash>"
```

Pamięć bramki leży poza projektem, w `$XDG_CACHE_HOME/bramka/<hash ścieżki>`. W sesji bez zmiennych serwera wczytaj
`. /etc/profile.d/51-danaco-cache.sh` przed `bramka`.

## Zanim obwinisz narzędzie

1. Czy `bramka --help | head -1` mówi `bramka 2.0`?
2. Czy projekt próbny daje `WYNIK: OK` dla wariantu `dobry` i `WYNIK: BLAD` dla `slaby`? Tak: narzędzie działa.
3. Czy test, który wydaje się dobry, ma asercję na konkretną wartość z wymagań? Wynik `PRZEŻYŁ` zwykle ma rację.
4. Czy wynik jest wynikiem *twojej* zmiany (`zmienione pliki`, `uruchomione`)? Wynik z pamięci dotyczy poprzedniej wersji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bramka` · danaco-id-0643 · plik `references/diagnoza.md`
