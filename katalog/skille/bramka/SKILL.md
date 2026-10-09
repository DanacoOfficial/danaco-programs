---
name: bramka
description: "Bramka jakości kodu v2 na serwerze Danaco — `bramka [katalog]` w trybie szybkim uruchamia w sekundach tylko testy dotknięte zmianą względem git (Python z mapą importów, pamięcią wyników zależną od hashy plików i pytest-xdist; JS/TS z vitest related, oxlint i tsc --incremental; Go z pakietami zależnymi z go list; Rust z cargo nextest -p), a `bramka --jakosc` obiektywnie sprawdza, czy testy wykrywają błędy w zmienionych liniach: pokrycie zmian, testy mutacyjne na wszystkich rdzeniach z listą przeżyłych mutantów (plik:linia + zmiana) oraz wykrywanie testów-wydmuszek (bez asercji, tautologie, mockowanie testowanej jednostki, dodane skip/xfail, hurtowe snapshoty). Stosuj po każdej zmianie kodu, przed commitem, przed scaleniem, zawsze gdy agent pisze lub poprawia testy, przy „puść testy”, „bramka”, „czy testy coś sprawdzają”, „testy trwają kilkanaście minut”, „mutation testing”, „pokrycie zmian”, „przeżyły mutant”, „wydmuszka”, „.bramka.toml”, a także przy wpinaniu bramki w lefthook, watchexec i CI."
---

# bramka v2 — testy dotknięte zmianą w sekundy i obiektywna ocena testów

`bramka` to polecenie `/danaco-nexus/danaco-programs/bin/bramka` (nakładka powłoki) i moduł Pythona
`/danaco-nexus/danaco-programs/kod/bramka/bramka/` z własnym środowiskiem `/danaco-nexus/danaco-programs/kod/bramka/srodowisko`
(pytest, pytest-xdist, hypothesis, coverage) oraz pakietem Node `/danaco-nexus/danaco-programs/kod/bramka/node`
(`@vitest/coverage-v8`). Wersja 2 rozwiązuje dwa problemy właściciela serwera:

1. **Bramki i testy trwały kilkanaście minut.** Tryb szybki (domyślny) uruchamia wyłącznie testy,
   na które zmiana w repozytorium mogła wpłynąć, a wyniki testów niezmienionych od ostatniego
   zielonego przebiegu bierze z pamięci podręcznej. Na projekcie z 1200 testami zmiana jednego
   modułu kosztuje około 1 s zamiast 14 s szeregowo.
2. **Testy pisane przez agenta nie sprawdzały tego, co powinny.** Tryb jakości (`--jakosc`) nie
   ufa temu, że test „przechodzi”. Wprowadza do zmienionych linii kodu drobne błędy (mutanty),
   uruchamia testy i sprawdza, czy choć jeden z nich upadnie. Przeżyły mutant to dowód, że testy
   nie wykryłyby takiego błędu — bramka wypisuje go jako konkretną linię i zmianę, np.
   `PRZEŻYŁ sklep/rabaty.py:48  test nie wykrył: zamiana >= na >`. Do tego mierzy pokrycie
   zmienionych linii i wykrywa testy-wydmuszki. Tego nie da się „zagadać” — liczy się tylko to,
   czy test faktycznie odróżnia poprawny kod od zepsutego.

Kod wyjścia: `0` — wszystko przeszło; `1` — nieudane testy, lint, typy albo niespełnione progi
jakości; `2` — błąd użycia (nieznana opcja, zła rewizja `--od`, błędny `.bramka.toml`, katalog
bez rozpoznanego projektu). Wywołanie z v1 (`bramka`, `bramka katalog`, `BRAMKA_PYTEST`,
`BRAMKA_MYPY=1`) działa bez zmian.

## Spis treści

1. Szybki start
2. Tryb szybki — jak bramka wybiera testy
3. Pamięć podręczna i czystość projektu
4. Tryb jakości — pokrycie zmian
5. Tryb jakości — testy mutacyjne
6. Jak czytać przeżyłe mutanty i pisać testy, które je zabijają
7. Wydmuszki — testy, które nic nie sprawdzają
8. Propozycje testów własności (hypothesis write)
9. Wynik tekstowy, `--json` i kody wyjścia
10. Konfiguracja projektu: `.bramka.toml`
11. Integracja: lefthook, watchexec, CI, praca agenta
12. Zmierzone czasy
13. Typowe błędy i diagnoza
14. Ograniczenia — czego bramka nie robi
15. Lista kontrolna przed oddaniem pracy

## 1. Szybki start

```bash
cd /sciezka/do/projektu
bramka                     # tryb szybki: testy dotknięte zmianą względem HEAD + lint zmienionych plików
bramka --jakosc            # + pokrycie zmian, mutacje zmienionych linii, wydmuszki
bramka --przed-scaleniem   # --jakosc względem merge-base z main/master (cała gałąź)
bramka --pelna             # wszystkie testy i lint całego projektu, bez pamięci wyników
bramka --od HEAD~3         # zmiany względem wskazanej rewizji
bramka --json              # wyłącznie JSON na stdout (dla agentów i CI)
bramka --czuwaj            # watchexec: tryb szybki po każdym zapisie pliku
bramka ../inny --jakosc    # wskazany katalog
bramka --help              # pomoc; bramka --wersja
```

Pozostałe opcje: `--bez-cache` (uruchom wszystko, co dotknięte zmianą, ignorując zapamiętane
wyniki), `--bez-mutacji` (w `--jakosc` pomiń mutacje — tylko pokrycie i wydmuszki),
`--propozycje` (hypothesis ghostwriter), `--jezyk python|js|go|rust` (można powtarzać),
`--mutacje-min P`, `--pokrycie-min P`, `--bez-jakosci` (wyłącza jakość włączoną w `.bramka.toml`).

Gdy sesja nie ma zmiennych serwera (sesje serwera aplikacji Claude dziedziczą tylko PATH),
wczytaj je: `. /etc/profile.d/51-danaco-cache.sh && bramka`. Nakładka i tak ustawia
`TMPDIR` i `XDG_CACHE_HOME` na katalogi konta, jeśli ich brak.

Przykładowe podsumowanie (projekt z 1200 testami, dodana funkcja i słaby test):

