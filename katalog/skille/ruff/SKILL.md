---
name: ruff
description: "Lintuje i formatuje kod Pythona oraz notatniki .ipynb jednym programem (Ruff 0.16.7, Rust): ruff check z ponad 900 regułami (pyflakes, pycodestyle, isort, pyupgrade, bugbear, bandit) i poprawkami --fix, ruff format zgodny z black, raporty json/github/junit/sarif, graf importów ruff analyze graph, serwer LSP. Używaj zawsze po zmianie kodu Pythona i przed commitem, gdy pada „sprawdź kod Pythona”, „posortuj importy”, „usuń nieużywane importy”, „sformatuj jak black”, „skonfiguruj [tool.ruff]”, „wycisz regułę”, „raport lintu do CI”, „kto importuje ten moduł”, także gdy użytkownik nie wymienia ruff."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0856
  program: ruff
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.16.7"
---

# ruff

Linter i formater Pythona w jednym pliku wykonywalnym. Zastępuje flake8, isort, pyupgrade i black,
działa offline i na całym repozytorium kończy w ułamku sekundy, więc uruchamiaj go po każdej zmianie.

## 1. Kiedy ruff, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| błędy statyczne, nieużywane importy i zmienne, styl PEP 8, unowocześnienie składni | `ruff check` |
| formatowanie jak black, sortowanie importów | `ruff format` + `ruff check --select I --fix` |
| zależności między modułami („co dotknie zmiana tego pliku”) | `ruff analyze graph --direction dependents` |
| kontrola typów | `mypy`, `basedpyright`, `pyrefly` |
| martwy kod w skali projektu (nieużywane funkcje i klasy) | `vulture` |
| złożoność cyklomatyczna i indeks utrzymywalności | `radon`, `lizard` |
| głęboka analiza bezpieczeństwa i przepływu danych | `semgrep`, `bandit` (rodzina `S` w ruff to podstawy) |
| JS, TS, CSS, Markdown | `biome`, `eslint`, `prettier` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/ruff` → `kod/python/ruff/ruff` (plik statyczny 25 MB) |
| wersja | `ruff 0.16.7` |
| pamięć podręczna | `RUFF_CACHE_DIR=/danaco-nexus/danaco-cache/konta/<konto>/xdg/ruff` z `/etc/profile.d/51-danaco-cache.sh` |
| rejestr | dział `kod`, `obowiazkowy_dla: kod`, `w_kontroli_jakosci: true` — `danaco-quality-check` uruchamia `ruff check` na zmienionych plikach |

Inne kopie ruff leżą w środowiskach programów (np. 0.12, 0.15) i w `.venv` projektów. Gdy wyniki
różnią się między maszynami albo hakiem a terminalem, zacznij od `ruff --version` i `command -v ruff`.

Bez `RUFF_CACHE_DIR` (cron, `env -i`, stara sesja) ruff zakłada `.ruff_cache/` w projekcie. Wtedy
`--no-cache` albo `--cache-dir "$TMPDIR/ruff"`; raporty (`-o raport.json`) też zapisuj w `$TMPDIR`.

## 3. Zasady pracy

1. Kolejność: `ruff check --fix` → `ruff format` → `git diff` → testy. Linter zmienia znaczenie kodu
   (usuwa importy), formater tylko wygląd; sortowanie importów (`I001`) robi linter, nie formater.
2. `--fix` nanosi wyłącznie poprawki bezpieczne. `--unsafe-fixes` (np. usunięcie przypisania F841,
   zamiana `koszyk=[]` na `None` w B006) używaj tylko z `--diff` i testami, bo może zmienić zachowanie.
3. `select = [...]` w konfiguracji **zastępuje** domyślny zestaw (413 reguł w 0.16.7; poza nim m.in.
   `E501`, `E711`, `S101`, `D`, `ANN`). Reguły
   dokładaj przez `extend-select`; `select` stosuj świadomie.
4. Wyciszaj zawsze z kodem: `# noqa: F401`, nigdy goły `# noqa`. Reguła `RUF100` (domyślna) wskaże
   wyciszenia, które przestały być potrzebne, a `--fix` je usuwa.
5. Uruchamiaj z katalogu głównego repozytorium: konfiguracja (`pyproject.toml` z `[tool.ruff]`,
   `ruff.toml`, `.ruff.toml`) jest szukana w górę od sprawdzanego pliku.
