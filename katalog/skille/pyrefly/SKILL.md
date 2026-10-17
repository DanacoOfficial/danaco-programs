---
name: pyrefly
description: "Sprawdza typy Pythona bardzo szybko (Pyrefly 1.3.1 od Meta, silnik w Rust, wielowątkowy): całe duże repozytorium w ułamku sekundy, linia bazowa znanych błędów (--baseline), wyciszanie hurtem (suppress), sprawdzanie fragmentu kodu (snippet), raport JSON, SARIF, JUnit, migracja konfiguracji z mypy i pyright (init), serwer LSP. Używaj zawsze, gdy pada „sprawdź typy dużego repozytorium”, „mypy jest za wolne”, „wprowadź kontrolę typów do starego kodu bez ściany błędów”, „pyrefly”, także jako szybkiej kontroli typów w pętli pracy agenta."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0831
  program: pyrefly
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.3.1"
---

# pyrefly

Kontroler typów Pythona z silnikiem w Rust. Na repozytorium `pip` (404 pliki, 134 tys. wierszy)
skończył w 0,3 s, gdy zimny `mypy` potrzebował 2,4 s, a `basedpyright` 3,3 s i 40 s czasu procesora.
Najważniejsza rzecz do zapamiętania: **bez pliku konfiguracji działa w łagodnym presecie `basic`
i nie zgłasza błędów argumentów ani przypisań** — zielony wynik nic wtedy nie znaczy.

## 1. Kiedy pyrefly, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| typy dużego repozytorium, szybka kontrola w pętli agenta | `pyrefly check --preset default` |
| projekt z dojrzałą konfiguracją mypy, wtyczki (Django, pydantic) | `mypy` |
| najsurowsze reguły i podpowiedzi w edytorze | `basedpyright` |
| styl, nieużywane importy | `ruff` |
| zależności zadeklarowane a importowane | `deptry` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pyrefly` (skrypt) → `kod/pyrefly/srodowisko/bin/pyrefly` |
| wersja | `pyrefly 1.3.1` |
| konfiguracja | `pyrefly.toml` albo `[tool.pyrefly]` w `pyproject.toml` |
| środowisko domyślne | interpreter `python3` z `PATH` (środowisko `narzedzia`) — pakiety projektu tylko z `--python-interpreter-path` |

## 3. Zasady pracy

1. Bez konfiguracji zawsze `--preset default` (albo `strict`). Komunikat `No pyrefly.toml found —
   using preset basic` oznacza kontrolę pozorną. Dotyczy też `pyrefly snippet`.
2. W projekcie załóż konfigurację `pyrefly init --non-interactive .` — bez tej flagi `init` po
   znalezieniu błędów pyta `Would you like to suppress them? (y/N)` i w skrypcie zjada jego dalszą
   treść jako odpowiedź. Z istniejącej konfiguracji mypy lub pyright `init` przenosi ustawienia.
3. Pakiety projektu: `--python-interpreter-path .venv/bin/python`; inaczej `[missing-import]`.
4. Jeśli w wyniku dominuje `missing-import`, popraw ścieżki (`--search-path`, interpreter), zanim
   zaczniesz czytać pozostałe błędy.
5. Stary kod: linia bazowa `--baseline baza.json --update-baseline`, potem `--baseline baza.json`
   zgłasza tylko nowe błędy. Trzymaj ją w repozytorium i zmniejszaj przy każdej poprawce.
6. Kody wyjścia: 0 brak błędów, 1 błędy. Do maszynowego przetwarzania `--output-format json`
   (`{"errors": [...]}`, pole `name` = kod reguły), w CI `sarif`, `junit-xml`, `github`.
7. Liczby błędów nie są porównywalne między pyrefly, mypy i basedpyright — porównuj stan jednego
   narzędzia przed i po zmianie.

## 4. Przepisy

### Przepis 1: preset `basic` przepuszcza błąd, `default` go łapie

```bash przepis
printf 'def dodaj(a: int, b: int) -> int:\n    return a + b\n\n\nwynik: int = dodaj(2, "trzy")\n' > glowny.py
pyrefly check glowny.py 2>&1 | grep -E 'INFO [0-9]+ error|preset'
pyrefly check --preset default glowny.py || echo "kod=$?"
# oczekiwane: INFO 0 errors
# oczekiwane: using preset `basic`
# oczekiwane: [bad-argument-type]
# oczekiwane: kod=1
```

### Przepis 2: konfiguracja bez pytań i sprawdzenie projektu

```bash przepis
printf 'def dodaj(a: int, b: int) -> int:\n    return a + b\n\n\nwynik: int = dodaj(2, "trzy")\n' > glowny.py
pyrefly init --non-interactive . < /dev/null 2>&1 | grep -E 'New config|INFO [0-9]'
pyrefly check 2>&1 | grep -E 'bad-argument-type|INFO [0-9]' || true
# oczekiwane: New config written to
# oczekiwane: [bad-argument-type]
# oczekiwane: INFO 1 error
```

Po `init` sam `pyrefly check` sprawdza pełnym zestawem reguł, bez `--preset`.

### Przepis 3: linia bazowa i wyciszanie hurtem

```bash przepis
printf 'def dodaj(a: int, b: int) -> int:\n    return a + b\n\n\nwynik: int = dodaj(2, "trzy")\n' > glowny.py
pyrefly init --non-interactive . < /dev/null > /dev/null 2>&1
pyrefly check --baseline baza.json --update-baseline > /dev/null 2>&1 || true
pyrefly check --baseline baza.json 2>&1 | grep 'INFO [0-9]'
printf 'z: str = 5\n' >> glowny.py
pyrefly check --baseline baza.json 2>&1 | grep -E 'bad-assignment' || true
pyrefly suppress > /dev/null 2>&1 && grep -c 'pyrefly: ignore' glowny.py
# oczekiwane: INFO 0 errors
# oczekiwane: [bad-assignment]
# oczekiwane: 2
```

`suppress` dopisuje `# pyrefly: ignore [kod]` nad każdym błędem — przydatne przy migracji, ale każde
takie wyciszenie to dług; linia bazowa zostawia kod czysty.