```
bramka 2.0 | /…/sklep | tryb szybki+jakosc | od HEAD | zmienione pliki 2 | 1.92 s
[python] testy: 1202 w projekcie | uruchomione 102 (3 plików) | z cache 0 | pominięte (niedotknięte) 1100 | 1.46 s
  OK    pytest: 102 testów, 0 nieudanych
  OK    ruff: zmienione pliki
  BLAD  pokrycie zmian: 75.0% (3/4 linii, próg 100.0%) - niepokryte: sklep/rabaty.py:50
  BLAD  mutacje zmian: 33.3% zabitych (3/9, próg 80.0%, 0.26 s, bramka-ast)
    PRZEŻYŁ sklep/rabaty.py:48  test nie wykrył: zamiana >= na > (2 testów przeszło)   | if kwota >= 100:
    PRZEŻYŁ sklep/rabaty.py:48  test nie wykrył: zamiana stałej 100 na 101 (2 testów przeszło)   | if kwota >= 100:
    PRZEŻYŁ sklep/rabaty.py:48  test nie wykrył: zamiana stałej 100 na 0 (2 testów przeszło)   | if kwota >= 100:
    PRZEŻYŁ sklep/rabaty.py:49  test nie wykrył: zamiana stałej 2 na 3 (2 testów przeszło)   | return round(kwota * 0.9, 2)
    PRZEŻYŁ sklep/rabaty.py:49  test nie wykrył: zamiana stałej 2 na 0 (2 testów przeszło)   | return round(kwota * 0.9, 2)
    PRZEŻYŁ sklep/rabaty.py:50  zwrot None zamiast `kwota` - ŻADEN test nie wykonuje tej linii   | return kwota
  WYDMUSZKA tests/test_rabat_progowy.py:4 test_rabat_progowy_dziala - test bez asercji - przechodzi niezależnie od wyniku kodu
WYNIK: BLAD (python:pokrycie, python:mutacje, python:wydmuszki)  [kod 1]
```

Logi narzędzi, które zawiodły (ostatnie linie pytest, ruff, tsc…), są drukowane **nad**
podsumowaniem, a samo podsumowanie jest zawsze ostatnim blokiem wyjścia — czytaj od końca.

## 2. Tryb szybki — jak bramka wybiera testy

Punktem odniesienia jest git: zbiór zmian to `git diff <od>` (zmiany zatwierdzone po `<od>`,
zmiany w indeksie i w drzewie roboczym) plus pliki nieśledzone
(`git ls-files --others --exclude-standard`), z pominięciem artefaktów narzędzi
(`__pycache__`, `*.pyc`, `.pytest_cache`, `node_modules/`, `target/`, `coverage/`).
Domyślne `<od>` to `HEAD`, czyli „to, co zmieniłem od ostatniego commita”. Założenie trybu
szybkiego: kod w `<od>` przeszedł bramkę (np. w CI albo przy poprzednim commicie). Dlatego
`bramka` na czystym drzewie nie uruchamia żadnego testu, a `--pelna` jest właściwym trybem dla
CI na gałęzi głównej. Nieistniejąca rewizja `--od` kończy się kodem `2` (nie „wszystko jest
nowe”). Katalog bez repozytorium git przełącza bramkę w tryb pełny.

### Python

1. **Mapa importów.** Bramka parsuje (AST) każdy plik `*.py` projektu z `git ls-files`
   i zbiera importy: `import a.b`, `from a import b`, importy względne, a także
   `importlib.import_module("stała")`. Nazwy modułów są rozwiązywane względem korzeni
   `.`, `src/` i `lib/` (lub `[python] zrodla`) oraz katalogu samego pliku (tryb `rootdir`
   pytest). Import `a.b.c` dołącza też `a/__init__.py` i `a/b/__init__.py`. Wynik parsowania
   jest pamiętany per hash pliku, więc na dużym repozytorium kolejne przebiegi nie parsują
   niczego od nowa.
2. **Domknięcie zależności testu.** Dla każdego pliku testów (`test_*.py`, `*_test.py`)
   bramka liczy przechodnie domknięcie importów plus wszystkie `conftest.py` z katalogu testu
   i katalogów nadrzędnych (z ich własnymi zależnościami).
3. **Dotknięte zmianą.** Plik testów jest wybrany, gdy jego domknięcie zawiera którykolwiek
   zmieniony plik. Zmiana `pyproject.toml`, `setup.cfg`, `pytest.ini`, `tox.ini` lub `setup.py`
   wybiera wszystkie testy.
4. **Pamięć wyników.** Klucz pliku testów to hash z: zawartości wszystkich plików
   domknięcia, plików konfiguracji, wersji Pythona i dodatkowych argumentów pytest. Plik testów,
   którego wszystkie testy przeszły, jest zapamiętywany; przy następnym przebiegu z tym samym
   kluczem nie jest uruchamiany (kolumna „z cache”). Każda zmiana któregokolwiek pliku
   w domknięciu zmienia klucz, więc wynik nigdy nie jest nieaktualny. Nieudane pliki nie są
   zapamiętywane.
5. **Równoległość.** Bramka szacuje czas szeregowy z zapamiętanych czasów testów (dla
   nowych plików: 20 ms na test). Poniżej `xdist_od_s` (domyślnie 2 s) uruchamia pytest
   w jednym procesie (`-n 0` — start 32 procesów kosztuje więcej niż same testy). Powyżej —
   `-n K --dist loadgroup`, gdzie K rośnie z szacowanym czasem aż do liczby rdzeni (32).
   `--dist loadgroup` respektuje `@pytest.mark.xdist_group("nazwa")` dla testów, które muszą
   iść w jednym procesie (wspólna baza, port).
6. **Lint.** `ruff check --no-cache` tylko na zmienionych plikach `.py` (w `--pelna` na
   całym projekcie), równolegle z testami. `mypy` przy `BRAMKA_MYPY=1` albo
   `[python] mypy = true`.

Interpreter: `[python] interpreter` z `.bramka.toml`, potem `BRAMKA_PYTHON`, potem
`.venv/bin/python`, `venv/bin/python`, `.env/bin/python` projektu, a na końcu środowisko
bramki. Wtyczka bramki (`kod/bramka/wtyczka/bramka_pytest.py`) korzysta wyłącznie z biblioteki
standardowej, więc działa w dowolnym venv projektu, który ma pytest.

Czego mapa importów nie widzi: importów dynamicznych z nazwą wyliczaną w czasie wykonania,
wtyczek ładowanych przez `entry_points`, plików danych czytanych przez testy (JSON, CSV,
szablony). Jeśli testy zależą od plików danych, zmiana takiego pliku nie wybierze testów —
użyj `--pelna` albo `--bez-cache` po zmianie danych, a w CI zawsze `--pelna`.

### JavaScript / TypeScript

- Testy: `vitest related --run <zmienione pliki>` — vitest sam wyznacza testy zależne
  z grafu modułów vite. `--pelna` uruchamia `vitest run`. Uruchamiany jest `vitest` z
  `node_modules/.bin` projektu, a gdy go brak — globalny. Gałąź testów działa, gdy
  `package.json` ma `vitest` w zależnościach.
- Bramka podaje vitestowi własną konfigurację `vitest.bramka.mjs` z pamięci podręcznej:
  importuje konfigurację projektu (`vitest.config.*`, `vite.config.*`), przestawia `cacheDir`
  poza projekt i dokłada wtyczkę podmieniającą mutanta (tryb jakości). Projekt nie jest
  modyfikowany.
