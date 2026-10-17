---
name: scc
description: "Liczy pliki, wiersze kodu, komentarzy i puste oraz złożoność cyklomatyczną w podziale na języki (ponad 300) albo na pliki (scc 4.1.0), szacuje koszt COCOMO, liczy unikalne wiersze (ULOC, DRYness), a w repozytorium git robi raporty hotspotów, sprzężeń plików i autorów (bus factor); wynik w tabeli, JSON, CSV, SQL, OpenMetrics i jako samodzielny raport HTML. Używaj zawsze, gdy pada „ile linii kodu”, „w jakich językach jest projekt”, „które pliki są najbardziej złożone”, „co zmienia się razem z tym plikiem”, „kto zna ten kod”, przed planowaniem dużej zmiany, wyceną albo podziałem pracy między agentów — zamiast cloc i tokei."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/scc), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0868
  program: scc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.1.0"
---

# scc — statystyki kodu, złożoność i raporty z historii git

scc (Go, równoległy) przechodzi katalog, rozpoznaje język po rozszerzeniu i szebangu, i liczy
pliki, wiersze, puste, komentarze, kod oraz złożoność — sumę słów kluczowych rozgałęzień (`if`,
`for`, `case`, `&&`, `||`…). Złożoność jest przybliżona (bez parsera): służy do porównań „który
plik bardziej pogmatwany”, nie jako metryka bezwzględna. Respektuje `.gitignore` i `.ignore` także
poza repozytorium git; domyślnie pomija `.git`, `.hg`, `.svn`. Niczego nie zapisuje bez `-o`
albo `--report`.

## Kiedy sięgać, a kiedy po inny program

- Rozmiar i skład językowy projektu, orientacja przed pierwszą edycją nieznanego repozytorium,
  wycena rzędu wielkości, podział pracy według masy kodu — `scc`.
- Złożoność **funkcji** z progami i listą funkcji do rozbicia — `lizard`; dla Pythona oceny A–F —
  `radon`. Kolejność: `scc --by-file -s complexity` wskazuje plik, `lizard plik` — funkcję.
- Błędy w kodzie — linter języka (`ruff`, `eslint`, `golangci-lint`, `shellcheck`) albo `danaco-quality-check`.
- Rozmiar repozytorium git (obiekty, historia, duże bloby) — `git-sizer`; analiza historii w stylu
  „code as a crime scene” — `code-maat`.
- `cloc` nie ma w katalogu — `scc` daje te same liczby i format `cloc-yaml`; `tokei` jest osobnym programem
  (szybkie liczenie wierszy według języków), `scc` dodaje złożoność i wycenę.

## Sposób użycia

```bash przepis
mkdir -p src node_modules/x
printf 'def f(x):\n    """Opis."""\n    # komentarz\n    if x and x > 1:\n        return 1\n    return 0\n' > src/a.py
printf 'function g(a){ if(a){return 1} }\n' > node_modules/x/i.js
scc --no-cocomo -f csv .
scc --no-cocomo -f csv --exclude-dir node_modules .
# oczekiwane: JavaScript,1,1,0,0,1
# oczekiwane: Python,6,4,2,0,2
```

Bez `.gitignore` scc liczy `node_modules`, `dist/`, `target/` — wykluczaj je `--exclude-dir`
(lista po przecinku). Docstring Pythona liczy jako komentarz (tu 2 komentarze: docstring i `#`).
Tabela tekstowa używa separatorów zgodnych z lokalizacją (`21 041 bytes`, `0,76`) — w skryptach
czytaj `-f csv` albo `-f json2`.

### Najbardziej złożone pliki i wynik do skryptu

```bash przepis
mkdir -p src
printf 'def a(x):\n    if x:\n        return 1\n    for i in x:\n        if i:\n            return i\n    return 0\n' > src/zlozony.py
printf 'def b():\n    return 1\n' > src/prosty.py
scc --by-file -s complexity --no-cocomo -f csv . | sed -n 2p
scc --by-file -f json2 . | python3 -c 'import json, sys
d = json.load(sys.stdin)
for j in d["languageSummary"]:
    for f in j["Files"]:
        if f["Complexity"] > 2: print("za zlozony:", f["Location"], f["Complexity"])
'
# oczekiwane: Python,src/zlozony.py,zlozony.py
# oczekiwane: za zlozony: src/zlozony.py 3
```

