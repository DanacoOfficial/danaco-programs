---
name: ruff
description: "Ruff 0.16.7 (Rust) — linter (ruff check) i formater (ruff format, zgodny z black) kodu Pythona i notatników .ipynb w jednym pliku; zastępuje flake8, isort, pyupgrade, black; ponad 400 reguł domyślnie, poprawki bezpieczne (--fix) i niebezpieczne (--unsafe-fixes), wyjścia json/github/ junit/sarif, graf importów (ruff analyze graph), serwer LSP (ruff server). Obowiązkowy dla kodu Pythona na tym serwerze i uruchamiany przez `bramka`. Użyj, gdy pada „sprawdź/popraw kod Pythona”, „posortuj importy”, „usuń nieużywane importy”, „sformatuj jak black”, „dlaczego bramka zgłasza ruff”, „wycisz regułę w jednej linii”, „skonfiguruj [tool.ruff] w pyproject.toml”, „raport lintu do CI”, „kto importuje ten moduł”. Typy → mypy/basedpyright; testy → pytest; bezpieczeństwo w głąb → semgrep; martwy kod całego projektu → vulture."
---

# ruff — linter i formater kodu Pythona

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Ruff to jeden statyczny program w Ruście z dwoma głównymi poleceniami:
- `ruff check` — **linter**: 970 reguł (`ruff rule --all --output-format json | jq length`) z rodzin znanych z flake8 i jego wtyczek (`F` pyflakes,
  `E/W` pycodestyle, `I` isort, `UP` pyupgrade, `B` bugbear, `SIM`, `S` bandit, `PL` pylint, `RUF`…);
  część ma automatyczne poprawki;
- `ruff format` — **formater** zgodny ze stylem black (podwójne cudzysłowy, 4 spacje, 88 znaków,
  „magiczny” przecinek końcowy).

Na tym serwerze ruff jest **obowiązkowy dla kodu Pythona** (rejestr: `"obowiazkowy_dla": ["kod"]`,
`"w_bramce": true`) — `bramka` uruchamia `ruff check` na każdym zmienionym pliku `.py` (rozdz. 6).
Szybkość sprawdzona tutaj: 2118 plików (23 MB site-packages) w 0,09 s na 32 rdzeniach, 0,84 s na jednym.

Kiedy sięgać: po każdej zmianie w Pythonie, przed commitem, przy porządkowaniu importów, przy
unowocześnianiu składni (`typing.List` → `list`, `Optional[X]` → `X | None`, `.format()` → f-string),
przy wprowadzaniu jednolitego stylu w repozytorium, przy analizie zależności między modułami.

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie | Ścieżka |
|---|---|---|
| kontrola typów | `mypy`, `basedpyright`, `pyright` | `kod/python/srodowiska/narzedzia/bin/mypy`, `kod/node/bin/basedpyright` |
| testy | `pytest` (także przez `bramka`) | `kod/python/srodowiska/narzedzia/bin/pytest` |
| głęboka analiza bezpieczeństwa, reguły międzyplikowe | `semgrep` (skill `semgrep`) | `/danaco-nexus/danaco-programs/bin/semgrep` |
| martwy kod w skali projektu (nieużywane funkcje, klasy) | `vulture` | `/danaco-nexus/danaco-programs/bin/vulture` |
| sekrety w repozytorium | `gitleaks` (skill `gitleaks`) | — |
| formatowanie JS/TS/CSS/MD/YAML, powłoki, Go, Rusta | `prettier`, `shfmt`, `gofmt`, `rustfmt` | — |
| literówki w kodzie i komentarzach | `typos` | `kod/narzedzia/typos` |

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone 29.09.2026) |
|---|---|
| Polecenie w PATH | `/danaco-nexus/danaco-programs/kod/python/ruff/ruff` — katalog jest w `DANACO_PROGRAMY_PATH` (`sciezki.sh`); w `/danaco-nexus/danaco-programs/bin` **nie ma** dowiązania |
| Wersja | `ruff --version` → `ruff 0.16.7`; plik 25 MB, bez zależności |
| README programu | `/danaco-nexus/danaco-programs/kod/python/ruff/README.md` |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, `"polecenie": "ruff"`, dział `kod` |
| Wywołanie z rejestru | `ruff check --fix . && ruff format .` |
| Cache | `RUFF_CACHE_DIR=/danaco-nexus/danaco-cache/konta/$USER/xdg/ruff` (z `/etc/profile.d/51-danaco-cache.sh`) |
| Pliki skilla | `references/rodziny-regul-i-config.md` (tabela rodzin, przykład `pyproject.toml`, migracja z flake8/black), `scripts/ruff-changed.sh` (ruff tylko na plikach zmienionych względem gałęzi) |
| Wzorzec haka | `/danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml` (kroki `format-python`, `lint-python`, `lint-python-pelny`) |

