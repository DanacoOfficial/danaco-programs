---
name: mypy
description: "Statycznie sprawdza typy kodu Pythona według adnotacji i konfiguracji [tool.mypy] albo mypy.ini (mypy 2.3.1, wersja kompilowana): błędy przypisań, argumentów, zwracanych wartości, brakujące moduły, tryb --strict, nadpisania per moduł, raport JSON (-O json) i JUnit, reveal_type. Używaj zawsze, gdy pada „sprawdź typy”, „type check”, „mypy zgłasza błąd”, „dodaj adnotacje typów”, „włącz strict”, „missing library stubs”, „kontrola typów w CI”, także w projekcie z istniejącą konfiguracją mypy, gdy użytkownik nie wymienia programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0791
  program: mypy
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.3.1"
---

# mypy

Wzorcowy kontroler typów Pythona. Czyta adnotacje, wnioskuje typy wyrażeń i zgłasza niezgodności
z kodem błędu w nawiasie (`[assignment]`, `[arg-type]`), po którym można je wyciszać i liczyć.
Domyślnie łagodny: funkcji bez adnotacji nie sprawdza, dopóki nie włączysz `--strict` albo
`check_untyped_defs`.

## 1. Kiedy mypy, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| projekt z konfiguracją `[tool.mypy]` albo `mypy.ini`, kontrola typów w CI | `mypy` |
| wiele sprawdzeń tego samego projektu w pętli edycji | `dmypy` (demon, drugie sprawdzenie ok. 10× szybciej) |
| nowy projekt bez konfiguracji, ostrzejsze reguły, LSP w edytorze | `basedpyright` |
| bardzo duże repozytorium, szybkość | `pyrefly` |
| styl, nieużywane importy, sortowanie | `ruff` |
| szkic plików `.pyi`, zgodność stubów z modułem | `stubgen`, `stubtest` |
| kompilacja otypowanego modułu do rozszerzenia C | `mypyc` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/mypy` → `kod/python/srodowiska/narzedzia/bin/mypy` |
| wersja | `mypy 2.3.1 (compiled: yes)`, środowisko na Pythonie 3.13 |
| pamięć podręczna | `MYPY_CACHE_DIR=/danaco-nexus/danaco-cache/konta/<konto>/xdg/mypy` z `/etc/profile.d/51-danaco-cache.sh` |
| rejestr | `obowiazkowy_dla: kod`, `w_kontroli_jakosci: true` |

mypy widzi tylko pakiety środowiska `narzedzia`. Biblioteki projektu pokazuje mu
`--python-executable .venv/bin/python` (przepis 3). Bez `MYPY_CACHE_DIR` (cron, `env -i`) powstaje
`.mypy_cache/` w katalogu projektu — wtedy `--cache-dir "$TMPDIR/mypy"`.

## 3. Zasady pracy

1. Uruchamiaj z katalogu głównego projektu: konfigurację (`mypy.ini`, `.mypy.ini`, `pyproject.toml`
   z `[tool.mypy]`, `setup.cfg`) mypy bierze z bieżącego katalogu.
2. Kody wyjścia: 0 brak błędów, 1 błędy typów, 2 błąd wywołania lub konfiguracji. W kontroli odróżniaj
   1 od 2 — kod 2 to zepsute polecenie, nie kod.
3. Najpierw napraw błędy trybu domyślnego (to realne błędy), potem zaostrzaj: `--warn-unreachable`,
   `--strict-equality`, `--extra-checks`, `disallow_untyped_defs` per moduł, na końcu `strict = true`.
   Plan wdrażania z pomiarami: `references/konfiguracja-i-wdrazanie.md`.
4. Wyciszaj z kodem: `# type: ignore[arg-type]`, nie goły `# type: ignore`. `--warn-unused-ignores`
   wskaże wyciszenia, które przestały być potrzebne.
5. `reveal_type(wyrazenie)` pokazuje wywnioskowany typ — usuń go po sprawdzeniu.
6. Brak stubów biblioteki (`[import-untyped]`): doinstaluj `types-<pakiet>` w środowisku projektu,
   nie w `narzedzia`, albo dopisz moduł do `ignore_missing_imports` w nadpisaniu.

## 4. Przepisy

### Przepis 1: sprawdzenie pliku i kody wyjścia

```bash przepis
printf '[mypy]\n' > mypy.ini
cat > koszyk.py <<'EOF'
def rabat(cena: float, procent: int) -> float:
    return cena * (1 - procent / 100)
suma: int = rabat(100.0, 10)
pozycje = [1, 2]
pozycje.append("a")
EOF
mypy koszyk.py || echo "kod=$?"
mypy --python-version 2.7 koszyk.py 2> /dev/null || echo "wywolanie kod=$?"
# oczekiwane: Incompatible types in assignment (expression has type "float", variable has type "int")  [assignment]
# oczekiwane: [arg-type]
# oczekiwane: kod=1
# oczekiwane: wywolanie kod=2
```

Pusty `mypy.ini` odcina konfigurację z innych miejsc i ustala katalog projektu.

### Przepis 2: tryb ścisły i raport JSON