- Lint: `oxlint` na zmienionych plikach (zapasowo `biome lint`).
- Typy: `tsc --noEmit --incremental --tsBuildInfoFile <cache>/js/tsbuildinfo`, gdy jest
  `tsconfig.json` (tsc sprawdza cały projekt, ale przyrostowo — drugi przebieg to ułamek czasu).

### Go

- `go list -f '{{.ImportPath}} {{.Dir}} {{.Deps}} {{.TestImports}} {{.XTestImports}}' ./...`
  daje mapę pakietów. Zmieniony plik `.go` wskazuje pakiet; wybierane są ten pakiet i wszystkie
  pakiety, które od niego zależą (przechodnio przez `Deps`, bezpośrednio przez importy testów).
  Zmiana `go.mod`/`go.sum` wybiera wszystko.
- `go vet` i `go test -json` tylko na wybranych pakietach. Wynik testów pakietu bez zmian Go
  bierze z własnej pamięci (`GOCACHE`), co bramka raportuje jako „pakietów z cache Go”.

### Rust

- `cargo metadata --no-deps` daje pakiety obszaru roboczego i ich zależności. Zmieniony plik
  wskazuje pakiet (najgłębszy `Cargo.toml` nad nim); wybierane są ten pakiet i jego odbiorcy.
  `cargo nextest run --no-fail-fast -p …` (zapasowo `cargo test -q -p …`).
  `CARGO_TARGET_DIR` domyślnie w pamięci podręcznej bramki, chyba że już ustawiony.

### Tryb czuwania

`bramka --czuwaj [opcje]` uruchamia `watchexec -w <katalog> --restart --clear --debounce 200ms
-e py,ts,tsx,js,jsx,mjs,go,rs,toml,json -- bramka [opcje]`. Każdy zapis pliku to nowy przebieg
trybu szybkiego — dzięki pamięci wyników zwykle poniżej sekundy. Można łączyć z `--jakosc`,
ale mutacje przy każdym zapisie są zwykle zbędne; lepiej `--czuwaj` w trakcie pracy, a
`--jakosc` przed commitem.

## 3. Pamięć podręczna i czystość projektu

Zasada serwera: w projekcie jest tylko kod i konfiguracja. Jedynym plikiem bramki, jaki wolno
trzymać w projekcie, jest `.bramka.toml`. Wszystko inne trafia do
`$XDG_CACHE_HOME/bramka/<hash ścieżki projektu>/` (na serwerze
`/danaco-nexus/danaco-cache/konta/<konto>/xdg/bramka/…`); plik `projekt.txt` w tym katalogu mówi, którego
projektu dotyczy.

| Co | Gdzie | Uwagi |
|---|---|---|
| wyniki testów Python | `python/wyniki.json` | klucz = hash domknięcia zależności |
| mapa importów | `python/py_importy.json` | per hash pliku |
| kod bajtowy | `python/pycache` (`PYTHONPYCACHEPREFIX`) | nigdy `__pycache__` w projekcie |
| baza przykładów hypothesis | `python/hypothesis` (`HYPOTHESIS_STORAGE_DIRECTORY`) | nigdy `.hypothesis/` w projekcie |
| pytest | `-p no:cacheprovider` | brak `.pytest_cache` |
| ruff | `--no-cache` | brak `.ruff_cache` |
| mypy | `python/mypy` | brak `.mypy_cache` |
| vitest/vite | `js/vite` (`cacheDir`), `js/vitest.bramka.mjs` | brak `node_modules/.vite` od bramki |
| pokrycie JS | `js/pokrycie/coverage-final.json` | brak `coverage/` w projekcie |
| tsc | `js/tsbuildinfo` | |
| Go | `GOCACHE` z profilu serwera albo `gocache/` | profil pokrycia `go/cover.out` |
| Rust | `rust/target`, `rust/target-mutanty`, `rust/mutants` | |
| mutanty | `*/mutanty-XXXX/` | usuwane po przebiegu |

Mutanty nigdy nie są zapisywane do plików projektu: w Pythonie podmienia je hak importu
w pamięci procesu, w JS/TS wtyczka vite (`load`), w Go `go test -overlay`, a cargo-mutants
pracuje na własnej kopii drzewa. Awaria w trakcie przebiegu nie zostawi zmutowanego kodu.

Sprawdzenie czystości po przebiegu:

```bash
git status --porcelain --ignored   # nic poza Twoimi zmianami
```

Wyjątki, na które bramka nie ma wpływu: `Cargo.lock` tworzony przez samo cargo (normalny plik
projektu Rust) oraz `node_modules/` instalowany przez menedżer pakietów projektu.

Czyszczenie pamięci projektu: `rm -rf "$XDG_CACHE_HOME/bramka/<hash>"` (hash z
`grep -l "$(pwd)" $XDG_CACHE_HOME/bramka/*/projekt.txt`). Po czyszczeniu pierwszy przebieg
jest „zimny” (np. 4,2 s zamiast 2,5 s dla 1200 testów).

## 4. Tryb jakości — pokrycie zmian

W `--jakosc` testy dotknięte zmianą są uruchamiane z pomiarem pokrycia **per test** (tylko
dla zmienionych plików źródłowych, więc narzut jest mały):

- Python: wtyczka bramki używa `sys.monitoring` (Python ≥ 3.12; w starszych `sys.settrace`)
  i zapisuje, które linie wykonał który test. Linie wykonane podczas importu modułu (definicje,
  stałe) są przypisane do wszystkich testów importujących moduł.
- JS/TS: `vitest --coverage` z dostawcą v8 z pakietu bramki (`@vitest/coverage-v8`,
  podany jako `customProviderModule`), raport istanbul JSON w pamięci podręcznej.
- Go: `go test -coverprofile -coverpkg=<zmienione pakiety>`.
- Rust: brak pomiaru pokrycia w bramce (cargo-mutants i tak raportuje mutanty bez testów).

**Liczone są tylko zmienione linie wykonywalne** — początek instrukcji, która ma kod
(w Pythonie: przecięcie początków instrukcji z AST i linii z `co_lines()` skompilowanego kodu).
Puste linie, komentarze, docstringi, same nawiasy, `else:` nie wchodzą do mianownika. Wykluczone
są też bloki `if TYPE_CHECKING:`, `if __name__ == "__main__":` oraz instrukcje oznaczone
`# pragma: no cover`.

Próg domyślny: **100 %** — każda zmieniona linia kodu musi zostać wykonana przez co najmniej
jeden test. Niepokryte linie są wypisywane zwinięte w zakresy: `niepokryte: sklep/rabaty.py:50`,
`src/a.ts:12-15`. Pokrycie to warunek konieczny, nie wystarczający: linia wykonana przez test
bez asercji jest „pokryta”, dlatego zaraz po pokryciu idą mutacje.

