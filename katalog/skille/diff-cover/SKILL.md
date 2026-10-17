---
name: diff-cover
description: "Liczy pokrycie testami tylko wierszy zmienionych względem gałęzi bazowej (diff-cover 10.6.0): łączy git diff z raportem pokrycia Cobertura XML, lcov albo JaCoCo z dowolnego języka, wypisuje pliki z brakującymi wierszami, raport HTML, JSON i Markdown do komentarza w PR, próg --fail-under jako kontrola w CI. Używaj zawsze, gdy pytanie brzmi: czy nowy kod w PR ma testy, próg pokrycia zmian zamiast całego projektu, które dodane wiersze nie są testowane, raport pokrycia diffu dla przeglądu, także gdy użytkownik nie wymienia diff-cover."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie diff-cover; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1013
  program: diff-cover
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "10.6.0"
---

# diff-cover

W dużym, starym projekcie wymóg „80% pokrycia całości” jest nierealny, a „80% pokrycia tego, co
zmieniasz” — już tak. `diff-cover` bierze `git diff` względem gałęzi bazowej i gotowy raport
pokrycia, a liczy procent tylko dla dodanych i zmienionych wierszy. Testów nie uruchamia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `diff-cover` → `/danaco-nexus/danaco-programs/kod/python-jakosc/srodowisko/bin/diff-cover` |
| wersja | 10.6.0 |
| wejście | Cobertura XML (`coverage xml`, `gcovr --xml`, `cargo llvm-cov --cobertura`), lcov (`coverage lcov`, `cargo llvm-cov --lcov`, `lcov`), JaCoCo XML |
| kody | 0; 1 gdy wynik poniżej `--fail-under` albo błąd git |

Siostrzane `diff-quality` (ta sama zasada dla wyników linterów) leży w środowisku `/danaco-nexus/danaco-programs/kod/python-jakosc/srodowisko/bin/diff-quality`, bez nakładki w `bin/`.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `--compare-branch GAŁĄŹ` | baza porównania; **domyślnie `origin/main`** |
| `--fail-under N` | kod 1, gdy pokrycie zmian < N% |
| `--format html:PLIK,json:PLIK,markdown:PLIK` | raporty w plikach (kilka naraz, po przecinku) |
| `--show-uncovered` | niepokryte wiersze z kodem na konsoli |
| `--include`, `--exclude` | wzorce plików |
| `--src-roots KATALOG` | korzenie źródeł, gdy ścieżki w raporcie są względne |
| `--diff-file PLIK` | gotowy diff zamiast `git diff` (np. z systemu przeglądu) |
| `--ignore-staged`, `--ignore-unstaged`, `--include-untracked` | które zmiany drzewa roboczego liczyć |
| `--minimum-change N` | nie oceniaj, gdy zmieniono mniej niż N wierszy |
| `-q` | tylko błędy i niepowodzenia |

## Przepisy

`scripts/repo-probne.sh` zakłada repozytorium: gałąź `main` z `dodaj()` i testem, gałąź `zmiana`
z nową funkcją `mnoz()` bez testu, a potem zbiera pokrycie (`coverage.xml`, `cov.lcov`).

### Pokrycie tylko zmian

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" repo > /dev/null && cd repo
diff-cover coverage.xml --compare-branch=main
# oczekiwane: Diff: main...HEAD, staged and unstaged changes
# oczekiwane: modul.py (50.0%): Missing lines 6
# oczekiwane: Coverage: 50%
```

Wiersz z `def mnoz` liczy się jako pokryty (wykonuje się przy imporcie), ciało — nie.

### Kontrola w CI

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" repo > /dev/null && cd repo
kod=0; diff-cover coverage.xml --compare-branch=main --fail-under=80 -q || kod=$?
echo "kod=$kod"
# oczekiwane: Failure. Coverage is below 80%.
# oczekiwane: kod=1
```

### Raporty JSON, HTML i Markdown

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" repo > /dev/null && cd repo
diff-cover coverage.xml --compare-branch=main -q --format html:raport.html,json:raport.json,markdown:raport.md
python3 -I -c 'import json; d=json.load(open("raport.json")); print(d["total_percent_covered"], d["src_stats"]["modul.py"]["violation_lines"])'
ls raport.*
# oczekiwane: 50 [6]
# oczekiwane: raport.md
```

Markdown wklejasz jako komentarz w PR; HTML podświetla niepokryte wiersze w kodzie.

### Raport lcov z innego narzędzia

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" repo > /dev/null && cd repo
diff-cover cov.lcov --compare-branch=main | grep -E 'Missing lines|Coverage:'
# oczekiwane: Missing lines 6
# oczekiwane: Coverage: 50%
```

Ten sam wynik z lcov — tak samo działa dla `cargo llvm-cov --lcov` (Rust) czy `lcov` (C/C++).

### Brak domyślnej gałęzi origin/main

```bash przepis
bash "$SKILL_DIR/scripts/repo-probne.sh" repo > /dev/null && cd repo
kod=0; diff-cover coverage.xml > wynik.txt 2>&1 || kod=$?
grep -o 'origin/main...HEAD' wynik.txt | head -1; echo "kod=$kod"
# oczekiwane: origin/main...HEAD
# oczekiwane: kod=1
```

Repozytorium bez zdalnego `origin` albo z gałęzią `master` wymaga `--compare-branch`.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| ślad błędu z `origin/main...HEAD` | domyślna baza nie istnieje | `--compare-branch=main` (albo `origin/master`) |
| „No lines with coverage information in this diff” | ścieżki w raporcie nie pasują do ścieżek w git | raport z korzenia repozytorium albo `--src-roots` |
| kod 0 mimo niskiego pokrycia | brak progu | `--fail-under N` |
| stare liczby | `coverage.xml` sprzed ostatnich zmian | zbierz pokrycie po ostatnim commicie |
| w CI porównanie z nieaktualną bazą | płytki klon bez gałęzi bazowej | `git fetch origin main` przed `diff-cover` |
| `--html-report` z przykładów w sieci | starsza składnia | `--format html:plik.html` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/repo-probne.sh](scripts/repo-probne.sh) | gdy chcesz sprawdzić środowisko albo pokazać pokrycie zmian na gotowym repozytorium z gałęzią bazową |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `diff-cover` · danaco-id-1013 · plik `SKILL.md`
