---
name: afl-fuzz
description: "AFL++ 4.33c: afl-fuzz to fuzzer sterowany pokryciem dla programów C i C++ zbudowanych kompilatorem afl-cc (także harness LLVMFuzzerTestOneInput i tryb persistent), z narzędziami afl-cmin, afl-tmin, afl-showmap, afl-plot i afl-whatsup do korpusu, minimalizacji i raportów. Używaj zawsze, gdy parser pliku, protokół lub biblioteka C i C++ ma być sprawdzona na zniekształconych danych, gdy trzeba znaleźć awarię, zawieszenie lub błąd pamięci, zminimalizować przypadek albo gdy crash trafia do hangs zamiast crashes. Kod Rust to cargo-fuzz, JVM to jazzer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1000
  program: afl-fuzz
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "4.33c"
---

# afl-fuzz

AFL++ buduje cel z instrumentacją pokrycia, mutuje dane wejściowe i zapamiętuje te, które otwierają nowe
gałęzie. Dobry fuzzing zależy od trzech rzeczy: celu zbudowanego `afl-cc`, sensownego ziarna i poprawnej
interpretacji wyników. Na tym serwerze dochodzi czwarta: bez własnego limitu czasu awarie lądują
w katalogu `hangs/`, a nie `crashes/`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `afl-fuzz`, `afl-cc`, `afl-c++`, `afl-clang-fast`, `afl-clang-lto`, `afl-cmin`, `afl-tmin`, `afl-showmap`, `afl-plot`, `afl-whatsup`, `afl-addseeds` |
| wersja | AFL++ 4.33c na clang 21.1.8; tryby QEMU i FRIDA nie są zainstalowane |
| `core_pattern` | `|/usr/share/apport/apport …`, więc potrzebne `AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1` |
| przepustowość | 6 000 do 25 000 wykonań na sekundę dla małych celów na obciążonym serwerze |
| domyślny limit czasu | 1000 ms na przypadek (`-t`) |
| log z `AFL_NO_UI=1` | jeden wiersz na każdy przypadek: ok. 1 MB po 40 s, zapisuj do pliku i czytaj `tail` |

## Zmienne i opcja `-t` (od 12.10.2026 nakładka ustawia część sama)

Nakładka `bin/afl-fuzz` domyślnie ustawia `AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1` i `AFL_SKIP_CPUFREQ=1` oraz, gdy nie podano `-t`, dopisuje `-t 2000` przed `--` (wyłączenie dopisku: `AFL_NAKLADKA_BEZ_T=1`); `afl-tmin`, `afl-cmin` i `afl-showmap` dostają pierwszą zmienną. Próba: `afl-fuzz -i z -o w -V 15 -- ./cel` bez żadnej flagi dała 1 plik w `crashes/` i 0 w `hangs/`. Pozostałe zmienne z tej sekcji (na przykład `AFL_NO_UI`) ustaw sam; poniższe jawne ustawienia nadal działają i są bezpieczne w skryptach przenośnych.

```bash
export AFL_NO_UI=1 AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1 AFL_SKIP_CPUFREQ=1
afl-fuzz -i ziarna -o wyniki -t 2000 -V 60 -- ./cel          # wejście ze stdin
afl-fuzz -i ziarna -o wyniki -t 2000 -V 60 -- ./cel @@       # wejście z pliku (@@ = ścieżka)
```

- `AFL_NO_UI=1` — brak interfejsu terminalowego (bez niego log zalewają kody sterujące).
- `AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1` — pozwala ruszyć mimo potokowego `core_pattern`.
- `AFL_SKIP_CPUFREQ=1` — pomija sprawdzanie skalowania procesora, które na serwerze zgłasza błąd.
- `-t 2000` — z domyślnym 1000 ms awaria jest widziana jako zawieszenie, bo zrzut przez `apport` trwa dłużej
  (próba: crash z `abort()` trafiał 3 razy na 3 do `hangs/`, a z `-t 2000` do `crashes/` z oznaczeniem `sig:06`).
- `-V SEKUNDY` — limit czasu fuzzingu; bez niego proces działa bez końca.

`scripts/fuzzuj.sh` ustawia to wszystko, buduje cel i drukuje podsumowanie.

## Kolejność pracy

1. Zbuduj cel `afl-cc -g -O1 -o cel cel.c` (dodaj `AFL_USE_ASAN=1` dla błędów pamięci).
2. Przygotuj 1–5 małych, poprawnych ziaren w katalogu `ziarna/` (`references/corpus-and-dictionaries.md`).
3. Sprawdź cel na ziarnie: `afl-showmap -o mapa.txt -- ./cel < ziarna/ziarno` — niepusta mapa oznacza, że instrumentacja działa.
4. Uruchom `scripts/fuzzuj.sh` na 60 s i obejrzyj podsumowanie.
5. Zminimalizuj znaleziska `afl-tmin -t 2000`, odtwórz przypadek bez AFL (`references/results-and-triage.md`).