## 5. Tryb jakości — testy mutacyjne

Mutant to kopia zmienionego pliku z jedną drobną zmianą w **zmienionej linii**. Jeśli po
wprowadzeniu mutanta co najmniej jeden test upada — mutant jest **zabity** (testy wykrywają ten
rodzaj błędu). Jeśli wszystkie testy przechodzą — mutant **przeżył**: w kodzie mógłby siedzieć
taki błąd i nikt by go nie zauważył.

### Operatory mutacji

| Rodzaj | Python (AST) | JS/TS, Go (tokeny) | Co wykrywa zabicie |
|---|---|---|---|
| granica | `>`↔`>=`, `<`↔`<=` | to samo | test przypadku brzegowego (dokładnie na progu) |
| negacja | `==`↔`!=`, `is`↔`is not`, `in`↔`not in` | `===`↔`!==`, `==`↔`!=` | test obu gałęzi warunku |
| arytmetyka | `+`↔`-`, `*`↔`/`, `//`→`/`, `%`→`//`, `**`→`*`, `<<`↔`>>`, `&`↔`|`, `^`→`&`, `+=`↔`-=` | `+`↔`-`, `*`↔`/`, `%`→`*` | sprawdzenie dokładnej wartości wyniku |
| logika | `and`↔`or`, usunięcie `not`, `-x`→`x`, `~x`→`x` | `&&`↔`||`, `??`→`||`, usunięcie `!` | test każdego członu warunku złożonego |
| stała | liczba `n`→`n+1` i `n`→`0`, ułamek `x`→`x+1.0`, `True`↔`False` | liczby, ułamki, `true`↔`false` | sprawdzenie konkretnych wartości, nie tylko „coś zwraca” |
| warunek | `if c:`→`if not (c):` (gdy `c` nie jest porównaniem) | — | test gałęzi `if` i `else` |
| zwrot | `return x`→`return None` | — | sprawdzenie wartości zwracanej |
| instrukcja | wywołanie-instrukcja → `pass` (np. `lista.append(x)`) | — | sprawdzenie efektu ubocznego |
| pętla | `break`↔`continue` | — | test przerwania pętli |

Czego bramka świadomie **nie** mutuje (żeby nie produkować mutantów równoważnych i szumu):
wywołań logowania (`print`, `logger.*`, `logging.*`, `warnings.*`) i ich argumentów, f-napisów,
docstringów, literałów napisowych (włącz `[jakosc] napisy = true`), asercji w kodzie
produkcyjnym, bloków `TYPE_CHECKING` i `__main__`, oczywistych równoważników (`x + 0`→`x - 0`,
`x * 1`→`x / 1`), linii z `# pragma: no mutate` albo `# bramka: bez-mutacji`. W JS/TS i Go
operator jest mutowany tylko wtedy, gdy stoi między spacjami (styl prettier/gofmt) — dzięki temu
typy generyczne `Array<T>`, JSX, `=>`, `<-`, `++`, `+=` nie dają mutantów nieskładniowych.
Mutanty Pythona są sprawdzane przez `compile()` przed uruchomieniem.

### Jak mutanty są uruchamiane

- **Python (własny mutator, `bramka-ast`).** Każdy mutant uruchamia **tylko testy, które
  wykonały jego linię** (z pomiaru pokrycia per test), w osobnym procesie
  `python -m pytest -x -q --tb=no -n 0 <identyfikatory testów>`. Zmutowane źródło podaje hak
  importu wtyczki (`BRAMKA_MUTANT`), bez zapisu na dysk i bez `.pyc`. Mutanty idą równolegle
  na wszystkich rdzeniach (`ThreadPoolExecutor`, 32 procesy). Limit czasu: `timeout_mnoznik`
  (4) × suma czasów tych testów + 3 s, nie mniej niż `timeout_min_s` (5 s); przekroczenie =
  mutant zabity (np. `<`→`<=` w pętli dało nieskończoną pętlę — testy to wykryły).
- **JS/TS (mutator tokenowy + wtyczka vite, `bramka-tekst+vite`).** Każdy mutant:
  `vitest related --run <plik> --bail=1` z konfiguracją bramki; wtyczka `load` oddaje
  zmutowane źródło zamiast pliku. Mutanty na liniach niepokrytych nie są uruchamiane.
  StrykerJS 10 jest na serwerze, ale z vitest 5 nie aktywuje mutantów (wszystkie „Survived”,
  sprawdzone 29.09.2026) — dlatego bramka go nie używa.
- **Go (`bramka-tekst+overlay`).** `go test -count=1 -failfast -overlay=<json>` na pakiecie
  i jego odbiorcach; mutant nieskompilowany (`[build failed]`) liczy się jako błąd, nie zabity.
- **Rust (`cargo-mutants --in-diff`).** Bramka zapisuje diff zmian do pamięci podręcznej
  i uruchamia `cargo-mutants mutants --in-diff <diff> --output <cache> -j 16
  --test-tool nextest`. Operatory są operatorami cargo-mutants (m.in. zamiana ciała funkcji
  na wartość domyślną, `>=`→`<`, `-`→`+`). Uwaga: cargo-mutants **nie** robi mutantów granicy
  `>=`→`>`, więc test nie sprawdzający progu może przejść. Mutanty nieskompilowane
  (`Unviable`) nie liczą się do wyniku. Dla cargo-mutants bramka **usuwa** `CARGO_TARGET_DIR`:
  tylko wtedy każde zadanie ma własną kopię drzewa z własnym `target/` (w `$TMPDIR`), a zmutowane
  artefakty nie mieszają się ze sobą ani ze zwykłą kompilacją.

### Próba zerowa

Zanim ruszą mutanty, bramka uruchamia **niezmienione** źródło tą samą drogą (ten sam hak,
to samo polecenie, te same testy). Musi przejść. Jeśli nie przechodzi — np. `addopts` projektu
wymaga wtyczki, testy zależą od kolejności, conftest pada przy wybiórczym uruchomieniu —
wynik mutacyjny byłby fałszywy (wszystko „zabite”). Wtedy Python próbuje jeszcze raz
z `-o addopts=`, a gdy i to zawodzi, bramka zgłasza `BLAD mutacje: próba zerowa … nie
przechodzi` z logiem i kodem 1. Nie obchodź tego — napraw niestabilny test.

### Statusy i wynik

| Status | Znaczenie | Wlicza się do wyniku |
|---|---|---|
| `zabity` | co najmniej jeden test upadł | tak, jako zabity |
| `timeout` | testy przekroczyły limit czasu | tak, jako zabity |
| `przezyl` | testy pokrywające linię przeszły | tak, jako przeżyły |
| `niepokryty` | żaden test nie wykonuje tej linii | tak, jako przeżyły |
| `blad` | uruchomienie nie dało wyniku (kod pytest 4/5, mutant nieskładniowy) | nie; w Pythonie każdy błąd oblewa krok |