Inne kopie ruff w środowiskach programów (zależności, nie do użytku): np. `…/saleor/srodowisko/bin/ruff`
0.12.12, `…/stable-audio/srodowisko/bin/ruff` 0.15.9, `…/iopaint/srodowisko/bin/ruff` 0.16.9. Projekt
z własnym `.venv` może mieć jeszcze inną wersję — gdy wyniki różnią się między maszynami, zacznij od
`ruff --version` i `command -v ruff`.

## 3. Pliki tymczasowe i cache

- Ruff zapisuje cache wyników w `RUFF_CACHE_DIR` — na tym serwerze `/danaco-nexus/danaco-cache/konta/$USER/xdg/ruff`
  (podkatalogi według wersji: `0.16.7/…`, ok. 240 KB po próbach). Sprawdzone: przy ustawionej zmiennej
  w projekcie **nie powstaje** `.ruff_cache`.
- Bez zmiennej (np. sesja uruchomiona ze starym środowiskiem, cron, `env -i`) ruff tworzy
  `.ruff_cache/` w katalogu projektu (z własnym `.gitignore`). Wtedy: `. /etc/profile.d/51-danaco-cache.sh`
  przed poleceniem albo jawnie `--cache-dir "$TMPDIR/ruff-cache"` / `--no-cache`.
- `ruff clean` usuwa **tylko** `.ruff_cache` w bieżącym katalogu i podkatalogach (sprawdzone: katalog
  z `RUFF_CACHE_DIR` został nietknięty). Wspólny cache czyścisz ręcznie:
  `rm -rf "/danaco-nexus/danaco-cache/konta/$USER/xdg/ruff"`.
- Pliki prób, raporty (`-o raport.json`) i kopie robocze trzymaj w `$TMPDIR` =
  `/danaco-nexus/danaco-cache/konta/$USER/tmp`, nie w repozytorium i nie w `~`.
- `bramka` woła ruff z `--no-cache` i własnym `RUFF_CACHE_DIR` w `$XDG_CACHE_HOME/bramka/…`.

## 4. Przegląd poleceń i opcji

Polecenia: `check`, `format`, `rule KOD|--all` (opis reguły), `config [OPCJA]` (opis opcji
konfiguracji), `linter` (59 rodzin/źródeł reguł), `clean`, `server` (LSP), `analyze graph`, `version`.
Opcje globalne: `--config PLIK|'klucz = wartość'` (nadpisuje wszystkie pliki), `--isolated` (ignoruj
konfigurację), `-q` (tylko diagnostyka), `-s` (cisza, ale kod wyjścia 1 przy błędach), `-v`.

`ruff check`:

| Opcja | Znaczenie |
|---|---|
| `--fix` / `--unsafe-fixes` | bezpieczne poprawki / także „niebezpieczne” (mogą zmienić działanie) |
| `--diff` | pokaż poprawki bez zapisu; kod 1, gdy są różnice (implikuje `--fix-only`) |
| `--fix-only` | tylko popraw, nie raportuj pozostałych; `--show-fixes` — wylicz poprawione |
| `--select`, `--extend-select`, `--ignore` | zestaw reguł: `select` **zastępuje** domyślny, `extend-select` dodaje |
| `--per-file-ignores`, `--fixable`, `--unfixable` | wyjątki dla ścieżek; które reguły wolno poprawiać |
| `--target-version py37…py315` | minimalny Python (wpływa na `UP`, `FA`) |
| `--preview` | reguły i poprawki niestabilne |
| `--statistics` | liczba naruszeń na regułę; `[*]` — jest poprawka możliwa przy bieżących ustawieniach, `[ ]` — brak (z `--unsafe-fixes` F841 i B006 zmieniają się z `[ ]` na `[*]`) |
| `--output-format` | `full` (domyślnie), `concise`, `grouped`, `json`, `json-lines`, `junit`, `github`, `gitlab`, `pylint`, `rdjson`, `azure`, `sarif`; także `RUFF_OUTPUT_FORMAT` |
| `-o PLIK` | raport do pliku (`RUFF_OUTPUT_FILE`) |
| `--add-noqa[=POWÓD]` / `--add-ignore[=POWÓD]` | dopisz `# noqa: KOD` / `# ruff: ignore[KOD]` do wszystkich zgłoszonych linii |
| `--ignore-noqa` | pokaż także wyciszone |
| `-e/--exit-zero`, `--exit-non-zero-on-fix` | zawsze 0 / kod 1 także, gdy coś poprawiono |
| `--show-files`, `--show-settings` | które pliki i jaka konfiguracja (po scaleniu wszystkich źródeł) |
| `--stdin-filename NAZWA -` | kod ze stdin |
| `--extension ipy:ipynb` | mapowanie rozszerzeń |
| `--respect-gitignore` (domyślnie), `--exclude`, `--extend-exclude`, `--force-exclude` | wybór plików; `--force-exclude` stosuje wykluczenia także do plików podanych wprost (np. z haka) |
| `-n/--no-cache`, `--cache-dir` | cache |
| `-w/--watch` | ponowny przebieg po każdej zmianie pliku |

