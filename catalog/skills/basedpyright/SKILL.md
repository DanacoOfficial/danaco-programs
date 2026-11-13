---
name: basedpyright
description: "Sprawdza statycznie typy kodu Pythona (basedpyright 1.40.1, rozwidlenie pyright 1.40.1 na Node.js): tryby od off do all, domyślny recommended zgłasza też Any, nieznane typy, brak adnotacji i nieużyty wynik wywołania; baseline istniejących błędów, raport JSON i GitLab Code Quality, kompletność typów pakietu --verifytypes. Na serwerze polecenie pyright to ten sam program. Używaj zawsze, gdy pada „sprawdź typy”, „type check”, „pyright”, „konfiguracja [tool.basedpyright] albo pyrightconfig.json”, „tryb strict”, „wprowadź typowanie do starego kodu”, „baseline błędów typów”, „typy w CI”, „ile typów brakuje w bibliotece”, także gdy użytkownik nie wymienia programu z nazwy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0634
  program: basedpyright
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.40.1"
---

# basedpyright

Analizator typów pyright (silnik Pylance) z dodatkowymi regułami (`reportAny`, `reportExplicitAny`,
`reportUnusedCallResult`, `reportImplicitOverride`), trybami `recommended` i `all`, plikiem baseline
i raportem GitLab. Działa offline: typeshed jest w pakiecie. Jeden przebieg na małym projekcie trwa
około sekundy, więc uruchamiaj go po każdej zmianie typów.

## 1. Kiedy basedpyright, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kontrola typów nowego projektu, najostrzejsze reguły, Any i brak adnotacji | `basedpyright` |
| projekt ma już `[tool.mypy]` albo `mypy.ini`, wtyczki mypy (Django, pydantic) | `mypy` |
| bardzo duże repozytorium, liczy się czas, migracja z mypy/pyright | `pyrefly` |
| diagnostyka, definicje i odwołania w edytorze lub agencie (LSP) | `basedpyright-langserver --stdio` |
| styl, nieużywane importy, sortowanie | `ruff` (nie sprawdza typów) |
| brakujące i nieużywane zależności w `pyproject.toml` | `deptry` |

Wybierz jeden sprawdzacz typów na projekt. Dwa dają sprzeczne wyniki i podwójne wyciszenia.

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/basedpyright` → `kod/node/lib/node_modules/basedpyright/index.js` (Node.js) |
| wersja | `basedpyright 1.40.1`, `based on pyright 1.40.1` |
| alias `pyright` | dowiązanie do **tego samego** `index.js` — to nie pyright Microsoftu, reguły i tryby są jak w basedpyright |
| alias `pyright-langserver` | ten sam plik co `basedpyright-langserver` (serwer LSP) |
| konfiguracja | `pyrightconfig.json` albo `[tool.basedpyright]` (też `[tool.pyright]`) w `pyproject.toml`; `-p PLIK` wskazuje inny |
| pamięć podręczna | brak; pliki powstają tylko na żądanie (`--writebaseline`, `--createstub`, `--gitlabcodequality`) |

Konfiguracji szuka w górę od katalogu bieżącego. W `$TMPDIR` konta `danaco-official` leży cudzy `pyproject.toml`:
uruchomiony w podkatalogu bez własnej konfiguracji basedpyright przyjmie `$TMPDIR` za korzeń projektu
(`--verbose` pokazuje `Loading pyproject.toml file at …/tmp/pyproject.toml`). Dlatego w katalogu pracy
zawsze połóż własny `pyrightconfig.json` (choćby `{}`) albo `pyproject.toml` z `[tool.basedpyright]`.

## 3. Zasady pracy

1. Ustaw tryb jawnie (`typeCheckingMode`). Na tym samym pliku próbnym: `off` 0/0, `basic` 2/0,
   `standard` 2/0, `strict` 8/0, `recommended` 2/14, `all` 16/0 (błędy/ostrzeżenia). Stary kod:
   `standard` + baseline; nowy kod: `recommended` albo `strict`.
2. Kod wyjścia 1 dają błędy **i ostrzeżenia**. Kontrola reagująca tylko na błędy: `--level error`
   (ostrzeżenia znikają z wyniku, kod 0).
3. Wskaż interpreter projektu: `--pythonpath .venv/bin/python` albo `venvPath`/`venv` w konfiguracji.
   Bez tego importy rozwiązuje `python3` z PATH (środowisko `narzedzia`).
4. Wyciszaj z nazwą reguły: `# pyright: ignore[reportReturnType]`. `# type: ignore` działa w `basic`,
   `standard` i `strict`, ale **nie** w `recommended` i `all` (tam `enableTypeIgnoreComments = false`).
5. Komunikaty są tłumaczone według `LANG` (sesje serwera: po polsku); reguły dodane przez basedpyright
   zostają po angielsku. Do parsowania używaj `--outputjson`, do szukania w sieci `LANG=C LC_ALL=C`.
