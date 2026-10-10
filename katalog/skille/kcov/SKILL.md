---
name: kcov
description: "Mierzy pokrycie kodu bez rekompilacji ani instrumentacji (kcov 43): skrypty Bash śledzone wprost, binarki C, C++ i Rust z informacją debug (-g) przez punkty przerwania; raport HTML, Cobertura XML, coverage.json i Codecov, scalanie wielu przebiegów (--merge), zawężanie do plików (--include-path, --include-pattern), pomijanie wierszy i obszarów, pokrycie skryptów wywoływanych z testów bats. Używaj zawsze, gdy pada: pokrycie testami skryptu powłoki, które gałęzie skryptu wdrożeniowego nigdy się nie wykonały, pokrycie binarki bez przebudowy z --coverage, raport Cobertura dla skryptów w CI — także gdy użytkownik nie wymienia kcov."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie kcov; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1031
  program: kcov
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "43"
---

# kcov — pokrycie bez rekompilacji

kcov uruchamia program pod własną kontrolą i zapisuje, które wiersze się wykonały. Skrypty Bash
śledzi przez mechanizm debugowania powłoki, a binarki — przez punkty przerwania na wierszach
z informacji debug (`-g`), więc nie trzeba ich przebudowywać z `--coverage`. To najprostsza droga
do pokrycia skryptów wdrożeniowych i narzędzi CLI.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kcov` → nakładka uruchamiająca `kod/kcov/program/usr/bin/kcov` z własnymi bibliotekami |
| wersja | kcov 43+dfsg-2 |
| składnia | `kcov [OPCJE] KATALOG_WYNIKU PROGRAM [ARGUMENTY]` — najpierw katalog raportu |
| kod wyjścia | kod badanego programu (np. 2 z `exit 2`) |
| wynik jednego przebiegu | `KATALOG/<program>/coverage.json`, `cobertura.xml`, `codecov.json`, `index.html` |
| wynik `--merge` | `KATALOG/kcov-merged/coverage.json`, `cobertura.xml` |

## Opcje (z `kcov --help`)

| Opcja | Znaczenie |
|---|---|
| `--include-path=ŚCIEŻKI` | tylko wskazane pliki lub katalogi (po przecinku) — zawsze podawaj |
| `--exclude-path`, `--include-pattern`, `--exclude-pattern` | zawężenie po ścieżce lub fragmencie |
| `--exclude-line=WZORZEC` | wiersze pasujące traktuj jako niekod |
| `--exclude-region=START:STOP` | pomiń obszar między znacznikami |
| `--merge KATALOG K1 K2 …` | scal raporty wielu przebiegów |
| `--collect-only`, `--report-only` | rozdziel zbieranie i raport |
| `--clean` | nie sumuj danych z poprzednich przebiegów w tym samym katalogu |
| `-p, --pid=PID` | śledź działający proces |
| `-l, --limits=niski,wysoki` | progi kolorów raportu (domyślnie 25,75) |

## Przepisy

`scripts/pliki-probne.sh KATALOG` zakłada `skrypt.sh` z trzema trybami i nieużywaną gałęzią oraz
`program` skompilowany z `-g`. `scripts/pokrycie-bash.sh` uruchamia skrypt z wieloma zestawami
argumentów, scala i wypisuje niepokryte wiersze.

### Pokrycie jednego przebiegu skryptu

```bash przepis
sh "$SKILL_DIR/scripts/pliki-probne.sh" p > /dev/null && cd p
kcov --include-path="$PWD/skrypt.sh" wynik ./skrypt.sh dodaj
python3 -c 'import json; d=json.load(open("wynik/skrypt.sh/coverage.json")); f=d["files"][0]; print(d["percent_covered"], f["covered_lines"], "/", f["total_lines"])'
grep -o 'line number="[0-9]*" hits="0"' wynik/skrypt.sh/cobertura.xml | head -2
# oczekiwane: 5
# oczekiwane: 54.55 6 / 11
# oczekiwane: line number="5" hits="0"
```

### Wiele wywołań scalonych w jeden wynik

```bash przepis
sh "$SKILL_DIR/scripts/pliki-probne.sh" p > /dev/null && cd p
WYNIK=w bash "$SKILL_DIR/scripts/pokrycie-bash.sh" ./skrypt.sh -- dodaj -- odejmij 5 2 -- xyz
# oczekiwane: przebieg 3: xyz → kod 2
# oczekiwane: 90.91% (10/11 linii) próg=80%
# oczekiwane: niepokryta 5: a=$((-a))
```

Niepokryty wiersz osiągalny tylko z wnętrza funkcji (`suma` z liczbą ujemną) to martwy kod albo
brakujący przypadek testowy. Ręcznie: `kcov --merge razem w/przebiegi/*`, wynik w
`razem/kcov-merged/coverage.json`.

### Pokrycie skryptu wywoływanego z testów bats

```bash przepis
sh "$SKILL_DIR/scripts/pliki-probne.sh" p > /dev/null && cd p
mkdir -p test
printf '@test "dodaj" { run %s/skrypt.sh dodaj; [ "$output" = "5" ]; }\n@test "zly tryb" { run %s/skrypt.sh xyz; [ "$status" -eq 2 ]; }\n' "$PWD" "$PWD" > test/skrypt.bats
kcov --include-path="$PWD/skrypt.sh" wynik bats test/skrypt.bats
python3 -c 'import json; print("pokrycie", json.load(open("wynik/bats/coverage.json"))["percent_covered"])'
# oczekiwane: ok 2 zly tryb
# oczekiwane: pokrycie 81.82
```

kcov śledzi też skrypty uruchamiane przez proces potomny — raport dotyczy pliku z `--include-path`.

### Binarka z informacją debug

```bash przepis
sh "$SKILL_DIR/scripts/pliki-probne.sh" p > /dev/null && cd p
kcov --include-path="$PWD" wynik ./program
python3 -c 'import json; d=json.load(open("wynik/program/coverage.json")); f=d["files"][0]; print(f["file"].rsplit("/",1)[1], d["percent_covered"])'
gcc -O0 program.c -o bez-g && kcov --include-path="$PWD" wynik2 ./bez-g > /dev/null
python3 -c 'import json; print("bez -g:", json.load(open("wynik2/bez-g/coverage.json"))["files"])'
# oczekiwane: -1
# oczekiwane: program.c 77.78
# oczekiwane: bez -g: []
```

Bez `-g` raport jest pusty — kcov nie ma z czego odczytać wierszy.

### Pułapka: skrypt podany jako argument basha

```bash przepis
sh "$SKILL_DIR/scripts/pliki-probne.sh" p > /dev/null && cd p
kcov wynik bash ./skrypt.sh dodaj > /dev/null
python3 -c 'import json; print("pokrycie", json.load(open("wynik/bash/coverage.json"))["percent_covered"])'
# oczekiwane: pokrycie 0.00
```

`kcov wynik bash ./skrypt.sh` mierzy binarkę `bash`, nie skrypt. Uruchamiaj skrypt przez jego
ścieżkę (`./skrypt.sh`) z wierszem `#!/bin/bash`.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| raport w złym miejscu albo „brak programu” | pierwszy argument to katalog raportu | `kcov KATALOG ./program arg` |
| pokrycie 0 dla skryptu | uruchomiony jako `bash skrypt.sh` | `./skrypt.sh` z shebangiem |
| pusty raport binarki | brak informacji debug | kompiluj z `-g -O0` |
| w raporcie biblioteki systemowe i pliki pomocnicze | brak zawężenia | `--include-path` na pliki projektu |
| `kcov-merged` pusty po jednym przebiegu | scalony wynik powstaje przy wielu programach lub `--merge` | czytaj `KATALOG/<program>/coverage.json` |
| liczby rosną między przebiegami w tym samym katalogu | dane są sumowane | `--clean` albo osobny katalog na przebieg |
| CI uznaje przebieg za błąd | kcov zwraca kod badanego programu | sprawdzaj kod świadomie (tryb błędu ma kod różny od 0) |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/pliki-probne.sh](scripts/pliki-probne.sh) | gdy chcesz sprawdzić działanie kcov na skrypcie i binarce z `-g` |
| [scripts/pokrycie-bash.sh](scripts/pokrycie-bash.sh) | gdy mierzysz pokrycie skryptu z kilku wywołań (tryby, argumenty) z listą niepokrytych wierszy i progiem `PROG` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kcov` · danaco-id-1031 · plik `SKILL.md`