`ruff format`: `--check` (kod 1, gdy plik wymaga formatowania), `--diff`, `--range L:K-L:K` (tylko
fragment), `--line-length N`, `--exit-non-zero-on-format`, `--target-version`, `--preview`, te same
opcje wyboru plików i cache.

`ruff analyze graph`: `--direction dependencies|dependents`, `--detect-string-imports`,
`--type-checking-imports`, `--python ŚCIEŻKA` (interpreter do rozwiązywania pakietów) — funkcja
oznaczona jako eksperymentalna (ostrzeżenie na stderr).

Kody wyjścia: 0 — czysto; 1 — naruszenia (lub plik do formatowania przy `--check`); 2 — błąd
konfiguracji lub wywołania (np. `required-version`).

### Domyślny zestaw reguł w 0.16.7

Bez konfiguracji (`Using Ruff default settings` w `-v`) włączonych jest **413 reguł**, nie dawne
`E4/E7/E9/F`. Najliczniejsze rodziny w `--show-settings`: `PYI` 47, `UP` 42, `F` 39, `RUF` 36, `PLE` 33,
`B` 29, `SIM` 21, `PLW` 20, `FURB` 17, `C4` 17, `PLR` 13, `DTZ` 10, `ASYNC` 10, `YTT` 10, `PLC` 8,
`PIE` 8, `PT` 6, `TRY` 5, `LOG` 5; pojedyncze m.in. `I001`, `E722`, `E902`, `W605`, `S102`, `S110`,
`S112`, `BLE001`, `T100`, `N999`, `D419`. **Poza domyślnymi**: m.in. `E501` (długość linii), `E711`
(`== None`), większość `E/W` stylu, `S101` (`assert`), `D` (docstringi), `ANN`. Domyślnie
`line-length = 88`, `indent-width = 4`, `quote-style = "double"`, `target-version` z
`requires-python` (sprawdzone: `>=3.12` → `3.12`; bez niego formatter przyjmuje 3.10).

Wniosek dla konfiguracji: `select = [...]` w projekcie **zastępuje** te 413 reguł (przykład
`select = ["E", "F", "I", "N"]` z `references/` zawęża kontrolę!). Aby dodać reguły do domyślnych,
używaj `extend-select`.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Wszystkie uruchamiane w `mkdir -p "$TMPDIR/ruff-proba" && cd "$TMPDIR/ruff-proba"`. Plik wzorcowy:

```bash
mkdir -p sklep tests && touch sklep/__init__.py
cat > sklep/koszyk.py <<'EOF'
import sys
import os
from typing import Optional, List
import json


def suma(ceny: List[float], rabat: Optional[float] = None) -> float:
    wynik = 0
    nieuzywana = 42
    for c in ceny:
        wynik = wynik + c
    if rabat == None:
        return wynik
    return wynik * (1 - rabat)


def dodaj(pozycja, koszyk=[]):
    koszyk.append(pozycja)
    return koszyk


def opis(nazwa):
    return "Produkt: {}".format(nazwa)


try:
    import yaml
except:
    yaml = None
EOF
printf 'from sklep.koszyk import suma\n\n\ndef test_suma():\n    assert suma([1.0, 2.0]) == 3.0\n' > tests/test_koszyk.py
git init -q . && git add -A && git commit -qm start
```

### Przepis 1. Pierwszy przegląd: co i ile

```bash
ruff check --statistics .
# 3  F401  [*] unused-import           1  UP035 [ ] deprecated-import
# 1  E722  [ ] bare-except             1  UP032 [*] f-string
# 1  B006  [ ] mutable-argument-default 1 UP006 [*] non-pep585-annotation
# 1  UP045 [*] non-pep604-annotation-optional  1 I001 [*] unsorted-imports  1 F841 [ ] unused-variable
# Found 11 errors. [*] 7 fixable with the `--fix` option (2 hidden fixes … `--unsafe-fixes`).
ruff check --output-format concise .     # jedna linia na naruszenie: plik:linia:kol: KOD opis
```

`--statistics` to pierwszy krok na nieznanym projekcie; `concise` — do czytania w terminalu i logach,
`full` (domyślny) pokazuje kontekst i proponowaną poprawkę.

