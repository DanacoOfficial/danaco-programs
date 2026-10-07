# ruff — katalog rodzin reguł i pełna konfiguracja projektu

## Najważniejsze rodziny reguł (prefiks kodu)

| Prefiks | Nazwa | Co sprawdza | Warto włączyć gdy |
|---|---|---|---|
| `E`/`W` | pycodestyle | odstępy, długość linii, styl PEP 8 | prawie zawsze (podstawa) |
| `F` | pyflakes | nieużywane importy/zmienne, niezdefiniowane nazwy, błędy logiczne | zawsze — to rdzeń kontroli błędów |
| `I` | isort | kolejność i grupowanie importów | prawie zawsze, ujednolica diff-y |
| `N` | pep8-naming | konwencje nazw (klasa PascalCase, funkcja snake_case) | projekty z wieloma współautorami |
| `UP` | pyupgrade | unowocześnienie składni (f-string zamiast `.format`, `list[int]` zamiast `List[int]`) | projekty na Pythonie 3.10+ |
| `B` | flake8-bugbear | pułapki behawioralne (mutowalne domyślne argumenty, złapane zbyt szerokie wyjątki) | zawsze — łapie realne błędy, nie tylko styl |
| `SIM` | flake8-simplify | nadmiarowo skomplikowany kod z prostszym odpowiednikiem | kod przeglądany pod kątem czytelności |
| `C4` | flake8-comprehensions | nieoptymalne list/dict/set comprehension | kod z dużą ilością przetwarzania danych |
| `S` | flake8-bandit | podstawowe wzorce bezpieczeństwa (np. `eval`, hasła w kodzie) | zawsze w projektach produkcyjnych; uzupełnij `semgrep` dla głębszej analizy |
| `A` | flake8-builtins | przesłanianie nazw wbudowanych (`list = [...]`) | zawsze, tanie w utrzymaniu |
| `ARG` | flake8-unused-arguments | nieużywane argumenty funkcji | kod z wieloma callbackami/interfejsami |
| `PL` | Pylint (podzbiór) | szerszy zestaw reguł jakości (zbyt wiele argumentów, zbyt głębokie zagnieżdżenie) | duże, dojrzałe projekty |
| `RUF` | reguły własne ruff | rzeczy niepokryte przez inne narzędzia (np. niejawne konkatenacje stringów) | zawsze |
| `D` | pydocstyle | styl docstringów | biblioteki/pakiety publikowane, API |
| `ANN` | flake8-annotations | wymuszanie adnotacji typów w sygnaturach | projekty z pełnym pokryciem `mypy`/`pyright` |
| `TID` | flake8-tidy-imports | zakazane wzorce importów (np. importy względne) | duże monorepo |
| `PT` | flake8-pytest-style | styl testów pytest | katalogi testów |

Pełna lista (setki reguł) w dokumentacji `ruff` — dobieraj rodzinami, nie pojedynczymi kodami, żeby
config był czytelny; wyjątki (`ignore`) zostaw dla pojedynczych, świadomie odrzuconych reguł.

## Pełny przykład `pyproject.toml` dla narzędzia serwera Nexusa

```toml
[tool.ruff]
line-length = 100
target-version = "py312"
exclude = ["migrations/", "*_pb2.py", ".venv/"]

[tool.ruff.lint]
select = ["E", "F", "I", "N", "UP", "B", "SIM", "C4", "S", "A", "RUF"]
ignore = [
  "S101",   # assert dozwolony w kodzie testowym i skryptach wewnętrznych
]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101", "ARG001"]   # w testach assert i nieużywane fixture argumenty są normalne
"__init__.py" = ["F401"]          # re-eksport przez import bywa celowy

[tool.ruff.lint.isort]
known-first-party = ["nexus"]     # własny pakiet sortowany osobno od zależności zewnętrznych

[tool.ruff.format]
quote-style = "double"
docstring-code-format = true      # formatuje też przykłady kodu wewnątrz docstringów
```

## Migracja z `flake8` + `isort` + `black` na `ruff`

1. Usuń `flake8`, `isort`, `black` z zależności deweloperskich (opcjonalnie — mogą zostać obok na
   przejściowy czas, `ruff` nie koliduje).
2. Przenieś reguły z `.flake8`/`setup.cfg` do `[tool.ruff.lint]` — większość kodów `flake8` (E/W/F) ma
   identyczne oznaczenia w `ruff`, wtyczki flake8 (np. `flake8-bugbear`) odpowiadają rodzinom (`B`).
3. `black` → `ruff format` — domyślne ustawienia `ruff format` są zgodne z `black` w >99% przypadków;
   różnice (rzadkie) opisane w dokumentacji `ruff` jako świadome odstępstwa.
4. Uruchom `ruff check --fix .` i `ruff format .` raz na całym repo, przejrzyj diff w gicie przed
   commitem — to jednorazowa duża zmiana, warto zrobić w osobnym commicie „stylistyka: migracja na ruff".

