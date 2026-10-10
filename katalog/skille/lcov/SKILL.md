---
name: lcov
description: "Zbiera pokrycie testami kodu C i C++ z danych gcov do pliku .info (LCOV 2.0) i tworzy z niego raport HTML programem genhtml: linia bazowa zerowa dla plików nigdy niewykonanych, łączenie przebiegów (-a), wycinanie testów i nagłówków systemowych (--remove, --extract), zerowanie liczników, podsumowanie i tabela w terminalu, pokrycie gałęzi przez --rc branch_coverage=1, własny tytuł raportu. Używaj zawsze, gdy pada: raport HTML pokrycia C/C++ z podświetleniem wierszy, plik lcov.info do Codecov, SonarQube lub CI, połącz pokrycie z kilku zestawów testów, które pliki nie mają żadnych testów — także gdy użytkownik nie wymienia lcov."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie lcov i genhtml; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1032
  program: lcov
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.0-1"
---

# lcov — plik .info i raport genhtml

lcov to klasyczny potok pokrycia dla GCC: `lcov --capture` zbiera liczniki z plików `.gcda` do pliku
śladu `.info`, operacje na plikach śladu łączą, wycinają i podsumowują dane, a `genhtml` robi z nich
raport HTML z kolorowym podświetleniem wierszy. Format `.info` przyjmują Codecov, SonarQube,
`diff-cover` i wiele wtyczek CI.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `lcov` → `/usr/bin/lcov`, `genhtml` → `/usr/bin/genhtml` (pakiet systemowy lcov) |
| wersja | LCOV 2.0-1, gcov 15.2.0 |
| wejście | `.gcno` (kompilacja z `--coverage`) i `.gcda` (uruchomione testy) |
| kody wyjścia | 0; 1 przy błędzie danych (np. pusty plik śladu) — LCOV 2.0 jest surowszy niż 1.x |
| uwaga | „Message summary” trafia na stdout — przy przetwarzaniu wyjścia filtruj wiersze |

## Polecenia (z `lcov --help`, `genhtml --help`)

| Polecenie | Znaczenie |
|---|---|
| `lcov -c -d KATALOG -o PLIK.info` | zbierz liczniki z `.gcda` |
| `lcov -c -i -d KATALOG -o zero.info` | linia bazowa zerowa: wszystkie pliki z `.gcno`, także nigdy niewykonane |
| `lcov -a A.info -a B.info -o razem.info` | połącz pliki śladu (przebiegi, zestawy testów, maszyny CI) |
| `lcov --remove PLIK 'WZORZEC' -o …` / `--extract PLIK 'WZORZEC' -o …` | usuń / zostaw pliki pasujące do wzorca |
| `lcov -z -d KATALOG` | wyzeruj liczniki (usuwa `.gcda`) przed kolejnym przebiegiem |
| `lcov --summary PLIK`, `lcov -l PLIK` | podsumowanie / tabela na plik |
| `--rc branch_coverage=1` | dane gałęzi — przy **każdym** wywołaniu lcov |
| `--ignore-errors TYPY` | kontynuuj mimo błędów danych (`mismatch`, `unused`, `empty`) |
| `--no-external`, `-b KATALOG` | pomiń pliki spoza katalogu źródeł / baza ścieżek względnych |
| `genhtml PLIK -o KATALOG` | raport HTML; `-t TYTUŁ`, `--branch-coverage`, `--legend`, `--flat`, `-s` |

## Przepisy

`scripts/projekt-probny.sh KATALOG` zakłada `src/kwoty.c` (z funkcją nieużywaną) i test
`tests/test_kwoty.c`, kompiluje z `--coverage -O0 -g` i uruchamia test.

### Zbieranie i podsumowanie

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
lcov -c -d . -o cov.info > zbieranie.txt 2>&1; echo "kod=$?"
lcov --summary cov.info 2> /dev/null | grep -E 'lines|functions'
# oczekiwane: kod=0
# oczekiwane: lines.......: 84.6% (11 of 13 lines)
# oczekiwane: functions...: 66.7% (2 of 3 functions)
```

### Wycięcie kodu testów i tabela

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
lcov -q -c -d . -o cov.info > /dev/null 2>&1
lcov -q --remove cov.info '*/tests/*' -o src.info > /dev/null 2>&1
lcov --list src.info 2> /dev/null | grep -E 'kwoty|Total'
# oczekiwane: kwoty.c     |71.4%      7|50.0%     2
# oczekiwane: Total:|71.4%      7|50.0%     2
```

Kod testów i nagłówki systemowe (`'/usr/*'`) zawyżają wynik — usuwaj je przed raportem.