### Przepis 2. Poprawki bezpieczne, podgląd i zakres

```bash
ruff check --diff .; echo $?        # diff bez zapisu; kod 1 = są poprawki
ruff check --fix --show-fixes .
# Fixed 8 errors: 5 × F401, 1 × UP006, 1 × UP032, 1 × UP045
# Found 11 errors (8 fixed, 3 remaining).
ruff check --output-format concise .
# F841 nieuzywana, B006 koszyk=[], E722 except:   ← wymagają decyzji
git diff --stat
```

Poprawki działają iteracyjnie: po zamianie `List`/`Optional` na `list`/`X | None` import z `typing`
stał się nieużywany i też zniknął (stąd 5 × F401 przy 3 zgłoszonych). Zawsze `git diff` po `--fix`.

### Przepis 3. Poprawki niebezpieczne — tylko z przeglądem

```bash
ruff check --unsafe-fixes --diff .
# -    nieuzywana = 42
# -def dodaj(pozycja, koszyk=[]):
# +def dodaj(pozycja, koszyk=None):
# +    if koszyk is None:
# +        koszyk = []
ruff check --fix --unsafe-fixes . && pytest -q     # testy po każdej niebezpiecznej poprawce
```

„Niebezpieczne” to np. usunięcie przypisania (prawa strona mogła mieć efekt uboczny) albo zmiana
argumentu domyślnego (zmienia zachowanie wywołań polegających na współdzielonej liście). `E722`
(`except:`) nie ma poprawki — decyzję o typie wyjątku podejmuje człowiek.

### Przepis 4. Formatowanie: kontrola, podgląd, zapis

```bash
printf 'def  f(a,b):\n  x={ "a":1,"b":[1,2,3,]}\n  return a+b\nclass K :\n    pass\nwynik = f( 1 ,2 )\n' > brzydki.py
ruff format --check .; echo $?     # unformatted: File would be reformatted … kod 1
ruff format --diff brzydki.py      # diff bez zapisu
ruff format .                      # 2 files reformatted, 2 files left unchanged
printf 'x = [1, 2, 3,]\ny = [1, 2, 3]\n' > przecinek.py && ruff format przecinek.py && cat przecinek.py
# x = [          ← przecinek na końcu wymusza rozbicie na linie („magic trailing comma”)
#     1,
#     2,
#     3,
# ]
# y = [1, 2, 3]
```

Kolejność w pracy: najpierw `ruff check --fix` (usuwa importy, zmienia linie), potem `ruff format`.
Pierwsze formatowanie starego projektu rób w osobnym commicie — przegląd logiki będzie czytelny.

### Przepis 5. Formatowanie fragmentu i wyłączenia

```bash
printf 'a  =  1\nb  =  2\nc  =  3\n' > zakres.py
ruff format --range 2:1-2:10 zakres.py && cat zakres.py    # a  =  1 / b = 2 / c  =  3
printf 'macierz = [\n    1,0,0,\n    0,1,0,\n]  # fmt: skip\n# fmt: off\ntabela = [\n  1,   2,\n  3,   4,\n]\n# fmt: on\nz  =  1\n' > skip.py
ruff format skip.py && cat skip.py          # macierz i tabela bez zmian, z = 1 sformatowane
```

`--range` przydaje się, gdy w starym pliku wolno zmienić tylko dotknięty fragment. `# fmt: skip`
działa na jedną instrukcję, `# fmt: off` / `# fmt: on` na blok (macierze, tabele wyrównane ręcznie).

### Przepis 6. Konfiguracja projektu w `pyproject.toml`

```bash
cat > pyproject.toml <<'EOF'
[project]
name = "sklep"
version = "0.1.0"
requires-python = ">=3.12"

[tool.ruff]
line-length = 100

[tool.ruff.lint]
extend-select = ["E711", "E501", "S"]
ignore = ["E722"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]

[tool.ruff.lint.isort]
known-first-party = ["sklep"]
EOF
ruff check --output-format concise .
# sklep/koszyk.py:5:17: E711 Comparison to `None` should be `cond is None`   ← dodane przez extend-select
ruff check --show-settings sklep/koszyk.py | grep -E '^linter.(unresolved_target_version|line_length)'
# linter.unresolved_target_version = 3.12      linter.line_length = 100
ruff check --output-format concise --config 'lint.per-file-ignores = {}' tests
# tests/test_koszyk.py:5:5: S101 Use of `assert` detected    ← bez wyjątku dla testów
```

Równoważnie `ruff.toml` / `.ruff.toml` (bez prefiksu `tool.ruff`). Ruff szuka konfiguracji w górę od
sprawdzanego pliku — uruchamiaj z katalogu głównego repozytorium. Konfiguracja dziedziczona:
`extend = "../ruff.toml"`. Wersję programu wymusza `required-version = ">=0.16"` (niezgodność → kod 2).

