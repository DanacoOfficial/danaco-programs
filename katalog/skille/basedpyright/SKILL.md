---
name: basedpyright
description: "basedpyright 1.40.1 (fork pyright 1.40.1) — statyczna kontrola typów Pythona ostrzejsza niż pyright: domyślny tryb recommended zgłasza Any, nieznane typy, brak adnotacji, nieużyty wynik wywołania i przestarzałą składnię; ostrzeżenia też dają kod wyjścia 1; komunikaty po polsku (LANG=pl_PL), JSON, raport GitLab, baseline istniejących błędów, kompletność typów pakietu (--verifytypes), serwer LSP. Na serwerze Danaco `pyright` i `pyright-langserver` to dowiązania do tych samych plików co `basedpyright` i `basedpyright-langserver` — jeden program, nie dwa. Sięgaj po ten skill przy „sprawdź typy w projekcie Pythona (type check) ostrzej niż mypy”, „wykryj Any, nieznane typy i brak adnotacji w nowym kodzie”, „zapisz baseline istniejących błędów typów przed porządkami (--writebaseline)”, „skrypt albo CI woła pyright”, „LSP dla Pythona (definicje, odwołania)”, „basedpyright czy mypy”."
---

# basedpyright 1.40.1 — kontrola typów Pythona z ostrzejszymi regułami

basedpyright to rozwidlenie pyright (silnik Pylance) rozwijane przez społeczność: ten sam analizator
w TypeScript uruchamiany na Node.js, z dodatkowymi regułami (`reportAny`, `reportExplicitAny`,
`reportUnusedCallResult`, `reportImplicitOverride`…), trybami `recommended` i `all`, plikiem baseline
i raportem GitLab. Na serwerze Danaco działa lokalnie, bez sieci (typeshed jest w pakiecie).

## 1. Do czego służy i kiedy go używać

- **Błędy typów przed uruchomieniem**: zły typ zwracany, `None` przekazane tam, gdzie wymagany jest
  obiekt, zły argument — sprawdzone: `len()` na `str | None` dało `error … Protokół „None” jest niezgodny
  z protokołem „Sized”`.
- **Miejsca, gdzie typowanie się urywa**: `Any`, nieznane typy parametrów i zmiennych, brak adnotacji
  (tryb domyślny `recommended` zgłasza je jako ostrzeżenia, które i tak dają kod wyjścia 1).
- **Stopniowe porządki w starym kodzie**: `--writebaseline` zapisuje istniejące błędy, a kolejne
  przebiegi zgłaszają tylko nowe (przepis 5).
- **Jakość typów biblioteki**: `--verifytypes PAKIET` — odsetek publicznych symboli ze znanym typem.
- **Edytor i agent przez LSP**: `basedpyright-langserver --stdio` — diagnostyka, definicje, odwołania,
  zmiana nazwy, podpowiedzi.

### basedpyright a mypy (oba są na serwerze)

| Cecha | basedpyright 1.40.1 | mypy 2.3.1 |
|---|---|---|
| Polecenie | `basedpyright` (Node, `/danaco-nexus/danaco-programs/kod/node/bin`) | `mypy`, `dmypy` (środowisko `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia`) |
| Ten sam plik, ustawienia domyślne | 3 błędy + 14 ostrzeżeń (Any, nieznane typy, brak adnotacji, nieużyty wynik, `Optional`) | 3 błędy (tylko typ zwracany i argument) |
| Ten sam plik, tryb ostry | `strict`: 8 błędów; `all`: 16 błędów | `--strict`: 5 błędów (m.in. `no-untyped-def`, `no-any-return`) |
| Funkcje bez adnotacji | analizuje ich wnętrze i zgłasza nieznane typy | domyślnie nie sprawdza ich ciała |
| `# type: ignore` | domyślnie **ignorowany** (błąd zostaje) — działa `# pyright: ignore[reguła]` | działa |
| Język komunikatów | wg `LANG` (pl_PL → po polsku; reguły basedpyright jak `reportAny` po angielsku) | angielski |
| Pamięć podręczna | brak | `.mypy_cache` w katalogu projektu (zmień `--cache-dir`) |
| Użycie w `bramka` | nie | opcjonalnie (`[python] mypy = true` albo `BRAMKA_MYPY=1`) |