Wynik mutacyjny = zabite / (zabite + przeżyłe + niepokryte). Próg domyślny **80 %**
(`[jakosc] mutacje_min`, `--mutacje-min`). Limit mutantów na przebieg: 400
(`mutacje_max`) — nadmiar jest próbkowany deterministycznie, więc powtórny przebieg sprawdza te
same mutanty. `zakres = "funkcje"` rozszerza mutacje z samych zmienionych linii na całe
funkcje, w których jest zmiana (dokładniej, wolniej).

Dlaczego tylko zmienione linie: pełne testy mutacyjne dużego repozytorium to godziny. Bramka
odpowiada na pytanie, które naprawdę ma znaczenie przy każdej zmianie: „czy testy tej zmiany
wykrywają błędy w tej zmianie”. 120 mutantów w dwóch modułach sprawdza w około 2 s.

## 6. Jak czytać przeżyłe mutanty i pisać testy, które je zabijają

Każda linia `PRZEŻYŁ` to gotowe zadanie: „napisz test, który przechodzi na obecnym kodzie
i upada po tej zmianie”. Format:

```
PRZEŻYŁ <plik>:<linia>  test nie wykrył: <zmiana> (<n> testów przeszło)   | <treść linii>
PRZEŻYŁ <plik>:<linia>  <zmiana> - ŻADEN test nie wykonuje tej linii      | <treść linii>
```

W `--json` każdy mutant ma pola `plik`, `linia`, `zmiana`, `status`, `testy`, `kod`.

Przepis dla agenta:

1. Przeczytaj linię i zmianę. Zadaj pytanie: „dla jakiego wejścia obecny kod i kod
   z mutacją dają **różny** wynik?”. To wejście jest przypadkiem testowym.
2. Dopisz test (albo wiersz do `@pytest.mark.parametrize` / `it.each`) z **dokładną**
   oczekiwaną wartością wyliczoną z wymagań, a nie przepisaną z wyniku funkcji.
3. Uruchom `bramka --jakosc` ponownie. Mutant ma zniknąć z listy.
4. Nie zmieniaj kodu produkcyjnego tylko po to, żeby mutant „zniknął”, i nie dopisuj
   znaczników `bez-mutacji` do logiki — to oszukiwanie miernika.

Najczęstsze przypadki:

| Przeżyły mutant | Brakujący test | Przykład |
|---|---|---|
| `zamiana >= na >` | wartość dokładnie na progu | `rabat(100) == 90.0` |
| `zamiana > na >=` | wartość na progu, która ma **nie** łapać się na warunek | `czy_duzy(1000) is False` |
| `zamiana stałej 100 na 101` / `na 0` | wartości tuż pod i tuż nad progiem | `rabat(99.99) == 99.99` |
| `zamiana stałej 2 na 3` w `round(x, 2)` | wynik z większą liczbą miejsc po przecinku | `rabat(123.45) == 111.11` |
| `zamiana + na -` | wynik liczbowy sprawdzony co do wartości, nie tylko typu | `assert wynik == 42`, nie `assert wynik` |
| `zamiana and na or` | przypadek, w którym jeden człon jest prawdziwy, drugi fałszywy | `dostep(admin=True, aktywny=False) is False` |
| `zwrot None zamiast …` | asercja na wartość zwracaną | `assert f(x) == …` zamiast samego `f(x)` |
| `usunięcie wywołania lista.append(x)` | sprawdzenie efektu ubocznego | `assert koszyk.pozycje == [x]` |
| `zamiana break na continue` | przypadek, w którym pętla musi się przerwać | element po trafieniu nie może być przetworzony |
| `usunięcie not przed …` | obie wartości logiczne warunku | test dla `True` i `False` |
| `… - ŻADEN test nie wykonuje tej linii` | test wchodzący w tę gałąź | wejście spełniające warunek tej gałęzi |

Przykład z próby praktycznej. Kod:

```python
def rabat_progowy(kwota):
    """Rabat 10% od kwoty co najmniej 100 zł."""
    if kwota >= 100:
        return round(kwota * 0.9, 2)
    return kwota
```

Słaby test (`rabat_progowy(150)` bez asercji i `rabat_progowy(200) == 180.0`) zabił 3 z 9
mutantów (33,3 %) — przeżyły mutanty granicy, obu stałych progu, stałej zaokrąglenia i zwrotu
z gałęzi niepokrytej. Test, który je zabija:

```python
@pytest.mark.parametrize(
    ("kwota", "oczekiwana"),
    [
        (0, 0),
        (99.99, 99.99),     # tuż pod progiem - bez rabatu
        (100, 90.0),        # dokładnie na progu - rabat
        (123.45, 111.11),   # zaokrąglenie do 2 miejsc
    ],
)
def test_rabat_progowy(kwota, oczekiwana):
    assert rabaty.rabat_progowy(kwota) == oczekiwana
```

Wynik: pokrycie 100 %, mutacje 9/9 (100 %), kod 0.

### Mutanty równoważne

Rzadko mutant nie zmienia zachowania (np. `x >= 0` vs `x > 0`, gdy `x` nigdy nie jest zerem
z przyczyn konstrukcyjnych). Najpierw upewnij się, że to naprawdę równoważnik (czy wejście
na granicy jest niemożliwe?). Jeśli tak — dopisz na końcu linii komentarz
`# bramka: bez-mutacji — <uzasadnienie>` (Python) albo `// bramka: bez-mutacji — …` (JS/TS, Go).
Każdy taki znacznik musi mieć uzasadnienie; recenzent ma prawo go odrzucić. Jeśli w projekcie
jest ich dużo, obniż próg w `.bramka.toml` z komentarzem, zamiast znakować hurtowo.

## 7. Wydmuszki — testy, które nic nie sprawdzają

Wydmuszka to test, który przechodzi niezależnie od tego, czy kod działa. Bramka analizuje
tylko testy **zmienione lub dodane** w diffie (Python: AST; JS/TS: reguły ast-grep; Go: analiza
treści funkcji `TestX`). Waga `blad` oblewa bramkę (kod 1), `ostrzezenie` tylko informuje.

