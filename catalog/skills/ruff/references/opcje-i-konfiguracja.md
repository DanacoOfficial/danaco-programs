---
skill: ruff
danaco-id: danaco-id-0856
program: ruff
plik: references/opcje-i-konfiguracja.md
temat: "Opcje ruff check i ruff format, rodziny reguł, wzorzec konfiguracji pyproject.toml, migracja z flake8, isort i black"
---

# Opcje, reguły i konfiguracja

## Kiedy czytać ten plik

Czytaj, gdy potrzebujesz opcji spoza przepisów w `SKILL.md`, dobierasz rodziny reguł dla projektu,
piszesz sekcję `[tool.ruff]` od zera albo przenosisz projekt z flake8, isort i black.

## Polecenia

`check`, `format`, `rule KOD|--all` (opis reguły), `config [OPCJA]` (opis opcji konfiguracji),
`linter` (rodziny reguł), `clean` (usuwa `.ruff_cache` w bieżącym drzewie), `server` (LSP),
`analyze graph`, `version`. Opcje globalne: `--config PLIK|'klucz = wartość'`, `--isolated`,
`-q` (bez komunikatów), `-s` (cisza, kod wyjścia zostaje), `-v`.

## `ruff check`

| Opcja | Znaczenie |
|---|---|
| `--fix` / `--unsafe-fixes` | poprawki bezpieczne / także niebezpieczne |
| `--diff` | poprawki bez zapisu; kod 1, gdy są różnice |
| `--fix-only`, `--show-fixes` | tylko poprawiaj; wylicz poprawione |
| `--select`, `--extend-select`, `--ignore` | zestaw reguł (`select` zastępuje domyślny) |
| `--per-file-ignores`, `--fixable`, `--unfixable` | wyjątki dla ścieżek; co wolno poprawiać |
| `--target-version py37…py315` | minimalny Python (wpływa na `UP`, `FA`) |
| `--preview` | reguły i poprawki niestabilne |
| `--statistics` | liczba naruszeń na regułę, `[*]` = poprawka dostępna |
| `--output-format` | `full`, `concise`, `grouped`, `json`, `json-lines`, `junit`, `github`, `gitlab`, `pylint`, `rdjson`, `azure`, `sarif` |
| `-o PLIK` | raport do pliku |
| `--add-noqa[=POWÓD]` | dopisz `# noqa: KOD` do zgłoszonych wierszy |
| `--ignore-noqa` | pokaż także wyciszone |
| `-e`, `--exit-non-zero-on-fix` | zawsze 0 / kod 1 także po poprawce |
| `--show-files`, `--show-settings` | pliki i konfiguracja po scaleniu źródeł |
| `--stdin-filename NAZWA -` | kod ze standardowego wejścia |
| `--extension ipy:ipynb` | mapowanie rozszerzeń |
| `--exclude`, `--extend-exclude`, `--force-exclude` | wybór plików; `--force-exclude` także dla ścieżek podanych wprost |
| `-n`, `--cache-dir` | pamięć podręczna |
| `-w` | ponowny przebieg po każdej zmianie pliku |

## `ruff format`

`--check` (kod 1, gdy plik wymaga formatowania), `--diff`, `--range L:K-L:K` (tylko fragment pliku),
`--line-length N`, `--target-version`, `--preview`, te same opcje wyboru plików i pamięci podręcznej.
Wyłączenia w kodzie: `# fmt: skip` (instrukcja), `# fmt: off` / `# fmt: on` (blok).
`skip-magic-trailing-comma = true` w `[tool.ruff.format]` wyłącza rozbijanie list po końcowym przecinku.

## Domyślny zestaw i rodziny reguł

Bez konfiguracji 0.16.7 włącza 413 reguł z wielu rodzin (m.in. `F`, `UP`, `B`, `PYI`, `RUF`,
`PLE`, `SIM`, `C4`, `I001`, `E711`, `E722`). Poza domyślnymi zostają m.in. `E501` (długość wiersza),
`S101` (`assert`), `D` (docstringi), `ANN` (adnotacje). Sprawdź: `ruff check --show-settings PLIK`.

| Prefiks | Źródło | Co sprawdza |
|---|---|---|
| `F` | pyflakes | nieużywane importy i zmienne, niezdefiniowane nazwy |
| `E`, `W` | pycodestyle | styl PEP 8, długość wiersza |
| `I` | isort | kolejność i grupy importów |
| `UP` | pyupgrade | składnia nowszego Pythona (`list[int]`, `X | None`, f-stringi) |
| `B` | bugbear | pułapki zachowania (mutowalne argumenty domyślne) |
| `SIM`, `C4` | simplify, comprehensions | uproszczenia |
| `S` | bandit | podstawowe wzorce bezpieczeństwa |
| `N` | pep8-naming | konwencje nazw |
| `PL` | pylint (podzbiór) | złożoność, liczba argumentów |
| `D` | pydocstyle | docstringi |
| `ANN` | flake8-annotations | adnotacje typów |
| `PT` | pytest-style | styl testów |
| `RUF` | własne ruff | m.in. `RUF100` zbędne `noqa` |

Rodziny dokładaj pojedynczo, w osobnych commitach. Kod wygenerowany (migracje, `*_pb2.py`) wykluczaj
w `extend-exclude`, nie przez `ignore`.

## Wzorzec `pyproject.toml`

```toml
[tool.ruff]
line-length = 100
extend-exclude = ["migrations", "build", "*_pb2.py"]

[tool.ruff.lint]
extend-select = ["E501", "N", "S", "PT"]
ignore = []

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]
"__init__.py" = ["F401"]

[tool.ruff.lint.isort]
known-first-party = ["sklep"]

[tool.ruff.format]
docstring-code-format = true
```

Wersję Pythona bierz z `requires-python` w `[project]`; `target-version` tylko, gdy projekt go nie ma.
W monorepo i układzie `src/` ustaw `src = ["src"]`, żeby isort rozpoznał własne pakiety. Konfigurację
dziedziczoną wskazuje `extend = "../ruff.toml"`, minimalną wersję programu `required-version = ">=0.16"`.

## Migracja z flake8, isort i black

1. Przenieś kody z `.flake8` / `setup.cfg` do `[tool.ruff.lint]` — kody E/W/F są identyczne, wtyczki
   flake8 odpowiadają rodzinom (`flake8-bugbear` → `B`).
2. `black` zastępuje `ruff format` (zgodność ponad 99%), `isort` — `ruff check --select I --fix`.
3. Jednorazowo `ruff check --fix . && ruff format .` w osobnym commicie, potem usuń stare narzędzia
   z zależności deweloperskich i haków.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ruff` · danaco-id-0856 · plik `references/opcje-i-konfiguracja.md`
