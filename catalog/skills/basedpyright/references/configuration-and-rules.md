---
skill: basedpyright
danaco-id: danaco-id-0634
program: basedpyright
plik: references/configuration-and-rules.md
temat: "Opcje wiersza poleceń basedpyright 1.40.1, klucze konfiguracji, tryby i najważniejsze reguły, przejście z mypy"
---

# Opcje, konfiguracja i reguły basedpyright

## Kiedy czytać ten plik

Czytaj, gdy piszesz sekcję `[tool.basedpyright]` od zera, dobierasz wagę pojedynczych reguł,
potrzebujesz opcji spoza przepisów w `SKILL.md` albo przenosisz projekt z mypy.

## Opcje wiersza poleceń (z `basedpyright --help` 1.40.1)

| Opcja | Działanie |
|---|---|
| `PLIKI/KATALOGI…` | co sprawdzić; bez argumentów — `include` z konfiguracji |
| `-` | czyta ze stdin listę ścieżek plików (nie kod) |
| `-p, --project PLIK\|KATALOG` | plik konfiguracji albo katalog z nim |
| `--pythonpath PYTHON` | interpreter, z którego biorą się `site-packages` |
| `-v, --venvpath KATALOG` | katalog z wirtualnymi środowiskami (z `venv` w konfiguracji) |
| `--pythonversion X.Y`, `--pythonplatform Linux` | docelowa wersja i platforma (gałęzie `sys.version_info`) |
| `--outputjson` | JSON: `summary` (`filesAnalyzed`, `errorCount`, `warningCount`, `timeInSec`) i `generalDiagnostics` (`file`, `severity`, `rule`, `message`, `range` od 0) |
| `--gitlabcodequality PLIK` | raport GitLab Code Quality |
| `--level error\|warning` | najniższy zgłaszany poziom; wpływa też na kod wyjścia |
| `--warnings` | kod 1 przy ostrzeżeniach (w basedpyright i tak domyślnie) |
| `--writebaseline`, `--baselinefile PLIK` | zapis i wskazanie pliku baseline |
| `--skipunannotated` | pomija wnętrze funkcji bez adnotacji |
| `--threads [N]` | analiza równoległa |
| `--verifytypes PAKIET`, `--ignoreexternal` | kompletność typów pakietu z `py.typed` (interpreter z PATH) |
| `--createstub PAKIET` | szkielety `.pyi` w `typings/PAKIET/` katalogu bieżącego |
| `--dependencies`, `--stats`, `--verbose` | zależności importów, statystyki czasu, źródło konfiguracji i ścieżki |
| `-w, --watch` | tryb czuwania |
| `-t, --typeshedpath KATALOG` | własny typeshed |

## Wzorzec konfiguracji

```toml
[tool.basedpyright]
include = ["src", "tests"]
exclude = ["**/migrations", "build"]
pythonVersion = "3.12"
venvPath = "."
venv = ".venv"
typeCheckingMode = "standard"      # stary kod; nowy: "recommended" albo "strict"
reportMissingModuleSource = "warning"
reportUnnecessaryTypeIgnoreComment = "error"
reportImplicitOverride = "none"

[[tool.basedpyright.executionEnvironments]]
root = "tests"
reportPrivateUsage = "none"
```

Klucze są w camelCase. Waga reguły: `"error"`, `"warning"`, `"information"`, `"hint"`, `"none"`,
także `true`/`false`. `[tool.pyright]` też jest czytane (sprawdzone: `typeCheckingMode = "strict"`
z tej sekcji dał 8 błędów), ale w nowym projekcie używaj `[tool.basedpyright]`. `pyrightconfig.json`
ma pierwszeństwo przed `pyproject.toml` w tym samym katalogu.

## Tryby

| Tryb | Charakter |
|---|---|
| `off` | wyłącza zgłoszenia poza składnią |
| `basic` | łagodny, odpowiednik domyślnego pyright z dawnych lat |
| `standard` | domyślny tryb pyright/Pylance; `# type: ignore` działa |
| `strict` | wymaga adnotacji i znanych typów; zgłoszenia jako błędy |
| `recommended` | domyślny w basedpyright: prawie wszystkie reguły, większość jako ostrzeżenia, `# type: ignore` wyłączone |
| `all` | wszystkie reguły jako błędy |

Tryb na plik: komentarz `# pyright: strict` albo `# pyright: basic` w pierwszych wierszach pliku.

## Najczęstsze reguły i jak je czytać

| Reguła | Znaczenie | Typowa naprawa |
|---|---|---|
| `reportReturnType` | zwracany typ niezgodny z adnotacją | popraw zwracaną wartość albo adnotację |
| `reportArgumentType` | argument złego typu (np. `str \| None` do `len`) | zawężenie `if x is not None:` |
| `reportOptionalMemberAccess` | atrybut na wartości, która może być `None` | zawężenie albo wczesny `return` |
| `reportAttributeAccessIssue` | nieznany atrybut | literówka, brak w klasie, zły typ |
| `reportMissingImports` | importu nie ma w interpreterze | `--pythonpath`, `venv` |
| `reportMissingModuleSource` | są tylko stuby (typeshed), brak pakietu | jak wyżej albo waga `warning` |
| `reportMissingTypeStubs` | pakiet bez typów | stuby (`--createstub`), pakiet `types-…` |
| `reportUnknownParameterType`, `reportUnknownVariableType`, `reportUnknownMemberType` | typ nieznany (brak adnotacji w łańcuchu) | adnotacje, `cast` w miejscu wejścia danych |
| `reportAny`, `reportExplicitAny` | wartość lub adnotacja `Any` | `object`, `TypedDict`, generyki |
| `reportUnusedCallResult` | wynik wywołania porzucony | przypisz do `_` albo usuń wywołanie |
| `reportImplicitOverride` | nadpisanie bez `@override` | `from typing import override` |
| `reportDeprecated` | przestarzała składnia (`Optional`, `List`) | `X \| None`, `list[int]`; `ruff check --select UP --fix` |
| `reportUnnecessaryTypeIgnoreComment` | wyciszenie bez błędu | usuń komentarz |
| `reportPrivateUsage` | użycie `_nazwa` spoza modułu | publiczny interfejs albo wyłączenie w testach |

## Przejście z mypy

| mypy | basedpyright |
|---|---|
| `strict = true` | `typeCheckingMode = "strict"` |
| `ignore_missing_imports = true` | `reportMissingImports = "none"` (lepiej naprawić środowisko) |
| `disallow_untyped_defs` | `reportMissingParameterType`, `reportUnknownParameterType` |
| `warn_unused_ignores` | `reportUnnecessaryTypeIgnoreComment` |
| `[[tool.mypy.overrides]] module = …` | `executionEnvironments` (po katalogach) albo komentarz w pliku |
| `# type: ignore[kod]` | `# pyright: ignore[reguła]` |
| `--python-executable` | `--pythonpath` |

Wtyczek mypy (Django, pydantic v1) basedpyright nie ma; pydantic v2 i dataclasses działają bez nich.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `basedpyright` · danaco-id-0634 · plik `references/configuration-and-rules.md`