### Przepis 7. Nadpisania z linii poleceń i praca bez konfiguracji

```bash
ruff check --config 'lint.ignore = ["E711", "E722"]' .   # jednorazowo, bez zmiany plików
ruff check --isolated .                                   # tylko ustawienia domyślne
ruff check --select F .                                   # wyłącznie pyflakes (zastępuje wszystko)
ruff check --select UP --target-version py38 sklep/koszyk.py    # 1 błąd (UP032)
ruff check --select UP --target-version py312 sklep/koszyk.py   # 4 błędy (UP006, UP035, UP045, UP032)
```

`--target-version` zmienia wynik reguł `UP`: kod dla Pythona 3.8 nie dostanie propozycji `list[float]`.
Ustaw `requires-python` w projekcie, zamiast pamiętać o fladze.

### Przepis 8. Wyciszanie: linia, plik, masowo — i sprzątanie wyciszeń

```bash
cp brzydki.py noqa.py; cp brzydki.py ign.py       # brzydki.py z przepisu 4 (F841: x)
ruff check --add-noqa="celowo" noqa.py        # Added 1 noqa directive. → x = {  # noqa: F841 celowo
ruff check --add-ignore="do przegladu" ign.py # Added 1 ignore comment. → # ruff: ignore[F841] do przegladu
printf '# ruff: noqa: F841\ndef g():\n    y = 1\n' > plik_noqa.py && ruff check plik_noqa.py   # All checks passed!
ruff check --ignore-noqa --output-format concise noqa.py plik_noqa.py ign.py   # pokaże wyciszone
printf 'import os  # noqa: F401\nprint(os)\n' > r100.py
ruff check --output-format concise r100.py    # RUF100 [*] Unused `noqa` directive (unused: `F401`)
```

Zawsze z kodem reguły (`# noqa: F401`), nigdy goły `# noqa`. `--add-noqa` służy do wprowadzenia ruff do
dużego, starego projektu: wycisza istniejące naruszenia, a nowe kod już zgłosi; `RUF100` (w domyślnym
zestawie) wskaże wyciszenia, które przestały być potrzebne — `ruff check --fix` je usuwa.

### Przepis 9. Raporty dla CI i agenta

```bash
ruff check --output-format json . | jq -r '.[] | "\(.code)\t\(.filename|split("/")|.[-1]):\(.location.row)\t\(.fix.applicability // "brak")"'
# B006 koszyk.py:17 unsafe / E722 koszyk.py:28 brak / F401 koszyk.py:1 safe …
ruff check --output-format github .     # ::error title=ruff (F401),file=…,line=1,col=8,…
ruff check --output-format junit . > "$TMPDIR/ruff-junit.xml"   # <testsuites name="ruff" tests="11" failures="11">
ruff check --output-format sarif . | jq '.runs[0].results | length'   # 11
ruff check --output-format json -o "$TMPDIR/raport.json" .; echo $?   # plik + kod 1 przy błędach
```

Pole `fix.applicability` (`safe`/`unsafe`) mówi agentowi, co może poprawić sam. `-e` daje kod 0 mimo
błędów (raport informacyjny), ale `-q` nadal wypisuje diagnostykę — pełną ciszę daje `-s`.

### Przepis 10. Import: sortowanie i grupy

```bash
ruff check --select I --fix .          # tylko isort
ruff check --select I --diff sklep/    # podgląd
```

Grupy: biblioteka standardowa, zewnętrzne, własne (`known-first-party`), względne. Bez
`known-first-party` ruff rozpoznaje własne pakiety po katalogach w projekcie; w monorepo i przy
układzie `src/` ustaw `src = ["src"]` w `[tool.ruff]` lub listę pakietów. Sortowanie importów to
reguła lintera (`I001`), więc `ruff format` go **nie** robi — potrzebny jest `ruff check --fix`.

### Przepis 11. Kod ze stdin i notatniki Jupyter

```bash
/usr/bin/python3 -c 'import json; json.dump({"cells":[{"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":["import os\n","import sys\n","print(sys.argv)\n"]}],"metadata":{},"nbformat":4,"nbformat_minor":5}, open("analiza.ipynb","w"))'
printf 'import os\nx=1\n' | ruff check --stdin-filename a.py -   # I001, F401 dla „a.py”
printf 'x=1\n' | ruff format --stdin-filename a.py -              # x = 1
ruff check analiza.ipynb        # analiza.ipynb:cell 1:1:8: F401 [*] `os` imported but unused
ruff format --diff analiza.ipynb   # --- analiza.ipynb:cell 1 …
```