`json2` ma klucze `languageSummary`, `estimatedCost`, `estimatedScheduleMonths`,
`estimatedPeople`; każdy język: `Name`, `Count`, `Lines`, `Code`, `Comment`, `Blank`,
`Complexity`, `WeightedComplexity`, `Bytes`, `ULOC`, a z `--by-file` tablicę `Files`. Na tym zbuduj
kontrolę progową w CI — sam scc nie ma progów i zawsze kończy się kodem 0.

### Raporty z historii git

```bash przepis
git init -q && printf 'def f(x):\n    if x:\n        return 1\n    return 0\n' > a.py
git add -A && git -c user.email=jan@example.com -c user.name=Jan commit -qm start
sed -i 's/return 1/return 2/' a.py && git -c user.email=jan@example.com -c user.name=Jan commit -qam zmiana
scc --hotspots --depth 500 .
scc --by-author .
# oczekiwane: Hotspots · last 2 commits
# oczekiwane: Bus factor 1 · Jan
```

| Flaga | Raport |
|---|---|
| `--hotspots` | pliki według złożoność × częstość zmian — tam szukaj ryzyka regresji |
| `--coupling` | pary plików zmieniane razem |
| `--coupling-for PLIK` | co zwykle zmienia się razem z danym plikiem (zasięg zmiany) |
| `--coupling-weighted` | sprzężenia ważone złożonością (pomija churn plików danych) |
| `--by-author` | autorzy, udział, bus factor, ostatnio edytujący |
| `--depth N` | okno historii (domyślnie 1000 commitów, `0` = cała, na dużych repozytoriach wolno) |
| `--buckets N` | rozdzielczość osi czasu |

Poza repozytorium git te raporty nie mają danych.

## Pozostałe opcje

| Opcja | Działanie |
|---|---|
| `-i py,go` / `-M REGEX` | tylko te rozszerzenia / pomiń pliki pasujące (np. `'_test\.go$'`) |
| `--count-as njk:html` | nieznane rozszerzenie jako język |
| `--count-as-pattern '*_test.go:Testy Go:Go'` | wzorzec ścieżek jako osobna kategoria |
| `--no-gen`, `--no-min` | pomiń pliki wygenerowane i zminifikowane |
| `--no-complexity` | bez złożoności (szybciej na ogromnych drzewach) |
| `--uloc`, `--dryness` | unikalne wiersze i wskaźnik powtarzalności (dużo kopiuj-wklej = niski) |
| `--avg-wage N`, `--cocomo-project-type T` | strojenie COCOMO (`organic`, `semi-detached`, `embedded`) |
| `-f FORMAT`, `-o PLIK` | `tabular`, `wide`, `csv`, `json`, `json2`, `cloc-yaml`, `html`, `html-table`, `sql`, `sql-insert`, `openmetrics` |
| `--report=PLIK`, `--report-title`, `--report-skip cocomo` | samodzielny raport HTML |
| `--verbose` | m.in. pliki pominięte z powodu nieznanego rozszerzenia |

Stałe flagi projektu trzymaj w `./.sccconfig` (jedna flaga w wierszu); globalny plik wskazuje
`SCC_CONFIG_PATH`. Flagi z wiersza poleceń mają pierwszeństwo.

## Pułapki

- Raport zapisany w liczonym katalogu (`--report=r.html .`) wejdzie do kolejnych pomiarów jako
  HTML — wyniki kieruj do `$TMPDIR`; `~` jest zamknięty do zapisu.
- COCOMO wynika wyłącznie z liczby wierszy — to rząd wielkości, nie kosztorys; w raporcie dla
  klienta `--no-cocomo` albo `--report-skip cocomo`.
- Markdown: tekst i bloki kodu są razem liczone jako `Code`.
- Przy porównaniu ze starszym raportem z tokei pamiętaj o różnicach: tokei liczy docstringi Pythona
  jako kod, a tekst Markdown jako komentarze.
- W raporcie podawaj datę, wersję (`scc 4.1.0`) i listę wykluczeń — bez nich liczby są
  nieporównywalne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scc` · danaco-id-0868 · plik `SKILL.md`