| Kategoria | Waga | Wykrywane wzorce | Jak naprawić |
|---|---|---|---|
| test bez asercji | blad | brak `assert`, `pytest.raises/warns`, `self.assert*`, `mock.assert_*`, `expect(`, `assert(`, `t.Error/t.Fatal`, `require./assert.`; pomocnik z asercją w tym samym pliku się liczy | dodaj asercję na konkretną wartość |
| asercja tautologiczna | blad | `assert True`, `assert 1`, `assert x == x`, `assertEqual(a, a)`, `assert x or True`, `expect(x).toBe(x)`, `expect(true).toBe(true)` | porównaj wynik z wartością oczekiwaną z wymagań |
| assert na krotce | blad | `assert (warunek, "komunikat")` — krotka jest zawsze prawdziwa | `assert warunek, "komunikat"` |
| mock testowanej jednostki | blad | `patch("pkg.mod.f")`/`mocker.patch`/`monkeypatch.setattr` na funkcji, którą test sam wywołuje; `vi.mock("./x")` w `x.test.ts` | mockuj zależności (sieć, baza, czas), nie testowany kod |
| dodane pominięcie | blad | `@pytest.mark.skip/skipif/xfail`, `pytest.skip()`, `pytestmark = …skip`, `unittest.skip`, `it.skip/.todo/.only`, `xit`, `describe.skip`, `t.Skip` w zmienionych liniach | napraw test albo kod; `.only` usuń |
| połykanie wyjątków | blad | `try: … except (Exception): pass` w teście | `pytest.raises(KonkretnyBlad)` |
| `expect(x)` bez dopasowania | blad | `expect(wynik);` bez `.toBe/.toEqual` | dopisz dopasowanie |
| hurtowe snapshoty | blad | ≥ `snapshoty_max` (5) zmienionych plików `__snapshots__/`, `*.snap`, `*.ambr` naraz | przejrzyj każdy snapshot; aktualizuj tylko świadomie |
| tylko słabe asercje | ostrzezenie | wszystkie asercje testu to `assert x`, `is not None`, `isinstance`, `hasattr` | sprawdź wartość, nie tylko istnienie/typ |

Świadomy wyjątek (np. test dymny, który ma tylko nie rzucić wyjątku) oznacz komentarzem
`# bramka: wydmuszka-ok — <powód>` w linii `def test_…` albo w linii zgłoszenia
(w JS `// bramka: wydmuszka-ok`). `[jakosc] wydmuszki = "ostrzezenie"` zamienia wszystkie
zgłoszenia w ostrzeżenia (np. na czas porządkowania starego kodu), `"wylacz"` je wyłącza.

## 8. Propozycje testów własności (hypothesis write)

`bramka --jakosc --propozycje` (albo `[jakosc] hypothesis_propozycje = true`) wybiera zmienione
funkcje modułu, które wyglądają na czyste (bez `self`, `global`, `yield`, `await`, `open`,
`print`, wywołań sieciowych), i uruchamia `hypothesis write modul.funkcja` (przez `hypothesis.extra.cli`)
(ghostwriter). Szkic trafia do pamięci podręcznej (`python/propozycje/test_…py`), a bramka
wypisuje ścieżkę. To propozycja do przejrzenia, nie gotowy test: popraw strategie (`st.…`),
dodaj własności (idempotencja, odwracalność, monotoniczność, zgodność z implementacją
wzorcową) i przenieś do `tests/`. Wymaga `hypothesis[cli]` w interpreterze projektu
(środowisko bramki ma).

## 9. Wynik tekstowy, `--json` i kody wyjścia

Tekst: logi nieudanych kroków, potem podsumowanie — nagłówek (wersja, katalog, tryb, `od`,
liczba zmienionych plików, czas całkowity), dla każdego języka linia testów
(„w projekcie / uruchomione / z cache / pominięte (niedotknięte) / czas”), kroki `OK`/`BLAD`,
pokrycie, mutacje z listą przeżyłych (do 40, reszta w JSON), wydmuszki, propozycje i ostatnia
linia `WYNIK: OK [kod 0]` albo `WYNIK: BLAD (<powody>) [kod 1]`.

`--json` drukuje na stdout tylko JSON (komunikaty diagnostyczne idą na stderr):

```json
{
 "bramka": "2.0", "katalog": "/…", "od": "HEAD", "tryb": "szybki+jakosc",
 "konfiguracja": "/…/.bramka.toml", "zmienione_pliki": 2, "czas_s": 1.92, "rdzenie": 32,
 "ok": false, "powody": ["python:pokrycie", "python:mutacje", "python:wydmuszki"], "kod": 1,
 "jezyki": [{
   "jezyk": "python", "interpreter": "/…/python",
   "kroki": [{"nazwa": "pytest", "ok": true, "opis": "102 testów, 0 nieudanych", "log": ""}],
   "testy": {"wszystkie": 1202, "uruchomione": 102, "z_cache": 0, "pominiete": 1100,
             "pliki_wszystkie": 25, "pliki_uruchomione": 3, "nieudane": [], "czas_s": 1.46},
   "pokrycie": {"linie": 4, "pokryte": 3, "procent": 75.0, "prog": 100.0, "ok": false,
                "niepokryte": ["sklep/rabaty.py:50"]},
   "mutacje": {"narzedzie": "bramka-ast", "wygenerowane": 9, "sprawdzone": 9, "zabite": 3,
               "przezyle": 6, "bledy": 0, "wynik": 33.3, "prog": 80.0, "ok": false, "czas_s": 0.26,
               "lista": [{"plik": "sklep/rabaty.py", "linia": 48, "zmiana": "zamiana >= na >",
                          "status": "przezyl", "testy": 2, "kod": "if kwota >= 100:"}]},
   "wydmuszki": [{"plik": "tests/test_rabat_progowy.py", "linia": 4,
                  "test": "test_rabat_progowy_dziala", "powod": "test bez asercji …", "waga": "blad"}],
   "propozycje": []
 }]
}
```

Agent czytający JSON: najpierw `kod`, potem `powody`, potem w każdym języku `testy.nieudane`,
`kroki[].log`, `pokrycie.niepokryte`, `mutacje.lista` i `wydmuszki`.

**Stan od 29.09.2026:** `licencje-sprawdz` jest zarchiwizowane 29.09.2026, przywrócenie przed komercjalizacją: bash /danaco-nexus/danaco-cache/konta/admin/archiwum/licencje-sprawdz-2026-09-29/PRZYWROC.sh; bramka domyślnie (`"wylacz"`) nie sprawdza licencji. Opis poniżej dotyczy stanu po przywróceniu.

Raport ma też klucz `licencje` (gdy `[licencje] tryb` nie jest `"wylacz"`): wynik
`licencje-sprawdz <projekt> --json --tylko-problemy` — `tryb`, `kod` (0 brak blokad, 1 pozycje NC
lub bez licencji, 2 błąd skanu), `blokuje`, `blad`, `czas_s`, `liczby`, `pozycje` (plik, status
`BLOKUJE KOMERCJĘ` / `WYMAGA PODPISU`, licencja, źródło, `co_zrobic`), `ostrzezenia`, `podpisy`.
W tekście pozycje są wypisywane przed linią `WYNIK` (do 40, reszta: `licencje-sprawdz`); projekt bez
zasobów z bibliotek serwera nie dostaje żadnej dodatkowej linii. Szczegóły: skill `licencje-sprawdz`.