`--stdin-filename` decyduje o konfiguracji i per-file-ignores (dla edytorów, generatorów kodu,
fragmentów od modeli AI). Notatniki `.ipynb` są sprawdzane i formatowane komórka po komórce.

### Przepis 12. Graf importów: kto od kogo zależy

```bash
printf 'from sklep.koszyk import suma\nimport sklep.podatki\n' > sklep/raport.py
printf 'import json\n' > sklep/podatki.py
ruff analyze graph . 2>/dev/null | jq '."sklep/raport.py"'      # ["sklep/koszyk.py","sklep/podatki.py"]
ruff analyze graph --direction dependents . 2>/dev/null | jq -c '."sklep/koszyk.py"'
# ["sklep/raport.py","tests/test_koszyk.py"]      ← te pliki dotknie zmiana koszyk.py
ruff analyze graph . 2>/dev/null | jq -r 'to_entries[] | .key as $k | .value[] | "  \"\($k)\" -> \"\(.)\";"' \
  | { echo 'digraph importy {'; cat; echo '}'; } | dot -Tsvg -o "$TMPDIR/importy.svg"
```

`dependents` odpowiada na pytanie „które testy i moduły trzeba sprawdzić po zmianie” — na tej samej
zasadzie `bramka` wybiera testy dotknięte zmianą.

### Przepis 13. Opis reguły i opcji bez internetu

```bash
ruff rule B006 | head -20        # # mutable-argument-default (B006) … ## What it does …
ruff config lint.isort.known-first-party   # opis, wartość domyślna [], typ, przykład TOML
ruff linter | head               # AIR Airflow, ERA eradicate, FAST FastAPI, YTT flake8-2020 …
ruff rule --all --output-format json | jq length   # liczba wszystkich reguł
```

### Przepis 14. Tylko zmienione pliki (lokalnie i względem gałęzi)

```bash
git diff --name-only --diff-filter=ACMR -- '*.py' | xargs -r ruff check --force-exclude
/danaco-nexus/danaco-programs/katalog/skille/ruff/scripts/ruff-changed.sh main   # check --fix + format + git diff --stat
```

`--force-exclude` sprawia, że pliki z `exclude` (np. migracje, `*_pb2.py`) są pomijane także wtedy, gdy
lista plików przychodzi z gita lub haka — tak robi wzorzec lefthook.

### Przepis 15. Hak przed commitem według wzorca serwera

```yaml
# lefthook.yml (fragment wzorca /danaco-nexus/danaco-programs/zasoby/wzorce/lefthook.yml)
pre-commit:
  parallel: true
  jobs:
    - name: format-python
      glob: "*.py"
      run: "ruff format {staged_files}"
      stage_fixed: true
    - name: lint-python
      glob: "*.py"
      run: "ruff check --force-exclude {staged_files}"
```

Wzorzec dodaje przed poleceniem szablon `{sciezka}` z pełnym `PATH` (w tym `/danaco-nexus/danaco-programs/kod/python/ruff`),
bo haki gita dostają uboższe środowisko. `stage_fixed: true` dodaje sformatowane pliki z powrotem do
indeksu. Ten krok formatowania jest potrzebny, bo `bramka` formatowania nie sprawdza (przepis 16).

### Przepis 16. Ruff w `bramka` — co sprawdza, czego nie

```bash
# w repozytorium gita z pyproject.toml i testami:
printf 'import os\n\n\ndef suma(ceny):\n    return sum(ceny)\n' > sklep/koszyk.py
bramka --json | jq -c '.ok, .powody, [.jezyki[].kroki[] | {nazwa, ok}]'
# false  ["python:ruff"]  [{"nazwa":"pytest","ok":true},{"nazwa":"ruff","ok":false}]
printf 'x=1\n' > sklep/zly_format.py; git add -A      # tylko błąd formatowania
bramka --json | jq -c '.ok'                             # true   ← bramka przepuszcza
ruff format --check sklep/zly_format.py; echo $?        # 1
printf '[python]\nlint = false\n' > .bramka.toml        # wyłącza krok ruff (zostaje pytest)
```

`bramka` uruchamia `ruff check --no-cache --quiet <zmienione pliki>` (w `--pelna`: `.`) z konfiguracją
projektu, równolegle z pytest; log naruszeń jest w polu `.jezyki[].kroki[].log` wyniku `--json`. Nie uruchamia `ruff format --check`
— formatowanie pilnuje hak (przepis 15) lub CI.

### Przepis 17. Wprowadzenie ruff do starego projektu bez „ściany błędów”

```bash
ruff check --statistics . | head -20              # skala
ruff check --fix . && ruff format . && git commit -am "styl: ruff --fix i format"   # osobny commit
ruff check --add-noqa="dług techniczny" . && git commit -am "styl: wyciszenie zastanych naruszeń"
# dalej: nowe naruszenia już blokują, a RUF100 wskaże wyciszenia do usunięcia
```