6. `range.start.line` w JSON liczy od 0; w tekście i raporcie GitLab wiersze są od 1.

## 4. Przepisy

### Przepis 1: pierwsze sprawdzenie i kod wyjścia

```bash przepis
echo '{}' > pyrightconfig.json
cp "$SKILL_DIR/assets/przyklad.py" .
basedpyright przyklad.py || echo "kod=$?"
# oczekiwane: (reportReturnType)
# oczekiwane: (reportUnknownParameterType)
# oczekiwane: 2 errors, 14 warnings, 0 notes
# oczekiwane: kod=1
```

Pusty `pyrightconfig.json` odcina obcy `pyproject.toml` z katalogów nadrzędnych i daje tryb domyślny
`recommended`. Błędy to zły typ zwracany i `str | None` przekazane do `len`; ostrzeżenia to Any,
nieznane typy, brak adnotacji, `Optional` zamiast `X | None` i nieużyty wynik `sorted()`.

### Przepis 2: porównanie trybów w JSON

```bash przepis
cp "$SKILL_DIR/assets/przyklad.py" .
for m in basic standard strict recommended all; do
  printf '{ "typeCheckingMode": "%s" }\n' "$m" > pyrightconfig.json
  printf '%-12s ' "$m"; { basedpyright --outputjson przyklad.py || true; } | jq -c '.summary | {errorCount, warningCount}'
done
# oczekiwane: strict       {"errorCount":8,"warningCount":0}
# oczekiwane: recommended  {"errorCount":2,"warningCount":14}
```

Tak sprawdzisz, ile kosztuje przejście projektu na ostrzejszy tryb, zanim zmienisz konfigurację.

### Przepis 3: konfiguracja w pyproject.toml i wyciszenia

```bash przepis
printf '[project]\nname = "sklep"\nrequires-python = ">=3.12"\n\n[tool.basedpyright]\ninclude = ["src"]\ntypeCheckingMode = "standard"\nreportUnnecessaryTypeIgnoreComment = "error"\n' > pyproject.toml
mkdir -p src/sklep
printf 'def f(x: int) -> str:\n    return x  # type: ignore\n\n\ndef g(x: int) -> str:\n    return str(x)  # pyright: ignore[reportReturnType]\n' > src/sklep/a.py
basedpyright || echo "kod=$?"
sed -i 's/standard/recommended/' pyproject.toml
basedpyright | tail -1 || true
# oczekiwane: Niepotrzebna reguła „# pyright: ignore”: „reportReturnType”
# oczekiwane: 1 error, 0 warnings
# oczekiwane: 2 errors, 0 warnings
```

W `standard` `# type: ignore` wycisza błąd funkcji `f`; po przejściu na `recommended` ten sam
komentarz przestaje działać (drugi błąd). `reportUnnecessaryTypeIgnoreComment` pilnuje, żeby
wyciszenia nie zostawały po naprawie.

### Przepis 4: baseline — porządki w starym kodzie bez blokowania pracy

```bash przepis
echo '{"typeCheckingMode": "standard"}' > pyrightconfig.json
printf 'def stara(x: int) -> str:\n    return x\n' > stary.py
basedpyright --writebaseline stary.py > /dev/null || true
printf '\n\ndef nowa(x: int) -> str:\n    return x\n' >> stary.py
basedpyright stary.py || echo "kod=$?"
ls .basedpyright
# oczekiwane: stary.py:6:12 - error
# oczekiwane: 1 error, 0 warnings
# oczekiwane: baseline.json
```

`--writebaseline` zapisuje zastane zgłoszenia do `.basedpyright/baseline.json` (dodaj go do
repozytorium); kolejne przebiegi zgłaszają tylko nowe. Po naprawie starych błędów odśwież plik
ponownym `--writebaseline`. Porównania trybów rób w katalogu bez baseline, bo ten ukrywa zgłoszenia.

### Przepis 5: raport dla CI — reguły, poziom błędu, GitLab

```bash przepis
echo '{}' > pyrightconfig.json
cp "$SKILL_DIR/assets/przyklad.py" .
{ basedpyright --outputjson przyklad.py || true; } | jq -c '[.generalDiagnostics[].rule] | group_by(.) | map({(.[0]): length}) | add'
basedpyright --level error przyklad.py > wynik.txt || echo "kod=$?"
tail -1 wynik.txt
basedpyright --gitlabcodequality gl.json przyklad.py > /dev/null || true
jq length gl.json
# oczekiwane: "reportAny":4
# oczekiwane: kod=1
# oczekiwane: 2 errors, 0 warnings, 0 notes
# oczekiwane: 16
```

`--level error` usuwa ostrzeżenia z wyniku i z kodu wyjścia: plik z samymi ostrzeżeniami kończy się 0,
z błędami 1. Raport GitLab to tablica wszystkich zgłoszeń z `severity` i
`location.positions.begin.line` (od 1) — wskaż go w `artifacts:reports:codequality`.