6. Kody wyjścia: 0 czysto, 1 naruszenia albo plik do formatowania (`--check`, `--diff`), 2 błąd
   konfiguracji lub wywołania (np. `required-version`).

## 4. Przepisy

### Przepis 1: przegląd nieznanego kodu i poprawki bezpieczne

`--statistics` pokazuje skalę i to, co da się poprawić automatycznie (`[*]`).

```bash przepis
: > ruff.toml
cat > koszyk.py <<'EOF'
import sys
import os
from typing import Optional, List


def suma(ceny: List[float], rabat: Optional[float] = None) -> float:
    return sum(ceny) if rabat is None else sum(ceny) * (1 - rabat)
EOF
ruff check --statistics . || true
ruff check --fix --show-fixes . && echo czysto
# oczekiwane: F401
# oczekiwane: Fixed 6 errors
# oczekiwane: czysto
```

Pusty `ruff.toml` odcina konfigurację z katalogów nadrzędnych — w `$TMPDIR` konta może leżeć cudzy
`pyproject.toml` z `[tool.ruff]`, który ruff znajdzie, szukając w górę.

### Przepis 2: poprawki niebezpieczne tylko z podglądem

```bash przepis
: > ruff.toml
cat > dodaj.py <<'EOF'
def dodaj(pozycja, koszyk=[]):
    koszyk.append(pozycja)
    return koszyk
EOF
ruff check --output-format concise dodaj.py || true
ruff check --unsafe-fixes --diff dodaj.py || true
# oczekiwane: B006
# oczekiwane: +    if koszyk is None:
```

Pole `fix.applicability` w raporcie JSON (`safe`/`unsafe`) mówi, co agent może poprawić sam
(przepis 4). Po `--fix --unsafe-fixes` zawsze uruchom testy.

### Przepis 3: formatowanie — kontrola, podgląd, zapis

```bash przepis
: > ruff.toml
printf 'def  f(a,b):\n  return a+b\nx = [1, 2, 3,]\n' > brzydki.py
ruff format --check brzydki.py || echo "do formatowania"
ruff format brzydki.py
cat brzydki.py
# oczekiwane: do formatowania
# oczekiwane: def f(a, b):
# oczekiwane:     1,
```

Końcowy przecinek wymusza rozbicie listy na wiersze („magic trailing comma”). Bloki wyrównane
ręcznie chroń `# fmt: skip` (jedna instrukcja) albo `# fmt: off` / `# fmt: on`. Pierwsze formatowanie
starego projektu rób w osobnym commicie.

### Przepis 4: raport JSON dla agenta i CI

```bash przepis
: > ruff.toml
printf 'import os\nimport sys\nprint(sys.argv)\n' > a.py
ruff check --output-format json -o raport.json . || echo "kod=$?"
python3 -c "import json; [print(e['code'], e['location']['row'], e['fix']['applicability']) for e in json.load(open('raport.json'))]"
# oczekiwane: kod=1
# oczekiwane: F401 1 safe
```

Inne formaty: `github` (adnotacje w Actions), `junit`, `sarif`, `gitlab`, `concise`; także zmienne
`RUFF_OUTPUT_FORMAT` i `RUFF_OUTPUT_FILE`. `-e` daje kod 0 mimo naruszeń, `-s` całkowitą ciszę.

### Przepis 5: konfiguracja projektu i kod ze stdin

```bash przepis
printf '[project]\nname = "sklep"\nrequires-python = ">=3.12"\n\n[tool.ruff]\nline-length = 100\n' > pyproject.toml
printf '[tool.ruff.lint]\nextend-select = ["E501", "S"]\n[tool.ruff.lint.per-file-ignores]\n"tests/*" = ["S101"]\n' >> pyproject.toml
mkdir -p tests && printf 'def test_x():\n    assert 1 + 1 == 2\n' > tests/test_x.py
ruff check tests && echo "testy bez S101"
printf 'import subprocess\nsubprocess.call("ls", shell=True)\n' | ruff check --stdin-filename src/a.py --output-format concise - || true
ruff check --show-settings tests/test_x.py | grep -E '^linter.line_length'
# oczekiwane: testy bez S101
# oczekiwane: S602
# oczekiwane: linter.line_length = 100
```