Na 2118 plikach site-packages domyślny zestaw zgłosił 9002 naruszenia (najczęściej `RUF012` 2432,
`I001` 1312, `UP031` 1124) — bez etapowania takiej liczby nie da się przejrzeć.

### Przepis 18. Serwer LSP dla edytora

```bash
ruff server        # JSON-RPC na stdin/stdout — uruchamia go edytor, nie człowiek
```

Sprawdzone uzgodnienie `initialize`: `serverInfo = {'name': 'ruff', 'version': '0.16.7'}`, możliwości
m.in. `codeActionProvider`, `diagnosticProvider`, `documentFormattingProvider`,
`documentRangeFormattingProvider`, `hoverProvider`, `notebookDocumentSync`. W edytorze wskaż program
`/danaco-nexus/danaco-programs/kod/python/ruff/ruff` z argumentem `server`.

## 6. Integracja z innymi programami serwera

| Program | Jak łączyć |
|---|---|
| `bramka` | automatycznie: `ruff check` na zmienionych plikach (przepis 16); wyłączenie: `[python] lint = false` w `.bramka.toml`; tryb `--pelna` sprawdza cały projekt |
| `lefthook`, `pre-commit` | hak z wzorca serwera (przepis 15); w `pre-commit` lokalny hook `language: system` z `ruff`, żeby nie pobierał innej wersji |
| `mypy`, `basedpyright`, `pyright` | typy po ruff; w `bramka` mypy: `BRAMKA_MYPY=1` lub `[python] mypy = true` |
| `pytest` | po `--unsafe-fixes` zawsze; `bramka` robi to automatycznie dla testów dotkniętych zmianą |
| `semgrep` | rodzina `S` w ruff to podstawy; reguły przepływu danych i własne wzorce — semgrep |
| `vulture` | nieużywane funkcje i klasy w całym projekcie (ruff `F841`/`F401` widzi tylko lokalnie) |
| `jq` | raport `--output-format json` (przepis 9) |
| `dot` | wizualizacja `ruff analyze graph` (przepis 12) |
| `git` | `git diff` po każdej poprawce; `scripts/ruff-changed.sh` dla zmian względem gałęzi |
| `watchexec` | `ruff check --watch` wystarcza dla samego ruff; `watchexec -e py -- 'ruff check . && pytest -q'` łączy z testami |

## 7. Wydajność

| Pomiar (site-packages środowiska `narzedzia`: 2118 plików, 23 MB) | Czas | Pamięć |
|---|---|---|
| `ruff check --no-cache` (domyślne reguły, 32 rdzenie) | 0,09 s | 153 MB |
| to samo z cache (drugi przebieg) | 0,08 s | 150 MB |
| to samo na jednym rdzeniu (`taskset -c 0`) | 0,84 s | — |
| `--select ALL` | 0,31 s | 370 MB |
| `ruff format --check` | 0,07 s | 172 MB |

Zasady:
- Ruff jest tak szybki, że pełny przebieg repozytorium w haku jest akceptowalny; cache ma znaczenie
  dopiero przy bardzo dużych drzewach i reguły typu `--select ALL`.
- Najdroższe są rodziny analityczne (`--select ALL`, `PL`, `--preview`) — ok. 3,5× wolniej.
- Domyślnie pomijane katalogi (`--show-settings`, `file_resolver.exclude`): `.git`, `.venv`, `venv`,
  `site-packages`, `node_modules`, `dist`, `.mypy_cache`, `.ruff_cache`, `_build`, `.tox`, `.nox` i inne;
  **`build/` nie jest na liście** — dodaj go w `extend-exclude`, jeśli trzymasz tam wygenerowany kod.