## Przepisy

### Wersja i kompilator

```bash przepis
afl-fuzz --version 2>&1 | head -1
echo 'int main(void){return 0;}' | afl-cc -x c - -o pusty 2>&1 | head -1
test -x pusty && echo zbudowany
# oczekiwane: afl-fuzz++4.33c
# oczekiwane: zbudowany
```

### Pokrycie ziarna przed fuzzingiem

```bash przepis
cp "$SKILL_DIR/assets/cel-przyklad.c" cel.c
afl-cc -O2 -o cel cel.c 2>/dev/null
mkdir ziarna
printf 'FUA' > ziarna/ziarno
afl-showmap -o mapa.txt -- ./cel < ziarna/ziarno 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -o 'Captured [0-9]* tuples'
# oczekiwane: Captured
```

### Krótki fuzzing znajduje awarię

```bash przepis
# limit: 300
cp "$SKILL_DIR/assets/cel-przyklad.c" cel.c
mkdir ziarna
printf 'FUA' > ziarna/ziarno
bash "$SKILL_DIR/scripts/fuzzuj.sh" cel.c ziarna 15 > raport.txt || echo "znaleziono=$?"
grep -E 'awarie \(crashes\): [1-9]' raport.txt
# oczekiwane: znaleziono=1
# oczekiwane: awarie (crashes): 1
```

### Minimalizacja przypadku

```bash przepis
cp "$SKILL_DIR/assets/cel-przyklad.c" cel.c
afl-cc -O2 -o cel cel.c 2>/dev/null
printf 'FUZxxxxxxxxxxxx' > duzy.bin
AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1 afl-tmin -t 2000 -i duzy.bin -o maly.bin -- ./cel > /dev/null 2>&1
stat -c 'rozmiar: %s B' maly.bin
# oczekiwane: rozmiar: 3 B
```

### Minimalizacja korpusu

```bash przepis
cp "$SKILL_DIR/assets/cel-przyklad.c" cel.c
afl-cc -O2 -o cel cel.c 2>/dev/null
mkdir korpus
printf 'AAA' > korpus/a
printf 'AAB' > korpus/b
printf 'FUA' > korpus/c
printf 'FUAB' > korpus/d
afl-cmin -i korpus -o mniejszy -- ./cel 2>&1 | grep -o 'narrowed down to [0-9]* files'
# oczekiwane: narrowed down to 2 files
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `0 crashes`, a `timeouts saved` rośnie | awaria widziana jako zawieszenie (potokowy `core_pattern`); nakładka dopisuje `-t 2000`, gdy nie podano `-t`, ale przy własnym `-t` poniżej 2000 problem wraca | `-t 2000` i sprawdź także `hangs/` |
| `afl-fuzz` odmawia startu | potokowy `core_pattern` | `AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1` |
| log o rozmiarze MB | `AFL_NO_UI=1` zapisuje wiersz na przypadek | `> log 2>&1`, czytaj `tail` i `fuzzer_stats` |
| `No instrumentation detected` | cel zbudowany `gcc` lub `clang` | `afl-cc` / `afl-c++` |
| fuzzing bez końca | brak `-V` | `-V SEKUNDY` i `timeout` powyżej |
| brak znalezisk mimo długiego fuzzingu | ziarno bez struktury formatu, brak słownika | prawdziwe ziarna, `-x slownik.dict`, `-c` (CmpLog) |
| ASan zabija program przed AFL | brak `abort_on_error` | `ASAN_OPTIONS=abort_on_error=1:symbolize=0:detect_leaks=0`, `-m none` |
| `afl-cmin` nic nie zmniejsza | ziarna o identycznym pokryciu | to wynik poprawny |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/harness-and-build.md` | budowa celu: stdin i plik, harness `LLVMFuzzerTestOneInput`, tryb persistent, ASan, CmpLog |
| `references/corpus-and-dictionaries.md` | ziarna, słownik, `afl-cmin`, `afl-tmin`, `afl-addseeds`, wiele rdzeni |
| `references/results-and-triage.md` | odczyt `crashes/`, `hangs/`, `fuzzer_stats`, odtworzenie, raport dla klienta |
| `scripts/fuzzuj.sh` | budowa celu, fuzzing z bezpiecznymi ustawieniami, podsumowanie i kod wyjścia |
| `assets/cel-przyklad.c` | cel pokazowy z awarią po trzech bajtach `FUZ` do prób |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `afl-fuzz` · danaco-id-1000 · plik `SKILL.md`