| Kod | Znaczenie |
|---|---|
| 0 | testy, lint i (w `--jakosc`) wszystkie progi jakości spełnione |
| 1 | co najmniej jeden: nieudany test, lint, tsc, go vet, pokrycie < progu, mutacje < progu, błąd mutanta Python, próba zerowa, wydmuszka z wagą `blad`; w `[licencje] tryb = "blokuj"` także zasoby NC lub bez licencji (powód `licencje`) albo nieudany skan licencji (`licencje:blad`) |
| 2 | nieznana opcja, zła rewizja `--od`, błąd `.bramka.toml` (także nieznany klucz i wartość `[licencje] tryb` spoza `ostrzegaj`/`blokuj`/`wylacz`), brak katalogu, nierozpoznany typ projektu, brak watchexec przy `--czuwaj` |

## 10. Konfiguracja projektu: `.bramka.toml`

Plik jest opcjonalny. Nieznana sekcja lub klucz = kod 2 (literówka nie może po cichu wyłączyć
progu). Pełny przykład z wartościami domyślnymi:

```toml
[bramka]
jakosc = false            # true: każde `bramka` działa jak `bramka --jakosc` (wyłącz: --bez-jakosci)
od = "HEAD"               # rewizja odniesienia trybu szybkiego
galaz_glowna = ""         # dla --przed-scaleniem; puste = origin/main, origin/master, main, master
jezyki = []               # puste = wykryj; np. ["python", "js"]
ignoruj = []              # wzorce glob: ["migrations/*", "vendor/*", "*_pb2.py"]

[python]
interpreter = ""          # np. ".venv/bin/python"; puste = wykryj
pytest_args = []          # np. ["-p", "no:randomly"]; trafiają też do przebiegów mutantów
zrodla = []               # korzenie importów; puste = ".", "src", "lib"
xdist_od_s = 2.0          # od jakiego szacowanego czasu szeregowego włączyć -n
lint = true               # ruff na zmienionych plikach
mypy = false

[js]
lint = true               # oxlint (zapasowo biome)
tsc = true                # tsc --noEmit --incremental, gdy jest tsconfig.json
vitest_args = []

[go]
vet = true

[rust]
nextest = true            # false = cargo test

[jakosc]
pokrycie_min = 100.0      # % zmienionych linii wykonywalnych
mutacje_min = 80.0        # % zabitych mutantów
mutacje_max = 400         # limit mutantów na przebieg
zakres = "linie"          # "linie" | "funkcje"
timeout_mnoznik = 4.0
timeout_min_s = 5.0
stale_w_wywolaniach = true  # mutuj liczby w argumentach wywołań (np. round(x, 2))
napisy = false            # mutuj literały napisowe
wydmuszki = "blad"        # "blad" | "ostrzezenie" | "wylacz"
snapshoty_max = 5
hypothesis_propozycje = false

[licencje]
tryb = "wylacz"           # domyślnie (odłączone 29.09.2026) | "ostrzegaj" | "blokuj" - zasoby NC, bez licencji i do podpisu
```

`[licencje] tryb` steruje sprawdzaniem licencji zasobów skopiowanych z `/danaco-nexus/danaco-programs/zasoby`
(`licencje-sprawdz`: pliki po SHA-256, SVG po normalizacji i kształcie, ikony Iconify w kodzie,
kroje w CSS). Domyślnie `"wylacz"` — decyzją właściciela z 29.09.2026 bramka nie sprawdza licencji,
dopóki projekt tego nie włączy; `"ostrzegaj"` wypisuje pozycje BLOKUJE KOMERCJĘ i WYMAGA PODPISU, ale nie
zmienia wyniku; `"blokuj"` — pozycje NC i bez licencji dają `WYNIK: BLAD (licencje) [kod 1]`
(pozycje do podpisu nigdy nie blokują). Polecenie `licencje-sprawdz` jest zarchiwizowane 29.09.2026, przywrócenie przed komercjalizacją: bash /danaco-nexus/danaco-cache/konta/admin/archiwum/licencje-sprawdz-2026-09-29/PRZYWROC.sh;
przed komercjalizacją projektu wystarczy wpisać tryb `"blokuj"` (osobny commit, decyzja właściciela projektu — agent nie
przełącza trybu, żeby przejść bramkę). Skan dokłada zwykle 0,1–0,5 s.

Zasady obniżania progów: próg zmienia się w `.bramka.toml` z komentarzem, dlaczego (np.
„moduł generowany”, „kod integracyjny testowany w E2E”), i w osobnym commicie, który przejdzie
recenzję. Agent nie obniża progów, żeby przejść bramkę — to jest dokładnie ten przypadek,
przed którym bramka chroni. Pliki wyłączone z oceny idą do `ignoruj`, nie do progów.

## 11. Integracja: lefthook, watchexec, CI, praca agenta

### lefthook

Konfiguracja hooków należy do projektu (`lefthook.yml` jest plikiem projektu, nie bramki):

```yaml
pre-commit:
  commands:
    bramka:
      run: bramka            # tryb szybki, sekundy
pre-push:
  commands:
    bramka-jakosc:
      run: bramka --przed-scaleniem
```

`bramka` sama wybiera pliki z git, więc nie przekazuj `{staged_files}`. Zmiany niezatwierdzone
w drzewie roboczym też są brane pod uwagę — przy `pre-commit` z częściowo dodanymi plikami
wynik dotyczy stanu drzewa roboczego.

### CI

```bash
. /etc/profile.d/51-danaco-cache.sh
bramka --pelna --json > bramka.json            # gałąź główna: wszystko
bramka --przed-scaleniem --json > bramka.json  # MR/PR: jakość zmian całej gałęzi
```

W CI potrzebna jest historia do merge-base (`git fetch --depth=…` albo pełny klon). Kod
wyjścia bramki jest kodem kroku.

### Pętla pracy agenta

1. Zmiana kodu → `bramka` (tryb szybki, zwykle < 2 s). Czerwone testy naprawiaj od razu.
2. Dopisanie testów → `bramka --jakosc`.
3. Dla każdej linii `niepokryte` dopisz test wchodzący w tę gałąź; dla każdego `PRZEŻYŁ` —
   test odróżniający kod od mutanta (sekcja 6); każdą wydmuszkę napraw (sekcja 7).
4. Powtarzaj 2–3 do `WYNIK: OK`. Nie obniżaj progów, nie dodawaj znaczników bez uzasadnienia.
5. Przed oddaniem: `bramka --przed-scaleniem` (albo `--od <początek zadania>`), a przy dużej
   zmianie także `bramka --pelna`.
6. W raporcie dla człowieka podaj liczby z podsumowania: testy uruchomione/wszystkie, pokrycie
   zmian, wynik mutacyjny.