- Na współdzielonym serwerze nie trzeba `nice` — przebieg trwa ułamek sekundy.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po `select = ["E","F"]` w projekcie ruff zgłasza mniej niż bez konfiguracji | `select` zastępuje 413 domyślnych reguł | `extend-select` zamiast `select` |
| `E711`/`E501` nie są zgłaszane bez konfiguracji | nie należą do domyślnego zestawu 0.16 | `extend-select = ["E711", "E501"]` |
| `[*] N fixable … (2 hidden fixes can be enabled with the --unsafe-fixes option)` | część poprawek jest niebezpieczna | `--unsafe-fixes --diff`, przegląd, testy |
| `--fix` nie poprawił `E722`, `B006`, `F841` | brak bezpiecznej poprawki | decyzja ręczna albo `--unsafe-fixes` (B006, F841) |
| w projekcie pojawił się `.ruff_cache/` | brak `RUFF_CACHE_DIR` w środowisku (stara sesja, cron) | `. /etc/profile.d/51-danaco-cache.sh`; `ruff clean` usuwa katalog |
| `ruff failed … Required version '>=0.17' does not match the running version '0.16.7'` (kod 2) | `required-version` w konfiguracji | dostosuj wymaganie albo użyj właściwej wersji ruff |
| różne wyniki na dwóch maszynach / w haku i ręcznie | inna wersja (`.venv/bin/ruff`, kopie w środowiskach programów) lub inny katalog startowy konfiguracji | `ruff --version`, `command -v ruff`, `ruff check --show-settings PLIK` |
| `bramka` przechodzi, a CI zgłasza formatowanie | bramka nie uruchamia `ruff format --check` | hak `format-python` albo krok CI `ruff format --check .` |
| plik z `exclude` jest jednak sprawdzany w haku | ścieżki podane wprost omijają `exclude` | `--force-exclude` |
| `ruff format` przerobił całą tabelę/macierz | formater nie zna intencji wyrównania | `# fmt: skip` lub `# fmt: off`/`# fmt: on` |
| lista w jednej linii rozbiła się na wiele | końcowy przecinek („magic trailing comma”) | usuń przecinek albo `skip-magic-trailing-comma = true` w `[tool.ruff.format]` |
| import wciąż nieposortowany po `ruff format` | sortowanie to reguła `I001` lintera | `ruff check --select I --fix` |
| `# noqa` bez kodu ukrywa nowe błędy | goły `# noqa` wycisza wszystko | zawsze `# noqa: KOD`; `RUF100` wykryje zbędne |
| `-q` nadal wypisuje błędy w skrypcie | `-q` = tylko diagnostyka | `-s` (cisza, kod wyjścia zostaje) |
| `analyze graph` pisze `warning: … is experimental` | funkcja eksperymentalna | przekieruj stderr; wynik JSON na stdout jest poprawny |

## 9. Checklista

- [ ] `ruff --version` = 0.16.7 i `command -v ruff` = `/danaco-nexus/danaco-programs/kod/python/ruff/ruff`.
- [ ] `RUFF_CACHE_DIR` ustawione (brak `.ruff_cache` w projekcie).
- [ ] Konfiguracja w `pyproject.toml` (`[tool.ruff]`) lub `ruff.toml`; `requires-python` ustawione.
- [ ] `extend-select` do dokładania reguł, `select` tylko świadomie (zastępuje domyślne).
- [ ] `per-file-ignores` dla testów (`S101`) i plików generowanych; `extend-exclude` dla `build/`.
- [ ] Kolejność: `ruff check --fix` → `ruff format` → `git diff` → `pytest`.
- [ ] `--unsafe-fixes` tylko z `--diff` i testami.
- [ ] Wyciszenia z kodem reguły; `RUF100` włączony (domyślnie jest).
- [ ] Hak: `format-python` + `lint-python --force-exclude` (wzorzec serwera); `bramka` przed scaleniem.
- [ ] Raport CI w formacie `github`/`junit`/`sarif`, raporty w `$TMPDIR`, nie w repozytorium.

## 10. Ścieżka nauki

1. **Start (15 min).** Przepisy 1, 2, 4: `--statistics`, `--fix`, `format`. Zrozum różnicę: linter
   zmienia znaczenie kodu, formater tylko wygląd.
2. **Konfiguracja.** Przepisy 6, 7: `pyproject.toml`, domyślny zestaw 0.16 a `select`/`extend-select`,
   `per-file-ignores`, `requires-python` i `--target-version`, `--show-settings`, `--config`, `--isolated`.
   Czytaj opisy reguł `ruff rule KOD` i opcji `ruff config OPCJA` (przepis 13).
3. **Poprawki i wyciszenia.** Przepisy 3, 5, 8: bezpieczne vs niebezpieczne, `fmt: skip/off`,
   `noqa`, `ruff: ignore`, `--add-noqa`, `RUF100`.
4. **Automatyzacja.** Przepisy 9, 14–16: raporty JSON/GitHub/JUnit/SARIF, zmienione pliki, hak
   lefthook, `bramka` i jej granice.
5. **Zaawansowane.** Przepisy 10–12, 17, 18: isort w monorepo, stdin i notatniki, `analyze graph`
   (`dependents` do wyboru testów), wprowadzanie ruff do starego projektu etapami, LSP. Następnie
   rodziny spoza domyślnych (`D`, `ANN`, `PL`, `S` w całości) — włączaj pojedynczo w osobnych
   commitach, korzystając z tabeli w `references/rodziny-regul-i-config.md`.

## 11. Licencja

Ruff — licencja MIT. Program działa offline, bez telemetrii i bez modeli AI.