`--stdin-filename` decyduje o konfiguracji i `per-file-ignores` dla kodu z edytora albo od modelu.
Jednorazowe nadpisanie bez zmiany plików: `--config 'lint.ignore = ["E501"]'`; same ustawienia
domyślne: `--isolated`.

### Przepis 6: kto zależy od modułu (zakres zmiany)

```bash przepis
: > ruff.toml
mkdir -p app && : > app/__init__.py
printf 'def suma(x):\n    return sum(x)\n' > app/ceny.py
printf 'from app.ceny import suma\n\nprint(suma([1]))\n' > app/raport.py
# opcja-spoza-pomocy: --direction — ruff analyze graph --help
ruff analyze graph --direction dependents . 2>/dev/null | python3 -c "import json,sys; print(json.load(sys.stdin)['app/ceny.py'])"
# oczekiwane: ['app/raport.py']
```

`analyze graph` jest oznaczone jako eksperymentalne (ostrzeżenie na stderr, wynik JSON na stdout jest
poprawny). `--direction dependencies` daje odwrotny kierunek, `--detect-string-imports` łapie
importy przez napisy.

### Przepis 7: wyciszenia i sprzątanie zbędnych

```bash przepis
: > ruff.toml
printf 'import os  # noqa: F401\nprint(os)\n' > zbedne.py
ruff check --output-format concise zbedne.py || true
printf 'def g():\n    y = 1\n' > stary.py
ruff check --add-noqa stary.py
cat stary.py
# oczekiwane: RUF100
# oczekiwane: # noqa: F841
```

`--add-noqa` wprowadza ruff do starego projektu bez „ściany błędów”: wycisza zastane naruszenia,
nowe już blokują. Plan wdrożenia etapami: `references/wdrazanie-haki-i-kontrola.md`.

### Przepis 8: notatnik Jupyter i opis reguły offline

```bash przepis
: > ruff.toml
python3 -c 'import json; json.dump({"cells":[{"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":["import os\n","print(1)\n"]}],"metadata":{},"nbformat":4,"nbformat_minor":5}, open("analiza.ipynb","w"))'
ruff check --output-format concise analiza.ipynb || true
ruff rule B006 | head -3
# oczekiwane: analiza.ipynb:cell 1:1:8: F401
# oczekiwane: mutable-argument-default (B006)
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po `select = ["E","F"]` ruff zgłasza mniej niż bez konfiguracji | `select` zastępuje domyślne reguły | `extend-select` |
| `--fix` nie poprawił F841, B006 | poprawki niebezpieczne | `--unsafe-fixes --diff`, przegląd, testy |
| w projekcie pojawił się `.ruff_cache/` | brak `RUFF_CACHE_DIR` w środowisku | `. /etc/profile.d/51-danaco-cache.sh` albo `--no-cache`; `ruff clean` usuwa katalog |
| `danaco-quality-check` przechodzi, CI zgłasza formatowanie | `danaco-quality-check` nie uruchamia `ruff format --check` | hak `ruff format` albo krok CI |
| plik z `exclude` sprawdzany w haku | ścieżki podane wprost omijają `exclude` | `--force-exclude` |
| import nadal nieposortowany po `ruff format` | sortowanie to reguła lintera `I001` | `ruff check --select I --fix` |
| `-q` nadal wypisuje naruszenia | `-q` wycisza tylko komunikaty | `-s` |
| w `$TMPDIR` lub podkatalogu działają obce reguły | ruff szuka konfiguracji w górę i znalazł cudzy `pyproject.toml` | `--isolated`, `--config` albo własny `ruff.toml` w katalogu pracy |
| `build/` jest sprawdzany | nie ma go na domyślnej liście wykluczeń | `extend-exclude = ["build"]` |
| `Required version ... does not match` (kod 2) | `required-version` w konfiguracji | dostosuj wymaganie albo użyj właściwego ruff |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-i-konfiguracja.md` | pełna tabela opcji `check`/`format`, rodziny reguł, wzorzec `pyproject.toml`, migracja z flake8/isort/black |
| `references/wdrazanie-haki-i-kontrola.md` | wprowadzenie ruff do starego projektu, hak lefthook/pre-commit, współpraca z `danaco-quality-check`, LSP |
| `scripts/ruff-zmienione.sh` | ruff tylko na plikach `.py` zmienionych względem gałęzi bazowej (`$SKILL_DIR/scripts/ruff-zmienione.sh main`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ruff` · danaco-id-0856 · plik `SKILL.md`