### Przepis 6: importy bibliotek — który interpreter

```bash przepis
echo '{}' > pyrightconfig.json
printf 'import peewee\n\nBAZA = peewee.SqliteDatabase(":memory:")\n' > baza.py
basedpyright baza.py | tail -1
basedpyright --pythonpath /usr/bin/python3 baza.py || echo "kod=$?"
# oczekiwane: 0 errors, 0 warnings, 0 notes
# oczekiwane: reportMissingModuleSource
```

`peewee` jest w środowisku `narzedzia` (domyślny `python3`), ale nie w systemowym `/usr/bin/python3`;
z samymi stubami z typeshed basedpyright zgłasza `reportMissingModuleSource`, a bez stubów
`reportMissingImports`. W projekcie zawsze podawaj `--pythonpath .venv/bin/python`.

### Przepis 7: kompletność typów pakietu z py.typed

```bash przepis
python3 -m venv --without-pip v
P=v/lib/python3.13/site-packages/kalk && mkdir -p "$P" && : > "$P/py.typed"
printf 'def dodaj(a: int, b: int) -> int:\n    return a + b\n\n\ndef stara(a, b):\n    return a\n' > "$P/__init__.py"
PATH="$PWD/v/bin:$PATH" basedpyright --verifytypes kalk || echo "kod=$?"
# oczekiwane: Type annotation for parameter "a" is missing
# oczekiwane: With unknown type: 1
# oczekiwane: Type completeness score: 50%
```

`--verifytypes` liczy odsetek publicznych symboli ze znanym typem (próg w CI dla publikowanej
biblioteki). Pakiet musi być zainstalowany w interpreterze, który jest **pierwszy w PATH** —
`--pythonpath` i `venv` z konfiguracji są tu pomijane (sprawdzone: z `--pythonpath v/bin/python`
wynik `No py.typed file found`, 0%). Zewnętrzne typy pomija `--ignoreexternal`.

### Przepis 8: lista plików ze stdin i angielskie komunikaty

```bash przepis
echo '{}' > pyrightconfig.json
cp "$SKILL_DIR/assets/przyklad.py" .
printf 'przyklad.py\n' | LANG=C LC_ALL=C basedpyright - | grep -m1 'to return type' || true
pyright --version
# oczekiwane: Type "int" is not assignable to return type "str"
# oczekiwane: basedpyright 1.40.1
```

`-` czyta ze stdin **ścieżki plików** (np. z `git diff --name-only`), nie kod. Kod podany na stdin
kończy się błędem `File or directory "file:///…" does not exist`. `pyright --version` potwierdza,
że alias to basedpyright.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1 przy `0 errors` | ostrzeżenia też dają 1 | `--level error` albo tryb `standard` |
| `reportMissingImports` / `reportMissingModuleSource` dla pakietów projektu | zły interpreter | `--pythonpath .venv/bin/python` albo `venvPath`/`venv` |
| analizowane pliki spoza projektu, dziwne ścieżki wyszukiwania | brak własnej konfiguracji, znaleziony `pyproject.toml` wyżej | `pyrightconfig.json` w katalogu pracy, `--verbose` pokazuje źródło |
| `# type: ignore` nie wycisza błędu | tryb `recommended`/`all` | `# pyright: ignore[reguła]` albo `enableTypeIgnoreComments = true` |
| setki `reportUnknown…`, `reportAny` w starym kodzie | tryb domyślny `recommended` | `standard` + `--writebaseline`, potem ostrzej |
| stare błędy „zniknęły” | `.basedpyright/baseline.json` w katalogu | celowe; pełny obraz w kopii bez baseline |
| `--verifytypes`: `No py.typed file found`, 0% | pakiet nie w interpreterze z PATH | zainstaluj w venv i dopisz `venv/bin` na początek PATH |
| `File or directory "file:///…" does not exist` | na stdin podano kod zamiast listy plików | zapisz kod do pliku |
| wiersze w JSON przesunięte o 1 | `range` liczone od 0 | dodaj 1 przy raportowaniu |
| różne wyniki „pyright” lokalnie i w CI | na serwerze `pyright` to basedpyright, w CI może być pyright Microsoftu | przypnij `basedpyright==1.40.1` w CI |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/przyklad.py` | plik z typowymi błędami i ostrzeżeniami do prób trybów i raportów (przepisy 1, 2, 5, 8) |
| `references/configuration-and-rules.md` | pełna lista opcji wiersza poleceń, klucze konfiguracji, najważniejsze reguły i ich kody, przejście z mypy |
| `references/ci-and-deployment.md` | wdrożenie w starym projekcie etapami, hak lefthook, GitHub Actions i GitLab CI, sprawdzanie tylko zmienionych plików |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `basedpyright` · danaco-id-0634 · plik `SKILL.md`
