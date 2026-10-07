# python-jakosc — integracja z CI, dialekty SQL, dobór progów

## Kolejność narzędzi w jednym pipeline jakości

Dla nowego projektu Pythona klienta, praktyczna kolejność bramek (od najszybszej/najtańszej do
najwolniejszej), oparta o czasy zmierzone w SKILL.md:

1. **`vulture`** (ułamek sekundy, SKILL.md 4.2) — najszybszy, zero konfiguracji poza progiem
   pewności.
2. **`sqlfluff lint`** (jeśli projekt ma pliki `.sql`, SKILL.md 4.4) — podobnie szybki, statyczna
   analiza tekstu.
3. **`lizard`** (SKILL.md 4.6/4.7) — szybki, jeden przebieg po plikach źródłowych.
4. **`lint-imports`** (SKILL.md 4.11/4.12) — szybki, ale wymaga wcześniej poprawnie napisanego
   `.importlinter` (sekcja 5 głównego pliku, dwie potwierdzone pułapki składni).
5. **`diff-cover`** (SKILL.md 4.15/4.16) — wymaga WCZEŚNIEJ uruchomionych testów z pokryciem
   (`coverage run`), więc naturalnie PO właściwym zestawie testów jednostkowych projektu.
6. **`mutmut`** (SKILL.md 4.13, `41,57 mutacji/s` na jednej funkcji) — najwolniejszy z narzędzi
   statycznych, bo faktycznie URUCHAMIA cały zestaw testów RAZY liczba mutantów; dla dużego
   projektu klienta uruchamiaj rzadziej (nocny pipeline) niż przy każdym pull requeście.
7. **`schemathesis`** (SKILL.md 4.17/4.18) — wymaga DZIAŁAJĄCEJ instancji API, więc naturalnie
   ostatni krok, po wdrożeniu na środowisko testowe/staging.

## Dialekty SQL obsługiwane przez `sqlfluff` — dobór właściwego

Potwierdzony w tej sesji dialekt `postgres` (SKILL.md 4.4/4.5) to jeden z KILKUNASTU dostępnych:
`ansi` (domyślny, standard SQL bez rozszerzeń konkretnej bazy), `postgres`, `mysql`, `sqlite`,
`bigquery`, `snowflake`, `redshift`, `tsql` (SQL Server), `clickhouse` i inne. **Wybór NIEWŁAŚCIWEGO
dialektu daje MYLĄCE wyniki** — składnia poprawna w jednym dialekcie (np. `LIMIT`/`OFFSET` w
PostgreSQL) może być zgłoszona jako błąd w dialekcie, który jej nie zna (np. starszy `tsql` używający
`TOP N` zamiast `LIMIT`) — zawsze jawne `--dialect NAZWA` dopasowane do RZECZYWISTEJ bazy danych
docelowej projektu klienta, nigdy poleganie na domyślnym `ansi` dla realnego, specyficznego kodu SQL.

## Struktura pliku `.sqlfluff` (konfiguracja trwała zamiast flagi za każdym razem)

```ini
[sqlfluff]
dialect = postgres
max_line_length = 100

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = upper
```

Zamiast podawać `--dialect postgres` przy KAŻDYM wywołaniu (jak w przepisach głównego pliku, dla
przejrzystości pojedynczego przykładu), plik `.sqlfluff` w katalogu głównym projektu klienta ustawia
te same opcje TRWALE — istotne dla spójności między różnymi członkami zespołu i między lokalnym
uruchomieniem a pipeline CI, gdzie łatwo zapomnieć dodać flagę ręcznie.

## Konfiguracja `mutmut` — nowy format zamiast przestarzałego

Przepis 4.13 głównego pliku zadziałał z PRZESTARZAŁYMI kluczami (`paths_to_mutate`/`tests_dir`) tylko
dzięki kompatybilności wstecznej — dla NOWEGO projektu klienta właściwy, aktualny format to:

```ini
[tool.mutmut]
paths_to_mutate = ["src/"]
```
w `pyproject.toml`, ALBO (zgodnie z ostrzeżeniem zaobserwowanym w tej sesji) `source_paths` zamiast
`paths_to_mutate` i konfiguracja lokalizacji testów przez argumenty przekazywane do pytest, nie
osobny klucz `tests_dir`. Sprawdź `mutmut run --help` na konkretnej, zainstalowanej wersji przed
pisaniem konfiguracji dla nowego projektu — narzędzie jest w trakcie migracji formatu konfiguracji
między wersjami, dokładnie widoczne w ostrzeżeniach z przepisu 4.13.

## `lizard` — progi warte ustawienia jawnie dla projektu klienta

Domyślne progi potwierdzone w tej sesji (`cyclomatic_complexity > 15`, `length > 1000`, `parameter_
count > 100`) są celowo WYSOKIE (permisywne) jako wartości ogólne narzędzia — dla KONKRETNEGO
zespołu/standardu kodowania klienta warto zawęzić przez `--CCN 10 --length 200 --arguments 5` (progi
przykładowe, nie testowane osobno w tej sesji, ale udokumentowana, standardowa składnia flag) — im
niższy próg, tym więcej funkcji zostanie zgłoszonych jako "zbyt złożone", warto wprowadzać stopniowo
na istniejącym kodzie (najpierw zmierzyć STAN OBECNY, potem ustalić realistyczny, nieco niższy próg
jako cel, zamiast od razu narzucać restrykcyjną wartość podręcznikową).

## Czego `python-jakosc` NIE zawiera — granice paczki

Potwierdzona w tej sesji nieobecność frameworków webowych (Flask/FastAPI/Bottle, sekcja 2 głównego
pliku) to ŚWIADOMA granica tego środowiska: `python-jakosc` jest środowiskiem ANALIZY kodu, nie
środowiskiem URUCHOMIENIOWYM aplikacji klienta. Dla faktycznego testowania API klienta (nie
minimalnego serwera zbudowanego na potrzeby demonstracji `schemathesis` jak w tej sesji), właściwe
podejście to wskazanie `schemathesis`/`hurl` na PRAWDZIWĄ, już wdrożoną instancję API klienta
(uruchomioną przez jej WŁASNE środowisko, np. paczkę `python-web` dla aplikacji Django) — nie próba
uruchomienia kodu aplikacji klienta wewnątrz środowiska `python-jakosc`.