Wybierz **jedno** narzędzie na projekt. Rejestr wprost zaleca: gdy projekt ma już konfigurację mypy,
nie dokładaj basedpyright — dwa sprawdzacze dają sprzeczne wyniki i podwójne komentarze wyciszające.

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Projekt z konfiguracją mypy albo bramka z `mypy = true` | `mypy` |
| Bardzo duże repozytorium, liczy się czas | `pyrefly` 1.3.1 (Meta, Rust) |
| Styl, importy, typowe błędy składniowe, formatowanie | `ruff` 0.16.7 |
| Zachowanie w czasie działania | testy (`pytest` przez `bramka`) |
| Kod bez adnotacji, którego nie zamierzasz typować | `ruff` — basedpyright da setki ostrzeżeń o nieznanych typach |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| `basedpyright` | `/danaco-nexus/danaco-programs/kod/node/bin/basedpyright` → `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/basedpyright/index.js` |
| `pyright` | `/danaco-nexus/danaco-programs/kod/node/bin/pyright` → **ten sam** `…/basedpyright/index.js` (nie pyright Microsoftu) |
| `basedpyright-langserver`, `pyright-langserver` | oba → `…/basedpyright/langserver.index.js` |
| Wersja | `basedpyright --version` → `basedpyright 1.40.1` / `based on pyright 1.40.1` |
| Node.js | `node` v26.8.2 z `/danaco-nexus/danaco-programs/kod/node/bin` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`: wpisy `basedpyright`, `basedpyright-langserver`, `pyright`, `pyright-langserver` (wszystkie `skill: basedpyright`); wywołanie: `basedpyright --pythonpath .venv/bin/python src/` |
| Konfiguracja projektu | `pyrightconfig.json` albo `[tool.basedpyright]` w `pyproject.toml` (w katalogu projektu), `-p PLIK` wskazuje inny plik |
| Baseline | `.basedpyright/baseline.json` w katalogu projektu (albo `--baselinefile`) |
| Stuby | `--createstub PAKIET` zapisuje do `typings/PAKIET/*.pyi` w katalogu bieżącym |

## 3. Pliki tymczasowe i pamięć podręczna

- basedpyright nie ma pamięci podręcznej i przy zwykłym sprawdzaniu niczego nie zapisuje (sprawdzone:
  po analizie modułu bramki w jego katalogu nie przybył żaden plik). Pliki powstają tylko na żądanie:
  `--writebaseline` (`.basedpyright/baseline.json`), `--createstub` (`typings/`), `--gitlabcodequality PLIK`.
- Wyniki JSON i raporty zapisuj do `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`) albo katalogu artefaktów
  CI, nie do źródeł.
- Konfigurację do jednorazowej próby (np. inny tryb) połóż w `$TMPDIR` i wskaż `-p "$TMPDIR/standard.json"` —
  nie trzeba dopisywać plików do cudzego repozytorium (przepis 11).
- mypy (dla porównań) pisze `.mypy_cache` w katalogu bieżącym — uruchamiaj go z `--cache-dir "$TMPDIR/mypy-cache"`.
- Katalogów projektu nie twórz w `~`; próby w `$TMPDIR`.

## 4. Przegląd opcji i podkomend

| Opcja | Działanie (z `--help` 1.40.1 i prób) |
|---|---|
| `PLIKI/KATALOGI…` | co sprawdzić (domyślnie wg konfiguracji projektu) |
| `-` | czyta **listę plików** ze stdin (nie kod!) |
| `--outputjson` | JSON: `summary` (`filesAnalyzed`, `errorCount`, `warningCount`, `timeInSec`) i `generalDiagnostics` (`file`, `severity`, `rule`, `message`, `range` — linie od 0) |
| `--level error\|warning` | minimalny poziom zgłoszeń; `--level error` ukrywa ostrzeżenia i nie liczy ich do kodu wyjścia |
| `--warnings` | kod 1 także przy ostrzeżeniach (w basedpyright to już zachowanie domyślne) |
| `--writebaseline`, `--baselinefile PLIK` | zapis i użycie pliku bazowego |
| `--gitlabcodequality PLIK` | raport Code Quality dla GitLab CI |
| `-p, --project PLIK\|KATALOG` | plik konfiguracji |
| `--pythonpath PYTHON`, `-v, --venvpath KATALOG` | interpreter/środowisko do rozwiązywania importów |
| `--pythonversion X.Y`, `--pythonplatform Linux\|…` | docelowa wersja i platforma |
| `--skipunannotated` | pomija analizę funkcji bez adnotacji |
| `--threads [N]` | analiza wielowątkowa |
| `--verifytypes PAKIET` (+ `--ignoreexternal`) | kompletność typów pakietu z `py.typed` |
| `--createstub PAKIET` | szkielety `.pyi` |
| `--dependencies`, `--stats`, `--verbose` | zależności importów, **statystyki wydajności** (nie pokrycia typami), szczegóły |
| `-w, --watch` | tryb czuwania |
| `-t, --typeshedpath` | własny typeshed |

Tryby (`typeCheckingMode`) zmierzone na tym samym pliku próbnym: `off` 0/0, `basic` 2/0, `standard` 2/0,
`strict` 8/0, `recommended` (domyślny) 2/14, `all` 16/0 (błędy/ostrzeżenia). W `recommended` większość
reguł ma wagę ostrzeżenia, w `all` — błędu.

Kody wyjścia: `0` — brak zgłoszeń (albo tylko poniżej `--level`); `1` — błędy **lub ostrzeżenia**.

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/basedpyright` na pliku `pakiet/przyklad.py`:

```python
import json
from typing import Any, Optional

def zly_typ(x: int) -> str:
    return x

def dlugosc(tekst: Optional[str]) -> int:
    return len(tekst)

def bez_adnotacji(a, b):
    return a + b

def wczytaj(sciezka: str) -> dict[str, int]:
    with open(sciezka) as f:
        dane = json.load(f)
    return dane

def dowolny(obiekt: Any) -> None:
    obiekt.metoda()

def licz(elementy: list[int]) -> int:
    sorted(elementy)
    return sum(elementy)
```

### Przepis 1. Pierwsze sprawdzenie i kod wyjścia

```bash
basedpyright pakiet; echo $?
```

Wynik (0,40 s): `2 errors, 14 warnings, 0 notes`, kod 1. Błędy: `Nie można przypisać typu „int” do zwracanego
typu „str” (reportReturnType)` i argument `str | None` do `len` (`reportArgumentType`). Ostrzeżenia:
`Ten typ jest przestarzały dla języka Python w wersji 3.10; zamiast tego użyj „| None”` (`reportDeprecated`),
`Typ parametru „a” jest nieznany` (`reportUnknownParameterType`), `Brak adnotacji typu dla parametru „a”`
(`reportMissingParameterType`), `Type of "dane" is Any` i `Return type is Any` (`reportAny`),
``Type `Any` is not allowed`` (`reportExplicitAny`), `Wynik wyrażenia wywołania jest typu „list[int]” i nie
jest używany` (`reportUnusedCallResult`). Plik z samymi ostrzeżeniami też kończy się kodem 1.

### Przepis 2. Język komunikatów

```bash
basedpyright pakiet | head -3              # po polsku (LANG=pl_PL.UTF-8 w sesjach serwera)
LANG=C LC_ALL=C basedpyright pakiet | head -3    # po angielsku
```

Komunikaty pyright są tłumaczone według `LANG`; reguły dodane przez basedpyright (`reportAny`,
`reportExplicitAny`) zostają po angielsku. Nazwy reguł w nawiasach są zawsze angielskie — po nich szukaj
w dokumentacji i konfiguracji. Do porównań z wynikami z internetu uruchamiaj z `LANG=C`.

### Przepis 3. JSON i zestawienie według reguł

```bash
basedpyright --outputjson pakiet | jq -c '.summary'
basedpyright --outputjson pakiet | jq -c '[.generalDiagnostics[].rule] | group_by(.) | map({(.[0]): length}) | add'
```

Wynik: `{"filesAnalyzed":1,"errorCount":2,"warningCount":14,"informationCount":0,"timeInSec":0.226}` oraz
`{"reportAny":4,"reportArgumentType":1,"reportDeprecated":2,"reportExplicitAny":1,"reportMissingParameterType":2,
"reportReturnType":1,"reportUnknownParameterType":3,"reportUnknownVariableType":1,"reportUnusedCallResult":1}`.
Pole `range.start.line` liczy od 0 (linia 1 w pliku to `0`). JSON jest dobry do śledzenia trendu
„liczba `reportAny` w module” między wersjami.

### Przepis 4. Tryb sprawdzania w konfiguracji

```toml
# pyproject.toml
[tool.basedpyright]
pythonVersion = "3.13"
typeCheckingMode = "recommended"
reportMissingModuleSource = "warning"
```

```bash
for m in off basic standard strict recommended all; do
  printf '{ "typeCheckingMode": "%s" }\n' $m > pyrightconfig.json
  printf "%-12s " $m; basedpyright --outputjson pakiet | jq -c '.summary | {errorCount, warningCount}'
done; rm pyrightconfig.json
```

Wynik: tabela z sekcji 4 (od `off` 0/0 do `all` 16/0). Na module bramki (13 plików) `recommended` dał
85 błędów i 1 582 ostrzeżenia, a `standard` — 29 błędów i 0 ostrzeżeń. Dla istniejącego kodu zaczynaj od
`standard` (to odpowiednik łagodności pyright/Pylance), dla nowego — `recommended`. Pojedynczą regułę
zmieniasz wpisem `nazwaReguły = "error" | "warning" | "none"` (sprawdzone: `reportMissingModuleSource`
z błędu na ostrzeżenie).

### Przepis 5. Baseline — porządki bez blokowania pracy

```bash
basedpyright --writebaseline pakiet        # zapis .basedpyright/baseline.json
printf '\n\ndef nowy(x: int) -> str:\n    return x\n' >> pakiet/przyklad.py
basedpyright pakiet                        # 1 error, 0 warnings — tylko nowy błąd
```

Po zapisaniu baseline 16 dotychczasowych zgłoszeń zniknęło z wyniku, a nowa funkcja z błędem dała
`1 error` (linia 33, `reportReturnType`). Plik `.basedpyright/baseline.json` dodaj do repozytorium;
po naprawie starych błędów odśwież go ponownym `--writebaseline`. Uwaga przy innych próbach w tym samym
katalogu: baseline ukrywa stare zgłoszenia, więc porównania trybów rób w katalogu bez niego.

### Przepis 6. Importy bibliotek: `--pythonpath`

```bash
printf 'import requests\n\n\ndef pobierz(url: str) -> int:\n    return requests.get(url, timeout=5).status_code\n' > klient.py
basedpyright klient.py
# error: Nie można rozpoznać importu „requests” ze źródła (reportMissingModuleSource)
basedpyright --pythonpath /danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python klient.py
# 0 errors, 0 warnings, 0 notes
```

Bez `--pythonpath` basedpyright szuka pakietów w `python3` z PATH — w sesjach serwera to środowisko
`narzedzia`, w którym nie ma `requests` (są tylko stuby z typeshed, stąd `reportMissingModuleSource`).
Zawsze wskazuj interpreter środowiska projektu (`.venv/bin/python`), jak w wywołaniu z rejestru.

### Przepis 7. Wyciszanie pojedynczych zgłoszeń

```python
def a(x: int) -> str:
    return x  # pyright: ignore[reportReturnType]     ← wyciszone
def b(x: int) -> str:
    return x  # type: ignore                           ← NIE działa: błąd zostaje
def c(x: int) -> int:
    return x  # pyright: ignore[reportReturnType]     ← ostrzeżenie: niepotrzebne wyciszenie
```

Wynik: `1 error` (funkcja `b`) i `Niepotrzebna reguła „# pyright: ignore”: „reportReturnType”
(reportUnnecessaryTypeIgnoreComment)`. basedpyright domyślnie nie honoruje `# type: ignore` (to zachowanie
zgodne z mypy trzeba włączyć `enableTypeIgnoreComments = true`) i pilnuje, żeby wyciszenia nie zostawały
po naprawie. Zawsze podawaj nazwę reguły w nawiasie.

### Przepis 8. Porównanie z mypy na tym samym pliku

```bash
mypy --cache-dir "$TMPDIR/mypy-cache" pakiet/przyklad.py
mypy --strict --cache-dir "$TMPDIR/mypy-cache" pakiet/przyklad.py
```

Wynik mypy: domyślnie 3 błędy (`Incompatible return value type`, `Argument 1 to "len" has incompatible
type "str | None"`, i drugi zwracany typ), z `--strict` 5 (dochodzą `Function is missing a type annotation
[no-untyped-def]` i `Returning Any from function declared to return "dict[str, int]" [no-any-return]`).
basedpyright w trybie domyślnym widzi to samo plus Any, nieznane typy i nieużyty wynik wywołania.

### Przepis 9. Kompletność typów pakietu

```bash
basedpyright --pythonpath /danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python --verifytypes dotenv
```

Wynik (0,6 s): `Symbols exported by "dotenv": 107`, `Type completeness score: 83.2%`. Przydatne przed
wyborem biblioteki i dla własnych pakietów z `py.typed` (np. próg w CI dla publikowanego SDK).

### Przepis 10. Serwer LSP

```bash
m='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":null,"rootUri":null,"capabilities":{}}}'
{ printf 'Content-Length: %d\r\n\r\n%s' ${#m} "$m"; sleep 5; } | timeout 9 basedpyright-langserver --stdio \
  | grep -o '"completionProvider"\|"inlayHintProvider"\|"renameProvider"'
```

Odpowiedź `initialize` zawiera m.in. `completionProvider`, `inlayHintProvider`, `renameProvider`. Bez
opcji transportu (`--stdio`, `--node-ipc`, `--socket=PORT`) serwer kończy się błędem `Connection input stream
is not set` — do jednorazowej kontroli używaj `basedpyright`, nie `-langserver`.

### Przepis 11. Jednorazowa konfiguracja spoza repozytorium

```bash
printf '{ "typeCheckingMode": "standard" }\n' > "$TMPDIR/standard.json"
cd /danaco-nexus/danaco-programs/kod/bramka
basedpyright -p "$TMPDIR/standard.json" --pythonpath srodowisko/bin/python --outputjson bramka | jq -c '.summary'
```

Wynik: `{"filesAnalyzed":13,"errorCount":29,"warningCount":0,…}` w 1,96 s, bez zapisywania czegokolwiek
w katalogu bramki. Tak sprawdzisz cudzy projekt w innym trybie niż jego domyślny.

### Przepis 12. Lista plików ze stdin, raport GitLab, stuby

```bash
printf '%s\n' proj2/przyklad.py ign/ign.py | basedpyright -            # 4 errors, 15 warnings
echo 'x: int = "a"' | basedpyright -          # File or directory "file:///x%3A/" does not exist
basedpyright --gitlabcodequality "$TMPDIR/gl.json" przyklad.py; jq length "$TMPDIR/gl.json"   # 17
basedpyright --pythonpath /danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza/bin/python --createstub requests
```

`-` przyjmuje ścieżki plików (np. z `git diff --name-only`), a nie kod. Raport GitLab to tablica wpisów
(17 = wszystkie zgłoszenia) z polami `severity` i `location` (ścieżka, linia). `--createstub requests`
zapisał `typings/requests/__init__.pyi`, `adapters.pyi`, `_types.pyi`… w katalogu bieżącym — uruchamiaj go
w katalogu projektu, nie w `~`.

## 6. Integracja z innymi programami serwera

- **`bramka`** nie uruchamia basedpyright (brak odwołań w `/danaco-nexus/danaco-programs/kod/bramka/bramka/*.py`). Dla
  Pythona bramka robi: `pytest` dotkniętych testów, `ruff check` zmienionych plików i — opcjonalnie —
  `mypy --cache-dir <pamięć bramki>/mypy .` na całym projekcie, gdy w `.bramka.toml` jest
  `[python] mypy = true` albo ustawiono `BRAMKA_MYPY=1`. Projekt, który wybrał basedpyright, uruchamia
  go obok bramki: w haku (`lefthook`) i w CI. Nie włączaj wtedy `mypy` w bramce — dwa sprawdzacze typów
  na jednym kodzie.
- **Zmienione pliki**: `git diff --name-only --diff-filter=d HEAD -- '*.py' | basedpyright -` — typy tylko
  tam, gdzie była zmiana (przy baseline w repozytorium wynik i tak dotyczy tylko nowych zgłoszeń).
- **`lefthook`**: krok `basedpyright` w `pre-push` (pełny projekt trwa sekundy); **CI**: `--outputjson`
  albo `--gitlabcodequality`.
- **`ruff`**: styl i importy przed typami (`ruff check` → `basedpyright` → testy); `ruff` nie zastępuje
  kontroli typów, basedpyright — lintera.
- **Edytory i agenci LSP**: `basedpyright-langserver --stdio` (albo `pyright-langserver` — ten sam plik).
- **`pyrefly`**: alternatywny, szybszy sprawdzacz dla bardzo dużych repozytoriów.

## 7. Wydajność

| Pomiar (29.09.2026, load average 14–27) | Wynik |
|---|---|
| jeden plik próbny | 0,23 s analizy (`timeInSec`), 0,37–0,40 s łącznie |
| moduł bramki, 13 plików, `recommended` | 2,25 s, 283 MB RAM; `--threads 4` — 1,81 s |
| ten sam moduł, `standard` (`-p`) | 1,96 s |
| `--verifytypes dotenv` (107 symboli) | 0,6 s |
| `--createstub requests` | 2,5 s |

- Start Node i wczytanie typeshed to stała część kosztu (ok. 0,3 s); na dużych projektach dominuje
  analiza — `--threads N` ją równolegli.
- Tryb `recommended` na nieotypowanym kodzie daje tysiące zgłoszeń — czas się nie zmienia, ale wynik jest
  nieczytelny; zacznij od `standard` + baseline.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Kod wyjścia 1 mimo `0 errors` | ostrzeżenia też dają 1 | `--level error`, gdy bramka ma reagować tylko na błędy |
| `Nie można rozpoznać importu „X” ze źródła (reportMissingModuleSource)` / `reportMissingImports` | brak pakietu w interpreterze używanym przez basedpyright | `--pythonpath .venv/bin/python` albo `venvPath`/`venv` w konfiguracji |
| `# type: ignore` nie wycisza błędu | basedpyright go domyślnie pomija | `# pyright: ignore[reguła]` albo `enableTypeIgnoreComments = true` w `[tool.basedpyright]` (sprawdzone: błąd znika) |
| `reportUnnecessaryTypeIgnoreComment` | wyciszenie po naprawionym błędzie | usuń komentarz |
| Setki ostrzeżeń `reportUnknown…`, `reportAny` w starym kodzie | tryb `recommended` | `standard` + `--writebaseline`, potem stopniowo ostrzej |
| Stare błędy „zniknęły” | w katalogu jest `.basedpyright/baseline.json` | to celowe; pełny obraz: `--baselinefile` do pustego pliku albo usuń baseline w kopii |
| `File or directory "file:///…" does not exist` przy `-` | na stdin podano kod zamiast listy plików | zapisz kod do pliku w `$TMPDIR` |
| `Connection input stream is not set` | `-langserver` bez `--stdio` | `--stdio` albo zwykłe `basedpyright` |
| Różne wyniki `pyright` i mypy w CI | dwa różne sprawdzacze | jeden sprawdzacz na projekt; `pyright` na serwerze to basedpyright |
| Linie w JSON przesunięte o 1 | `range` liczone od 0 | dodaj 1 przy raportowaniu |
| Komunikaty po polsku utrudniają szukanie w sieci | `LANG=pl_PL.UTF-8` | `LANG=C LC_ALL=C basedpyright …` |

## 9. Checklista

- [ ] Projekt ma jeden sprawdzacz typów (basedpyright albo mypy), zapisany w konfiguracji.
- [ ] `typeCheckingMode` ustawiony jawnie (`standard` dla starego kodu, `recommended` dla nowego).
- [ ] `--pythonpath` wskazuje interpreter projektu; brak `reportMissingImports`/`reportMissingModuleSource`.
- [ ] Wyciszenia tylko `# pyright: ignore[reguła]`, bez niepotrzebnych.
- [ ] Istniejące błędy w baseline (`.basedpyright/baseline.json` w repozytorium), nowe blokują.
- [ ] W CI i hakach kod wyjścia obsłużony świadomie (`--level error` albo pełny kod 1).
- [ ] Obok bramki: `bramka` dla testów i ruff, basedpyright w haku/CI; `mypy` w bramce wyłączony.
- [ ] Wyniki JSON/raporty w `$TMPDIR` lub artefaktach CI, nie w źródłach.

## 10. Ścieżka nauki

1. **Pierwszy przebieg.** Przepisy 1–3 na pliku próbnym: przeczytaj każdy komunikat, znajdź regułę
   w nawiasie, policz zgłoszenia według reguł w JSON.
2. **Tryby.** Przepis 4: przejdź przez `off`…`all`, zapisz, co dochodzi w każdym trybie; ustaw regułę
   `reportMissingModuleSource` na ostrzeżenie w `pyproject.toml`.
3. **Środowisko.** Przepis 6: rozwiąż importy przez `--pythonpath`, zrozum różnicę między stubami typeshed
   a zainstalowanym pakietem.
4. **Porównanie.** Przepis 8: ten sam kod w mypy domyślnym i `--strict`; wybierz narzędzie dla projektu
   i uzasadnij wybór (tabela z sekcji 1).
5. **Porządki w starym kodzie.** Przepisy 5, 7 i 11: baseline, wyciszenia z nazwą reguły, `standard` przez
   `-p` na cudzym module; zaplanuj przejście do `recommended`.
6. **Automatyzacja.** Przepisy 9, 10 i 12: kompletność typów pakietu, LSP, lista zmienionych plików ze
   stdin, raport GitLab; hak `lefthook` z basedpyright obok `bramka`.

## 11. Licencja

basedpyright — licencja MIT (`/danaco-nexus/danaco-programs/kod/node/lib/node_modules/basedpyright/LICENSE.txt`,
pole `license` w `package.json`); dołączony typeshed ma własne licencje (Apache-2.0 i MIT — informacja
z projektu typeshed, niesprawdzana na serwerze).