## `ruff` jako LSP (`ruff server`) — dla edytorów

`ruff` potrafi też działać jako serwer języka (`ruff server`) dający diagnostykę na żywo w edytorze —
niezależnie od uruchamiania z linii poleceń przy commicie. Nie jest to potrzebne w pracy agenta
Nexusa (agent woła `ruff check`/`ruff format` bezpośrednio), ale warto wiedzieć, że istnieje, gdyby
integracja z edytorem człowieka (np. VS Code) miała korzystać z tego samego binarnego pliku co CI.

## Typowe pułapki przy pierwszym włączeniu na starszym projekcie

- **Setki błędów na starcie** — nie próbuj naprawić wszystkiego naraz. Włącz najpierw wąski zestaw
  (`E`, `F`), napraw, dopiero potem dokładaj kolejne rodziny (`B`, `SIM`, `UP`...) w osobnych commitach.
- **`per-file-ignores` dla katalogów wygenerowanych/migracji** — kod wygenerowany (np. migracje bazy,
  pliki `_pb2.py` z protobuf) nie powinien być poprawiany ręcznie ani formatowany — wyklucz go w
  `exclude`, nie tylko w `ignore` reguł.
- **`ARG`/`ANN` bywają zbyt rygorystyczne dla kodu z interfejsami/callbackami** — jeśli sygnatura
  funkcji musi pasować do zewnętrznego API (np. handler eventu), nieużywany argument jest celowy;
  użyj `per-file-ignores` albo prefiksu `_` w nazwie argumentu (konwencja „celowo nieużywany").

## Pytania i odpowiedzi z praktyki (rozwiązane pułapki)

**P: `ruff check --fix` nic nie zmienił, mimo że są błędy z `[*]` w `--statistics`.**
O: Sprawdź, czy błąd nie jest w pliku wykluczonym przez `exclude`/`.gitignore` (domyślnie `ruff`
respektuje `.gitignore`, podobnie jak `typos`). Użyj `--no-respect-gitignore`, żeby to wykluczyć jako
przyczynę, albo sprawdź `ruff check --show-settings plik.py` (pokazuje efektywną konfigurację dla
danego pliku po zsumowaniu wszystkich źródeł configu).

**P: Ten sam plik raz zgłasza błąd `N801`, raz nie — działa niedeterministycznie?**
O: `ruff` jest deterministyczny; częsty powód pozornej niespójności to różne pliki konfiguracyjne
odnalezione w różnych katalogach roboczych (`ruff` szuka `pyproject.toml`/`ruff.toml` w górę od
bieżącego katalogu) — zawsze uruchamiaj z tego samego katalogu głównego repo albo podaj `--config`
jawnie w skryptach automatyzujących.

**P: Formatowanie zmienia więcej niż się spodziewano — cały plik, nie tylko dotknięty fragment.**
O: To zamierzone — `ruff format`, podobnie jak `black`, formatuje cały plik do jednego spójnego
stylu, nie tylko zmienioną linię. Jeśli plik nigdy wcześniej nie był formatowany tym narzędziem,
pierwszy przebieg zawsze daje duży diff — rób to w osobnym, dedykowanym commicie „formatowanie",
oddzielnie od zmian logiki, żeby przegląd kodu (`code-review`) mógł łatwo odróżnić jedno od drugiego.

**P: Czy `ruff` psuje kod przy `--unsafe-fixes`?**
O: Nazwa jest ostrzeżeniem, nie gwarancją usterki — „unsafe" oznacza „teoretycznie może zmienić
zachowanie w rzadkich przypadkach" (np. usunięcie pustego bloku `except` może ujawnić wcześniej
wyciszony wyjątek). Zawsze uruchamiaj testy (`pytest`) po `--unsafe-fixes`, nigdy nie stosuj go
bez przeglądu na kodzie, którego nie pokrywają testy.

## Porównanie z narzędziami, które `ruff` zastępuje

| Dawne narzędzie | Rola | Odpowiednik w `ruff` |
|---|---|---|
| `flake8` | linting (E/W/F + wtyczki) | `ruff check` z odpowiednimi rodzinami reguł |
| `isort` | sortowanie importów | rodzina `I`, `ruff check --fix` |
| `pyupgrade` | unowocześnienie składni | rodzina `UP` |
| `black` | formatowanie | `ruff format` |
| `pyflakes` | błędy statyczne podstawowe | rodzina `F` (zawarta zawsze) |
| `bandit` (podstawowy zakres) | bezpieczeństwo | rodzina `S`; pełne pokrycie nadal wymaga `semgrep` |

Efekt praktyczny: jeden plik wykonywalny, jeden config, jeden krok w hooku `pre-commit` zamiast
pięciu osobnych narzędzi z osobnymi zależnościami Python do zainstalowania i utrzymania w wersjach.
