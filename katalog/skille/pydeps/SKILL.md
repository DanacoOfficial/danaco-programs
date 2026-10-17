---
name: pydeps
description: "Rysuje graf importów pakietu Pythona (pydeps 3.0.8, Graphviz dot) do SVG albo PNG i wypisuje zależności modułów jako JSON: --show-cycles pokazuje tylko cykle importów, --max-bacon ogranicza odległość od pakietu, --only i -x zawężają moduły, --cluster grupuje zależności zewnętrzne, --rankdir LR obraca graf, --externals wypisuje bezpośrednie zależności zewnętrzne. Na serwerze zawsze z --noshow, bo bez niego otwiera przeglądarkę obrazów (GIMP) i zawiesza zadanie. Używaj zawsze, gdy trzeba zobaczyć architekturę pakietu Pythona, znaleźć cykle importów, sprawdzić, kto importuje moduł, albo przygotować diagram zależności do dokumentacji, także gdy użytkownik nie wymienia pydeps. Egzekwowanie reguł warstw w CI robi lint-imports."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0827
  program: pydeps
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.0.8"
---

# pydeps

Analizuje importy pakietu (przez bytecode modułów) i rysuje graf zależności programem `dot`
z Graphviz. Daje obraz do przeglądu i dokumentacji oraz dane JSON do dalszej obróbki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pydeps` → `kod/python-jakosc/srodowisko/bin/pydeps`; nakładka dopisuje `/usr/bin` do PATH dla `dot` |
| wersja | pydeps v3.0.8 (środowisko `python-jakosc`, Python 3.13.15) |
| formaty | `-T svg` (domyślny), `-T png`; kod `dot` przez `--show-dot` albo `--dot-output plik` |
| wyświetlanie | bez `--noshow` wywołuje `xdg-open`, który na serwerze uruchamia GIMP i blokuje zadanie |

## Kiedy pydeps, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| obraz grafu importów, cykle, mapa architektury | `pydeps` |
| reguły warstw i zakazane importy jako kontrola w CI | `lint-imports` |
| kto zależy od pliku, liczony szybko w CI | `ruff analyze graph --direction dependents` |
| zależności JS i TS | `depcruise`, `madge` |
| nieużywane i brakujące zależności pakietów | `deptry` |

## Zasady pracy

1. Zawsze `--noshow` (albo `no_show = true` w `[tool.pydeps]`) i `-o plik`. W skryptach dodatkowo
   `timeout`, bo zapomniane `--noshow` zawiesza zadanie na przeglądarce obrazów.
2. Analizuj pakiet z `__init__.py`, uruchamiając pydeps z katalogu, z którego pakiet da się
   zaimportować. Luźne skrypty dają graf z jednym węzłem.
3. Duży projekt: zacznij od `--show-cycles`, potem `--max-bacon 1` albo `--only pakiet.modul`;
   pełny graf setek modułów jest nieczytelny.
4. Biblioteka standardowa jest domyślnie pominięta (`--pylib` ją dołącza), zależności zewnętrzne
   są w grafie — `-x 'django*'` je wyklucza, `--cluster` grupuje.

## Przepisy

### Graf do SVG

```bash przepis
mkdir -p sklep/dane sklep/widoki
: > sklep/__init__.py; : > sklep/dane/__init__.py; : > sklep/widoki/__init__.py
printf 'from sklep.dane import modele\n' > sklep/widoki/strona.py
printf 'import json\n' > sklep/dane/modele.py
timeout 60 pydeps sklep --noshow -o graf.svg
grep -o 'sklep_widoki_strona' graf.svg | head -1
# oczekiwane: sklep_widoki_strona
```

### Tylko cykle importów

```bash przepis
mkdir -p sklep/dane sklep/widoki
: > sklep/__init__.py; : > sklep/dane/__init__.py; : > sklep/widoki/__init__.py
printf 'from sklep.dane import modele\n' > sklep/widoki/strona.py
printf 'from sklep.widoki import strona\n' > sklep/dane/modele.py
timeout 60 pydeps sklep --noshow --show-cycles --show-dot --no-output | grep -- '->'
# oczekiwane: sklep_dane_modele -> sklep_widoki_strona
# oczekiwane: sklep_widoki_strona -> sklep_dane_modele
```

Każda para strzałek w obie strony to cykl. Cykl między warstwami usuwa się przeniesieniem wspólnego
kodu do trzeciego modułu albo importem wewnątrz funkcji.

### Zależności jako JSON

```bash przepis
mkdir -p sklep/dane sklep/widoki
: > sklep/__init__.py; : > sklep/dane/__init__.py; : > sklep/widoki/__init__.py
printf 'from sklep.dane import modele\n' > sklep/widoki/strona.py
printf 'import json\n' > sklep/dane/modele.py
timeout 60 pydeps sklep --noshow --show-deps --no-output | jq -r '."sklep.dane.modele".imported_by[]'
# oczekiwane: sklep.widoki.strona
```

Klucze JSON to moduły, pola `imports`, `imported_by`, `bacon` (odległość od pakietu) i `path`.

### Zawężanie i układ grafu, PNG

```bash przepis
mkdir -p sklep/dane sklep/widoki
: > sklep/__init__.py; : > sklep/dane/__init__.py; : > sklep/widoki/__init__.py
printf 'from sklep.dane import modele\n' > sklep/widoki/strona.py
printf 'import json\n' > sklep/dane/modele.py
timeout 60 pydeps sklep --noshow --max-bacon 1 --rankdir LR -T png -o graf.png
file graf.png | grep -o 'PNG image data'
printf '[tool.pydeps]\nmax_bacon = 2\nno_show = true\n' > pyproject.toml
timeout 60 pydeps sklep -o z-konfiguracji.svg && test -s z-konfiguracji.svg && echo "konfiguracja pyproject"
# oczekiwane: PNG image data
# oczekiwane: konfiguracja pyproject
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zadanie wisi, w procesach `xdg-open` i `gimp` | brak `--noshow` | `--noshow`; zakończ `xdg-open` i jego potomków |
| `UserWarning: Unknown config keys: {'noshow'}` | klucz w `[tool.pydeps]` | `no_show = true` (z podkreśleniem) |
| graf z jednym węzłem | analizowany plik, nie pakiet | katalog z `__init__.py`, uruchom z katalogu nadrzędnego |
| nieczytelny graf setek modułów | pełna głębokość | `--max-bacon 1`, `--only`, `--show-cycles`, `-x` |
| brak modułów biblioteki standardowej | domyślnie pominięte | `--pylib` |
| `dot: command not found` przy wywołaniu z pominięciem nakładki | brak `/usr/bin` w PATH | wołaj `pydeps` z `bin/` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pydeps` · danaco-id-0827 · plik `SKILL.md`