### Przepis 4: pakiety projektu z jego środowiska

```bash przepis
python3 -m venv --without-pip srodowisko
SP=$(srodowisko/bin/python -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')
mkdir -p "$SP/rabaty" && : > "$SP/rabaty/py.typed"
printf 'def licz(c: float) -> float:\n    return c * 0.9\n' > "$SP/rabaty/__init__.py"
printf 'from rabaty import licz\n\nwynik: str = licz(10.0)\n' > app.py
pyrefly check --preset default app.py 2>&1 | grep -E 'ERROR' || true
pyrefly check --preset default --python-interpreter-path srodowisko/bin/python app.py 2>&1 | grep -E 'ERROR' || true
# oczekiwane: Cannot find module `rabaty` [missing-import]
# oczekiwane: `float` is not assignable to `str` [bad-assignment]
```

Środowisko o nazwie `.venv` (albo `venv`) w katalogu projektu pyrefly 1.3 znajduje sam — wtedy oba
polecenia dają już błąd typu. Środowisko w innym miejscu albo o innej nazwie trzeba wskazać
`--python-interpreter-path`.

### Przepis 5: fragment kodu i raport JSON

```bash przepis
pyrefly snippet --preset default 'x: int = "napis"' 2>&1 | grep -E 'bad-assignment' || true
printf 'def f(a: int) -> str:\n    return a\n' > m.py
pyrefly check --preset default m.py --output-format json 2> /dev/null | python3 -c "import json,sys; [print(e['name'], e['line']) for e in json.load(sys.stdin)['errors']]" || true
# oczekiwane: [bad-assignment]
# oczekiwane: bad-return 2
```

`snippet` przyjmuje kod jako argument, nie ze stdin.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `0 errors` przy oczywistym błędzie | preset `basic` bez konfiguracji | `--preset default` albo `pyrefly init --non-interactive` |
| skrypt urywa się po `pyrefly init` | pytanie `(y/N)` czyta resztę skryptu ze stdin | `--non-interactive`, `< /dev/null` |
| setki `[missing-import]` | brak środowiska projektu albo zły katalog główny pakietu | `--python-interpreter-path`, `--search-path .` |
| `echo kod \| pyrefly snippet` nie działa | kod jest argumentem pozycyjnym | `pyrefly snippet 'kod'` |
| inne liczby błędów niż mypy | inne reguły domyślne | porównuj jedno narzędzie w czasie |
| nowe błędy giną w starych | brak linii bazowej | `--baseline` w CI |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/porownanie-i-wdrazanie.md` | pomiar wykrywalności i szybkości wobec mypy i basedpyright, podkomendy (`infer`, `stubgen`, `dump-config`, `lsp`), opcje `check` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyrefly` · danaco-id-0831 · plik `SKILL.md`