## 12. Zmierzone czasy

Serwer Danaco, 32 rdzenie, 29.09.2026. Projekt próbny: 12 modułów, 24 pliki testów, 1200 testów,
każdy test z symulowanym kosztem 10 ms (fixture — jak realny test z bazą albo plikami).

| Przebieg | Czas | Uwagi |
|---|---|---|
| `pytest -n0` bez bramki (1200 testów) | 14,1 s | punkt odniesienia |
| `bramka --pelna`, zimna pamięć | 4,2 s | xdist 32 procesy, zimne `pyc` |
| `bramka --pelna`, ciepła | 2,6 s | |
| `bramka` po zmianie jednego modułu (zależny moduł też) | 1,0 s | 200 testów z 4 plików, 1000 pominiętych |
| `bramka` powtórnie bez zmian | 0,06 s | 200 testów z pamięci wyników |
| `bramka --jakosc`, słaby test | 1,9 s | kod 1: pokrycie 75 %, mutacje 3/9, 1 wydmuszka |
| `bramka --jakosc`, dobry test | 1,9 s | kod 0: pokrycie 100 %, mutacje 9/9 |
| `--jakosc`, 2 moduły w całości zmienione | 3,1 s | 120 mutantów w 2,0 s |
| TS (vitest 5, 44 testy) `--jakosc` | 2,4–4,4 s | słaby: kod 1 (1/4), dobry: kod 0 (5/5) |
| Go (2 pakiety) `--jakosc` | 0,5 s | słaby: kod 1 (3/6) |

## 13. Typowe błędy i diagnoza

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `uruchomione 0 … brak testów do uruchomienia` mimo zmiany | zmiana w pliku danych, nie `.py`; import dynamiczny | `bramka --bez-cache` lub `--pelna`; w CI zawsze `--pelna` |
| test zielony w bramce, czerwony w CI | test zależny od pliku spoza mapy importów albo od kolejności | `bramka --pelna`; napraw zależność testu |
| `BLAD mutacje: próba zerowa … nie przechodzi` | testy niestabilne, zależne od kolejności, `addopts` z wtyczką, której brak | uruchom wypisane polecenie ręcznie; ustaw `[python] pytest_args`; napraw test |
| `BŁĄD … kod 4/5` przy mutantach | identyfikatory testów nie pasują (parametryzacja z niestabilną nazwą) | nadaj parametryzacji `ids=` |
| dużo mutantów `timeout` | testy wolne albo pętle | zwiększ `timeout_mnoznik`; timeout liczy się jako zabity |
| wynik mutacyjny zawsze 100 % przy 0 mutantów | zmienione linie bez logiki (komentarze, importy) | poprawne — nic do sprawdzenia |
| `ŻADEN test nie wykonuje tej linii` przy teście, który „na pewno” ją woła | test nie jest dotknięty zmianą według mapy importów (import dynamiczny) albo zaimportował moduł inną ścieżką (`src.pakiet` vs `pakiet`) | ujednolić importy; `[python] zrodla = ["src"]` |
| `bramka: nie rozpoznano typu projektu` (kod 2) | brak `pyproject.toml`/`setup.py`/`*.py`/`tests/`, `package.json`, `go.mod`, `Cargo.toml` w katalogu | uruchom w katalogu głównym projektu albo `--jezyk` |
| `nieznany klucz [jakosc] …` (kod 2) | literówka w `.bramka.toml` | popraw nazwę (sekcja 10) |
| `git: nieznana rewizja odniesienia` (kod 2) | zła wartość `--od`, płytki klon | `git fetch`, popraw rewizję |
| pojawił się `__pycache__`/`.hypothesis`/`target` w projekcie | narzędzie uruchomione ręcznie, bez bramki | używaj bramki albo ustaw te same zmienne (sekcja 3) |
| JS: pokrycie pominięte | brak `@vitest/coverage-v8` w pakiecie bramki | `npm --prefix /danaco-nexus/danaco-programs/kod/bramka/node i @vitest/coverage-v8@<wersja vitest>` |
| JS: wszystkie mutanty `zabity` podejrzanie szybko | konfiguracja projektu nie ładuje się z pamięci podręcznej (np. ścieżki względne w `vite.config`) | sprawdź `vitest run -c $XDG_CACHE_HOME/bramka/<hash>/js/vitest.bramka.mjs` |
| Rust: słaby test przechodzi mutacje | cargo-mutants nie ma mutantów granicy `>=`→`>` | dopisz testy brzegowe z własnej inicjatywy; sprawdź listę `outcomes.json` |
| pierwszy przebieg wolny | zimne `pyc`, pusta mapa importów | normalne; kolejne przebiegi są szybkie |
| `Permission denied` w `~/.…` | program pisze do katalogu domowego | zmienne z `/etc/profile.d/51-danaco-cache.sh` |

## 14. Ograniczenia — czego bramka nie robi

- Nie zastępuje pełnego przebiegu w CI: tryb szybki zakłada, że stan `<od>` był zielony.
- Nie wykrywa zależności testów od plików danych i importów dynamicznych z nazwą wyliczaną.
- Mutacje obejmują tylko zmienione linie (albo funkcje przy `zakres = "funkcje"`) — to ocena
  testów zmiany, nie całego projektu. Do przeglądu całości: `mutmut`, `cargo mutants` bez
  `--in-diff`, `go-mutesting` jako osobne, długie zadania.
- Mutator JS/TS i Go jest tokenowy i konserwatywny: mutuje operatory stojące między spacjami,
  liczby i wartości logiczne; nie mutuje wywołań, zwrotów ani usuwania instrukcji.
- Rust: brak pomiaru pokrycia zmian w bramce; mutanty zgodnie z operatorami cargo-mutants.
- Wydmuszki to heurystyka: wykrywa typowe wzorce, nie dowodzi braku sensu testu. Ostatecznym
  arbitrem pozostaje wynik mutacyjny.
- Nie uruchamia testów E2E przeglądarki, testów wydajności ani skanów bezpieczeństwa.

## 15. Lista kontrolna przed oddaniem pracy

- [ ] `bramka` — `WYNIK: OK`, zero nieudanych testów, lint czysty.
- [ ] `bramka --jakosc` (albo `--przed-scaleniem`) — pokrycie zmian ≥ progu, mutacje ≥ progu,
      brak wydmuszek z wagą `blad`.
- [ ] Każdy przeżyły mutant zabity testem, a nie znacznikiem; każdy znacznik `bez-mutacji`
      i `wydmuszka-ok` ma uzasadnienie.
- [ ] Progi w `.bramka.toml` niezmienione przez agenta.
- [ ] `git status --porcelain --ignored` — w projekcie nic poza zamierzonymi zmianami.
- [ ] W raporcie: liczba testów uruchomionych/wszystkich, pokrycie zmian, wynik mutacyjny.
