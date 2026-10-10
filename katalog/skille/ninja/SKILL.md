---
name: ninja
description: "Ninja 1.13.2 wykonuje build.ninja wygenerowany przez CMake (-G Ninja) albo Meson: równolegle, przebudowując tylko to, co się zmieniło, z dokładnym śledzeniem nagłówków i zmian flag; diagnoza -d explain, wszystkie błędy naraz -k 0, sucha próba -n, compile_commands.json (-t compdb), graf, czasy kroków z .ninja_log, jobserver make. Używaj zawsze, gdy pada „zbuduj projekt CMake/Meson”, „dlaczego wszystko się przebudowuje”, „pokaż wszystkie błędy kompilacji”, „budowa zajmuje wszystkie rdzenie”, „compile_commands.json”, „ninja: error”. Konfigurację robi cmake albo meson, sam Makefile buduje make."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0796
  program: ninja
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.13.2"
---

# ninja

Niskopoziomowy system budowy: wykonuje reguły i kroki zapisane w `build.ninja`. Plik ma być
generowany (CMake, Meson), więc Ninja nie ma wzorców ani warunków jak `make`, za to startuje
w milisekundach, przebudowuje po zmianie nagłówka (zależności z depfile w `.ninja_deps`) i po zmianie
linii polecenia (hash w `.ninja_log`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ninja` → `/usr/bin/ninja` (pakiet `ninja-build`) |
| wersja | `1.13.2` |
| równoległość | domyślnie `-j 34` (32 rdzenie + 2) |
| stan budowy | `.ninja_log` (czasy i hashe poleceń), `.ninja_deps` (nagłówki) w katalogu budowy |
| podręcznik | `/usr/share/doc/ninja-build/manual.html` |

Kiedy co innego: konfiguracja projektu — `cmake` albo `meson`; projekt z ręcznym `Makefile` —
`make`; Qt z `.pro` — `qmake6`; Rust — `cargo`; Go — `go build`; zadania projektu (lint, wdrożenie)
— `just`.

## Zasady pracy

1. Ninja nie czyta `CMakeLists.txt`: najpierw `cmake -S . -B "$B" -G Ninja`, potem `ninja -C "$B"`.
2. Na współdzielonym serwerze: `nice -n 10 ninja -C "$B" -j 8 -l 24`. `-l` dobierz powyżej bieżącego
   obciążenia (`cat /proc/loadavg`), inaczej budowa zwolni do jednego zadania.
3. Przed długą budową sprawdź zasięg: `ninja -C "$B" -n | tail -1` pokazuje liczbę kroków.
4. Przy poprawianiu błędów `-k 0` pokaże wszystkie niezależne błędy w jednym przebiegu.
5. Gdy coś przebudowuje się za każdym razem, `-d explain` podaje powód (nowszy plik, zmienione
   polecenie, zależność „dirty”).
6. Nie kasuj `.ninja_log` ani `.ninja_deps` — sprzątaj `ninja -t clean`; katalogu budowy CMake nie
   kopiuj (ma ścieżki bezwzględne), tylko konfiguruj od nowa.
7. Pod `make -jN` wywołuj `+ninja` bez `-j` — wtedy Ninja korzysta ze wspólnej puli zadań.

## Przepisy

Przepisy kopiują `assets/projekt/` (ręczny `build.ninja` z regułami `cc` i `link` oraz trzy pliki C).

### Budowa przyrostowa i śledzenie nagłówków

```bash przepis
ninja --version
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt
ninja | tail -1 && ./build/program
ninja
touch src/licz.h
ninja -n | tail -1
ninja -t deps build/licz.o | head -1
# oczekiwane: 1.13.2
# oczekiwane: [3/3] LINK build/program
# oczekiwane: 2+3=5
# oczekiwane: ninja: no work to do.
# oczekiwane: [3/3] LINK build/program
# oczekiwane: #deps 3
```

Nagłówka nie ma w żadnej linii `build` — Ninja zna go z depfile (`deps = gcc`).

### Dlaczego to się przebudowuje

```bash przepis
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt
ninja > /dev/null
touch src/licz.h
ninja -d explain > e1.txt 2>&1
grep -m1 -o 'older than most recent input src/licz.h' e1.txt
sed -i 's/^cflags = -O2 -Wall -Isrc/cflags = -O0 -g -Wall -Isrc/' build.ninja
ninja -d explain > e2.txt 2>&1
grep -m1 -o 'command line changed for build/licz.o' e2.txt
# oczekiwane: older than most recent input src/licz.h
# oczekiwane: command line changed for build/licz.o
```

Zmiana flag przebudowuje wszystko, co z nich korzysta — `make` tego sam nie wykrywa.

### Wszystkie błędy w jednym przebiegu

```bash przepis
printf 'int a(void) { return brak_a; }\n' > a.c
printf 'int b(void) { return brak_b; }\n' > b.c
printf 'int c(void) { return 3; }\n' > c.c
printf 'rule cc\n  command = cc -c $in -o $out\nbuild a.o: cc a.c\nbuild b.o: cc b.c\nbuild c.o: cc c.c\n' > build.ninja
ninja -j1 > raz.txt 2>&1 || echo "kod=$?"
ninja -j1 -k 0 > wszystkie.txt 2>&1 || true
grep -c '^FAILED' raz.txt wszystkie.txt
ls c.o
# oczekiwane: kod=1
# oczekiwane: raz.txt:1
# oczekiwane: wszystkie.txt:2
# oczekiwane: c.o
```

### Baza poleceń kompilacji i orientacja w budowie

```bash przepis
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt
ninja -t compdb cc > compile_commands.json
python3 -c 'import json; print(len(json.load(open("compile_commands.json"))), "wpisy")'
ninja -t query build/main.o | sed -n 3p
ninja -t commands -s build/program
ninja -t targets rule cc
# oczekiwane: 2 wpisy
# oczekiwane: src/main.c
# oczekiwane: cc build/main.o build/licz.o -o build/program
# oczekiwane: build/licz.o
```

`-t compdb cc` bierze tylko kroki reguły `cc` (bez linkowania). W projekcie CMake wygodniej
`-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`; nazwy reguł CMake pokazuje `ninja -t rules`.

### Najwolniejsze kroki z `.ninja_log`

```bash przepis
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt
ninja > /dev/null
head -1 build/.ninja_log
awk 'NR>1 {t[$4]=$2-$1} END {for (o in t) printf "%d ms %s\n", t[o], o}' build/.ninja_log | sort -rn | grep -c ' ms build/'
# oczekiwane: # ninja log v7
# oczekiwane: 3
```

Kolumny logu: start i koniec w ms, mtime, plik wyniku, hash polecenia. Jeden wolny plik zwykle waży
więcej niż zmiana `-j`.

### Ninja pod `make -j2` (jobserver)

```bash przepis
mkdir sub
{ echo 'rule s'; echo '  command = sleep 1 && touch $out'; for i in 1 2 3 4; do echo "build s$i: s"; done; } > sub/build.ninja
printf 'all:\n\t+ninja -C sub --quiet\n' > Makefile
start=$(date +%s); make -s -j2; koniec=$(date +%s)
echo "sekund=$((koniec - start))"
# oczekiwane: sekund=2
```

Cztery kroki po 1 s przy wspólnej puli 2 zadań trwają 2 s; z `ninja -j 4` w Makefile pula zostałaby
pominięta.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ninja: error: loading 'build.ninja'` | brak konfiguracji albo zły `-C` | `cmake … -G Ninja`, `ninja -C "$B"` |
| budowa zajmuje cały serwer | domyślne `-j 34` | `-j 8 -l 24`, `nice -n 10` |
| po zmianie nagłówka nic się nie buduje | reguła bez `depfile` i `deps` | `-MD -MF $out.d`, `depfile`, `deps = gcc` |
| ten sam krok przy każdym `ninja` | generator zawsze zapisuje plik | zapis tylko przy zmianie i `restat = 1` |
| `clang-tidy`: `Could not auto-detect compilation database` | brak `compile_commands.json` | `-t compdb` albo `CMAKE_EXPORT_COMPILE_COMMANDS=ON` |
| `unexpected indent` | pusta linia w bloku `rule` | usuń ją |

Pełna składnia, podnarzędzia i komunikaty błędów: `references/skladnia-i-podnarzedzia.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/skladnia-i-podnarzedzia.md` | gdy piszesz `build.ninja` ręcznie, potrzebujesz innego podnarzędzia `-t`, pul, `rspfile`, `NINJA_STATUS` albo opisu komunikatu błędu |
| `assets/projekt/build.ninja` | gdy potrzebujesz wzoru ręcznego `build.ninja` ze śledzeniem nagłówków |
| `assets/projekt/src/licz.h`, `assets/projekt/src/licz.c`, `assets/projekt/src/main.c` | źródła projektu wzorcowego do prób przebudowy i podnarzędzi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ninja` · danaco-id-0796 · plik `SKILL.md`