### Linia bazowa zerowa: pliki bez żadnego testu

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
printf 'int raport(int x) {\n    return x * 2;\n}\n' > src/raport.c
gcc --coverage -O0 -g -c src/raport.c -o raport.o
lcov -q -c -i -d . -o zero.info > /dev/null 2>&1
lcov -q -c -d . -o przebieg.info > /dev/null 2>&1
lcov -q -a zero.info -a przebieg.info -o razem.info > /dev/null 2>&1
lcov -q --remove razem.info '*/tests/*' -o razem-src.info > /dev/null 2>&1
lcov --list przebieg.info 2> /dev/null | grep -c raport.c || true
lcov --list razem-src.info 2> /dev/null | grep -E 'raport|Total'
# oczekiwane: 0
# oczekiwane: raport.c    | 0.0%      2| 0.0%     1
# oczekiwane: Total:|55.6%      9|33.3%     3
```

Bez linii bazowej plik, którego żaden test nie załadował, w ogóle nie trafia do raportu i wynik
wychodzi zawyżony (71% zamiast 56%).

### Pokrycie gałęzi i dwa przebiegi

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
lcov -q -c -d . --rc branch_coverage=1 -o r1.info > /dev/null 2>&1
lcov -q -z -d . > /dev/null 2>&1
printf 'long brutto(long n, int s);\nint main(void) { return brutto(100, -5) == -1 ? 0 : 1; }\n' > tests/ujemna.c
gcc --coverage -O0 -g src/kwoty.c tests/ujemna.c -o ujemna && ./ujemna
lcov -q -c -d . --rc branch_coverage=1 -o r2.info > /dev/null 2>&1
lcov -q -a r1.info -a r2.info --rc branch_coverage=1 -o razem.info > /dev/null 2>&1
lcov -q --remove razem.info '*/tests/*' --rc branch_coverage=1 -o src.info > /dev/null 2>&1
lcov --summary r1.info --rc branch_coverage=1 2> /dev/null | grep branches
lcov --summary src.info --rc branch_coverage=1 2> /dev/null | grep branches
# oczekiwane: branches....: 62.5% (5 of 8 branches)
# oczekiwane: branches....: 100.0% (4 of 4 branches)
```

`--rc branch_coverage=1` pominięte na jednym etapie (zbieranie, łączenie, wycinanie, genhtml) gubi dane gałęzi.

### Raport HTML z tytułem

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
lcov -q -c -d . --rc branch_coverage=1 -o cov.info > /dev/null 2>&1
genhtml -q cov.info --branch-coverage -o html -t "Pokrycie kwoty" > /dev/null 2>&1; echo "kod=$?"
grep -o '<title>[^<]*' html/index.html; ls html/index.html
# oczekiwane: kod=0
# oczekiwane: <title>LCOV - Pokrycie kwoty
# oczekiwane: html/index.html
```

### Pusty plik śladu przerywa pracę

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
lcov -q -c -d . -o cov.info > /dev/null 2>&1
lcov --remove cov.info '*' -o pusty.info > blad.txt 2>&1 || echo "kod=$?"
grep -o 'no valid records found' blad.txt | head -1
lcov --remove cov.info '*' -o pusty.info --ignore-errors empty > /dev/null 2>&1; echo "z-ignore=$?"
# oczekiwane: kod=1
# oczekiwane: no valid records found
# oczekiwane: z-ignore=0
```

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| plik bez testów nie pojawia się w raporcie | `-c` widzi tylko pliki z `.gcda` | linia bazowa `-c -i` i `-a` |
| „branches: no data found” | brak `--rc branch_coverage=1` przy zbieraniu | dodawaj przy każdym wywołaniu, `genhtml --branch-coverage` |
| przerwanie na „mismatch” lub „unused” | LCOV 2.0 jest surowy wobec niespójnych danych | napraw dane albo `--ignore-errors mismatch,unused` świadomie |
| „no valid records found” | wzorzec `--remove` wyciął wszystko | sprawdź wzorzec; `--ignore-errors empty` tylko w skryptach, które to dopuszczają |
| wynik zawyżony | kod testów i nagłówki systemowe w danych | `--remove … '*/tests/*' '/usr/*'` |
| liczby rosną między przebiegami | liczniki `.gcda` się sumują | `lcov -z -d .` przed przebiegiem |
| tabela w wyjściu przemieszana z komunikatami | „Message summary” idzie na stdout | filtruj wiersze (`grep`) albo `-q` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy chcesz sprawdzić potok lcov i genhtml na gotowym projekcie C z testem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lcov` · danaco-id-1032 · plik `SKILL.md`
