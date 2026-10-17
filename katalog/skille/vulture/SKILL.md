---
name: vulture
description: "Wskazuje martwy kod w Pythonie w skali całego projektu (vulture 2.16): nieużywane funkcje, klasy, metody, zmienne, importy i kod nieosiągalny po return, z pewnością 60–100%, --min-confidence do kontroli, --make-whitelist dla wywołań dynamicznych, --ignore-names i --ignore-decorators dla frameworków, konfiguracja [tool.vulture] w pyproject.toml. Używaj zawsze, gdy pada „martwy kod”, „nieużywane funkcje”, „co można usunąć”, „sprzątanie przed refaktoryzacją”, „ile kodu nikt nie woła”, albo przy audycie jakości projektu Pythona, także gdy użytkownik nie wymienia vulture. Pojedyncze nieużywane importy i zmienne przy codziennym lincie wyłapuje ruff."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0908
  program: vulture
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.16"
---

# vulture

Analiza statyczna, która szuka nazw zdefiniowanych, ale nigdzie w analizowanym kodzie nieużywanych.
Każde ustalenie ma pewność: 100% to kod nieosiągalny, 90% nieużywany import, 60% „nikt w podanych
plikach tego nie wywołuje” — czyli także wywołania dynamiczne, których vulture nie widzi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/vulture` → `kod/python-jakosc/srodowisko/bin/vulture` |
| wersja | vulture 2.16 (środowisko `python-jakosc`, Python 3.13.15) |
| kody wyjścia | 0 brak ustaleń, 3 są ustalenia, 1 błąd wywołania |

## Kiedy vulture, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| nieużywane funkcje, klasy i metody w całym projekcie | `vulture` |
| nieużywany import albo zmienna w pliku przy codziennym lincie | `ruff` (F401, F841) |
| nieużywane zależności w `pyproject.toml` | `deptry` |
| złożoność funkcji | `lizard`, `radon` |
| martwy kod Go, JS/TS | `deadcode`, `knip` |

## Zasady pracy

1. Podawaj cały kod, który może wywoływać analizowane funkcje — także `tests/` i skrypty. Funkcja
   wołana tylko z pominiętego katalogu wychodzi jako martwa.
2. Ustalenia 60% przeglądaj ręcznie: dekoratory frameworków (Django, FastAPI, pytest, Celery),
   `getattr`, wtyczki i punkty wejścia są niewidoczne dla vulture.
3. Fałszywych alarmów nie usuwaj z kodu, tylko wycisz: `--ignore-names`, `--ignore-decorators` albo
   plik białej listy z `--make-whitelist`, przejrzany i zatwierdzony w repozytorium.
4. Kontrola w CI: `--min-confidence 80` (importy i kod nieosiągalny) albo biała lista i pełny próg.
5. Kod nieosiągalny (100%) usuwaj bez wahania.

## Przepisy

### Ustalenia i poziomy pewności

```bash przepis
printf 'import os\nimport sys\n\n\ndef uzywana():\n    return sys.argv\n\n\ndef nieuzywana_funkcja():\n    zmienna_nieuzywana = 1\n    return 2\n\n\ndef po_return():\n    return 1\n    print("martwy")\n\n\nprint(uzywana(), po_return())\n' > kod.py
vulture kod.py || echo "kod=$?"
# oczekiwane: kod.py:1: unused import 'os' (90% confidence)
# oczekiwane: kod.py:9: unused function 'nieuzywana_funkcja' (60% confidence)
# oczekiwane: unreachable code after 'return' (100% confidence)
# oczekiwane: kod=3
```

### Kontrola z progiem pewności

```bash przepis
printf 'import os\n\n\ndef nieuzywana():\n    return 1\n' > kod.py
vulture --min-confidence 80 kod.py || echo "kod=$?"
printf 'def nieuzywana():\n    return 1\n' > kod.py
vulture --min-confidence 80 kod.py && echo "czysto"
# oczekiwane: unused import 'os' (90% confidence)
# oczekiwane: kod=3
# oczekiwane: czysto
```

### Biała lista dla wywołań dynamicznych

```bash przepis
printf 'def zadanie_nocne():\n    return 1\n' > zadania.py
vulture --make-whitelist zadania.py > biala_lista.py || true
cat biala_lista.py
vulture zadania.py biala_lista.py && echo "0 ustaleń"
# oczekiwane: zadanie_nocne  # unused function (zadania.py:1)
# oczekiwane: 0 ustaleń
```

Białą listę przejrzyj przed zatwierdzeniem: zostaw w niej tylko to, co jest wołane dynamicznie,
a naprawdę martwy kod usuń z projektu.

### Dekoratory frameworka i konfiguracja w pyproject.toml

```bash przepis
mkdir -p app
printf 'def route(f):\n    return f\n\n\n@route\ndef widok():\n    return 1\n' > app/widoki.py
vulture app || echo "kod=$?"
vulture app --ignore-decorators '@route' && echo "dekorator wyciszony"
printf '[tool.vulture]\nmin_confidence = 80\npaths = ["app"]\n' > pyproject.toml
vulture && echo "konfiguracja z pyproject.toml"
# oczekiwane: unused function 'widok' (60% confidence)
# oczekiwane: dekorator wyciszony
# oczekiwane: konfiguracja z pyproject.toml
```

Typowe wyciszenia: `--ignore-decorators '@app.route,@pytest.fixture,@*.task'`,
`--ignore-names 'visit_*,test_*'`. `--exclude 'migrations,*_pb2.py'` pomija kod generowany.
`--sort-by-size` porządkuje funkcje i klasy według liczby wierszy — największy martwy kod najpierw.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| widok, zadanie albo fixture „nieużywane” | wywołanie przez dekorator frameworka | `--ignore-decorators` albo biała lista |
| funkcja wołana z testów zgłoszona | testów nie podano w ścieżkach | dodaj `tests/` do ścieżek |
| setki ustaleń 60% w starym projekcie | brak progu i białej listy | `--min-confidence 80`, potem biała lista |
| zmienna z rozpakowania krotki | `a, b = f()` z nieużywanym `b` | nazwij `_` albo `_b` |
| kod w skrypcie CI zawsze kończy się błędem | kod 3 przy ustaleniach | traktuj 3 jako „są ustalenia”, 1 jako błąd |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vulture` · danaco-id-0908 · plik `SKILL.md`