```bash przepis
printf '[mypy]\n' > mypy.ini
printf 'def opis(n):\n    return n\n\n\nx: int = "a"\n' > a.py
mypy a.py > zwykly.txt || true
mypy --strict a.py > scisly.txt || true
tail -1 zwykly.txt; tail -1 scisly.txt
mypy -O json a.py | python3 -c "import json,sys; [print(json.loads(w)['code']) for w in sys.stdin]" || true
# oczekiwane: Found 1 error in 1 file
# oczekiwane: Found 2 errors in 1 file
# oczekiwane: assignment
```

Funkcja bez adnotacji jest pomijana w trybie domyślnym; `--strict` zgłasza ją jako `[no-untyped-def]`.
`-O json` daje jeden obiekt JSON na wiersz (`file`, `line`, `code`, `severity`), `--junit-xml PLIK`
raport dla CI.

### Przepis 3: biblioteki projektu z jego środowiska wirtualnego

```bash przepis
printf '[mypy]\n' > mypy.ini
python3 -m venv --without-pip .venv
SP=$(.venv/bin/python -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')
mkdir -p "$SP/rabaty" && : > "$SP/rabaty/py.typed"
printf 'def licz(c: float) -> float:\n    return c * 0.9\n' > "$SP/rabaty/__init__.py"
printf 'from rabaty import licz\n\nwynik: str = licz(10.0)\n' > app.py
mypy app.py || true
mypy --python-executable .venv/bin/python app.py || true
# oczekiwane: Cannot find implementation or library stub for module named "rabaty"  [import-not-found]
# oczekiwane: Incompatible types in assignment (expression has type "float", variable has type "str")
```

Bez `--python-executable` mypy szuka pakietów w swoim środowisku i nie widzi zależności projektu.

### Przepis 4: nadpisania per moduł w `pyproject.toml`

```bash przepis
printf '[tool.mypy]\nstrict = true\n\n[[tool.mypy.overrides]]\nmodule = ["stary.*"]\ndisallow_untyped_defs = false\n' > pyproject.toml
mkdir -p stary && printf 'def f(a):\n    return a\n' > stary/modul.py
printf 'def g(a):\n    return a\n' > nowy.py
mypy stary/modul.py nowy.py 2>&1 | grep -c 'no-untyped-def' || true
: > stary/__init__.py
mypy stary/modul.py nowy.py || true
# oczekiwane: 2
# oczekiwane: nowy.py:1: error: Function is missing a type annotation  [no-untyped-def]
# oczekiwane: Found 1 error in 1 file (checked 2 source files)
```

Bez `__init__.py` plik `stary/modul.py` jest modułem `modul`, a nie `stary.modul`, więc wzorzec
`stary.*` nie działa i nadpisanie jest po cichu pomijane.

### Przepis 5: wywnioskowany typ i zbędne wyciszenia

```bash przepis
printf '[mypy]\nwarn_unused_ignores = True\n' > mypy.ini
printf 'x: int = 1  # type: ignore\ny = [1, "a"]\nreveal_type(y)\n' > r.py
mypy r.py || true
# oczekiwane: Unused "type: ignore" comment  [unused-ignore]
# oczekiwane: Revealed type is "list[object]"
```

### Przepis 6: fragment kodu bez pliku i brak stubów biblioteki

```bash przepis
printf '[mypy]\n' > mypy.ini
mypy -c 'n: int = len("abc")' && echo "fragment kod=0"
mypy -c 'import requests' || true
# oczekiwane: fragment kod=0
# oczekiwane: Library stubs not installed for "requests"  [import-untyped]
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot find implementation or library stub` dla pakietu projektu | mypy patrzy w swoje środowisko | `--python-executable .venv/bin/python` |
| `Library stubs not installed` | pakiet bez typów | `types-<pakiet>` w środowisku projektu albo `ignore_missing_imports` w nadpisaniu |
| funkcja z oczywistym błędem nie jest zgłaszana | brak adnotacji, tryb domyślny | `--check-untyped-defs` albo adnotacje |
| nadpisanie `[[tool.mypy.overrides]]` nie działa | moduł bez `__init__.py` ma inną nazwę | `__init__.py` albo `explicit_package_bases` z `mypy_path` |
| `.mypy_cache/` w repozytorium | brak `MYPY_CACHE_DIR` w środowisku | `--cache-dir "$TMPDIR/mypy"`, wpis w `.gitignore` |
| kod 2 w CI | błędna opcja albo konfiguracja | popraw polecenie, nie kod |
| `Duplicate module named` | ten sam plik osiągalny dwiema ścieżkami | `--exclude`, `explicit_package_bases` |
| wyniki różne w terminalu i w CI | inna wersja mypy albo inny Python docelowy | `mypy --version`, `--python-version` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/konfiguracja-i-wdrazanie.md` | wzorzec `[tool.mypy]`, najważniejsze opcje, wprowadzanie ścisłości do starego kodu z pomiarem postępu, typowe kody błędów i ich naprawy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mypy` · danaco-id-0791 · plik `SKILL.md`
