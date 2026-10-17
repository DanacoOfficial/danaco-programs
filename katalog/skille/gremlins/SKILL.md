---
name: gremlins
description: "Testy mutacyjne kodu Go: wprowadza drobne zmiany w kodzie (negacja warunku, granica porównania, zamiana operatora, zmiana zwracanej wartości) i uruchamia testy projektu, sprawdzając, czy je wykryją; wynik to efektywność testów i lista mutantów przeżywających (gremlins 0.6.0). Używaj, gdy pada: jakość testów projektu Go, czy testy Go wyłapują zmiany logiki, testy mutacyjne Go. Zastępuje słabo utrzymywany go-mutesting. Pokrycie kodu mierzy coverage, a same testy Go uruchamia gotestsum."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie gremlins; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1252
  program: gremlins
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.6.0"
---

# gremlins — testy mutacyjne kodu Go

Testy mutacyjne sprawdzają jakość samych testów: gremlins wprowadza drobne zmiany w kodzie (mutanty)
i uruchamia zestaw testów. Jeśli testy nadal przechodzą mimo zmiany, mutant „przeżył” — znaczy to, że
testy nie pokrywają tej logiki. Wynik to efektywność testów (procent zabitych mutantów). Narzędzie
zastępuje słabo utrzymywany `go-mutesting`.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| jakość testów Go (testy mutacyjne) | `gremlins` |
| pokrycie kodu Go (wiersze i gałęzie) | `coverage` odpowiednik dla Go to `go test -cover` |
| samo uruchomienie testów Go z czytelnym raportem | `gotestsum` |
| testy mutacyjne Pythona | `mutmut` |

Pokrycie mówi, że wiersz został wykonany; testy mutacyjne mówią, czy test faktycznie sprawdza jego
zachowanie — to mocniejsza miara.

## 2. Polecenia i opcje

| Element | Działanie |
|---|---|
| `gremlins unleash .` | pełny przebieg: mutacje plus uruchomienie testów |
| `--dry-run`, `-d` | znajdź mutacje bez uruchamiania testów (szybkie) |
| `--output PLIK`, `-o` | wynik maszynowy (JSON) do pliku |
| `--tags LISTA`, `-t` | tagi budowania Go |
| `--threshold-efficacy N` | próg efektywności — niezerowy kod wyjścia poniżej progu (kontrola w CI) |
| `--threshold-mcover N` | próg pokrycia mutantami |
| `--silent`, `-s` | bez wypisywania postępu |

## 3. Praca na serwerze

- Nakładka `gremlins` dokłada do PATH kompilator Go; gremlins wewnętrznie woła `go test`.
- Gromadzenie pokrycia i uruchamianie testów wymaga zapisywalnych `GOMODCACHE` i `GOCACHE` —
  ustaw je na katalog projektu lub `$TMPDIR`, bo wspólna pamięć modułów jest tylko do odczytu.
- Przebieg uruchamia testy raz na każdy mutant — dla dużych pakietów trwa długo; ograniczaj zakres
  pakietów i używaj `--dry-run` do oszacowania liczby mutantów.

## 4. Statusy mutantów

`KILLED` — testy wykryły zmianę (dobrze). `LIVED` — mutant przeżył, testy go nie wykryły (luka w
testach). `NOT COVERED` — mutant w kodzie nieobjętym żadnym testem. `TIMED OUT` i `NOT VIABLE` —
mutant spowodował zawieszenie albo nie skompilował się (liczone osobno, nie jako sukces testów).

## 5. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
gremlins --version 2>&1 | head -1
# oczekiwane: gremlins version 0.6.0
```

### Przepis 2: pełny przebieg mutacyjny i efektywność testów

```bash przepis
export GOMODCACHE="$PWD/gomod" GOFLAGS=-mod=mod GOTOOLCHAIN=local GOCACHE="$PWD/gocache"
sh $SKILL_DIR/scripts/modul-go.sh
gremlins unleash . > wynik.txt 2>&1 || true
grep -q 'Mutation testing completed' wynik.txt && grep -q 'Test efficacy' wynik.txt && echo mutacje-wykonane
# oczekiwane: mutacje-wykonane
# limit: 300
```

Słaby test z modułu wykrywa negację warunku (`KILLED`), ale nie wykrywa zmiany granicy `>` na `>=`
(`LIVED`) — efektywność wychodzi 50%, co wprost wskazuje lukę w zestawie testów.

### Przepis 3: szybka analiza mutantów bez uruchamiania testów

```bash przepis
export GOMODCACHE="$PWD/gomod" GOFLAGS=-mod=mod GOTOOLCHAIN=local GOCACHE="$PWD/gocache"
sh $SKILL_DIR/scripts/modul-go.sh
gremlins unleash --dry-run . > wynik.txt 2>&1 || true
grep -q 'Dry run completed' wynik.txt && echo dry-run-ok
# oczekiwane: dry-run-ok
# limit: 300
```

### Przepis 4: wynik maszynowy do pliku

```bash przepis
export GOMODCACHE="$PWD/gomod" GOFLAGS=-mod=mod GOTOOLCHAIN=local GOCACHE="$PWD/gocache"
sh $SKILL_DIR/scripts/modul-go.sh
gremlins unleash --output wynik.json . > /dev/null 2>&1 || true
test -s wynik.json && echo json-zapisany
# oczekiwane: json-zapisany
# limit: 300
```

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd zapisu pamięci modułów lub budowy | `GOMODCACHE`/`GOCACHE` tylko do odczytu | ustaw je na katalog zapisywalny |
| przebieg trwa bardzo długo | testy uruchamiane raz na mutant | ogranicz zakres pakietów; `--dry-run` do oszacowania |
| wysoka efektywność, a kod ma błędy | testy mutacyjne oceniają testy, nie poprawność logiki | uzupełnij o testy jednostkowe |
| kod wyjścia 0 mimo niskiej efektywności | brak progu | `--threshold-efficacy` w kontroli CI |

## 7. Weryfikacja wyniku

1. `gremlins --version` wypisuje 0.6.0.
2. Przebieg kończy się podsumowaniem `Killed`, `Lived`, `Not covered` i wartością `Test efficacy`.
3. Mutanty `LIVED` wskazują konkretne miejsca (plik i kolumnę) o niedostatecznym pokryciu testami.

## 8. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/modul-go.sh` | gdy potrzebujesz małego modułu Go ze słabym testem do próby gremlins |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gremlins` · danaco-id-1252 · plik `SKILL.md`
