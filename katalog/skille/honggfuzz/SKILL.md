---
name: honggfuzz
description: "honggfuzz 2.6 to fuzzer C i C++ sterowany pokryciem: kompilujesz cel nakładką hfuzz-clang albo hfuzz-gcc (najlepiej z AddressSanitizer), a honggfuzz mutuje wejścia, zapamiętuje te, które odkrywają nowe gałęzie, i zapisuje pliki awarii z raportem. Sięgaj po ten skill, gdy trzeba sprawdzić odporność parsera, dekodera albo biblioteki w C lub C++ na zepsute dane, znaleźć przepełnienie bufora, błąd pamięci lub zawieszenie, napisać harness LLVMFuzzerTestOneInput, ustawić korpus i słownik, odtworzyć i zaklasyfikować awarię albo dodać krótki fuzzing do CI, także gdy użytkownik mówi tylko o szukaniu błędów w parserze. Kod Rust to cargo-fuzz, JVM to jazzer, pliki bez kompilacji to radamsa."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1022
  program: honggfuzz
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.6"
---

# honggfuzz

Fuzzing nie sprawdza, czy kod robi to, co ma robić, tylko szuka wejść, przy których kod się wywala: błąd pamięci, nieobsłużony przypadek, zawieszenie. Honggfuzz rozbija porównania w kodzie i krok po kroku przechodzi „głębokie” warunki parsera, których losowe mutowanie nie trafia. Skuteczność zależy od trzech rzeczy: harnessu, który wywołuje parser bez kosztownych dodatków, sanitizera, który zamienia ciche uszkodzenie pamięci w awarię, oraz dobrych ziaren korpusu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| fuzzer | `honggfuzz` → `/danaco-nexus/danaco-programs/bin/honggfuzz`, wersja 2.6 |
| kompilacja celu | `hfuzz-clang`, `hfuzz-clang++` (clang 21), `hfuzz-gcc`, `hfuzz-g++` (gcc 15.2); wymagają kompilatora w PATH, bez niego kończą się kodem 127 |
| tryb | cel z `LLVMFuzzerTestOneInput` jest rozpoznawany automatycznie (`Persistent signature found`); cel z `main` czytający plik lub stdin działa w trybie klasycznym |
| tempo | cel próbny: 80 do 120 tys. iteracji na sekundę przy 2 wątkach; awaria za warunkiem w 4 krokach znaleziona w 1 do 4 s |
| wątki | domyślnie połowa rdzeni serwera; zawsze podawaj `--threads` (1 do 4) |

## Przepływ pracy

1. Napisz harness (`references/harness-i-cele.md`): jedna funkcja `LLVMFuzzerTestOneInput(const uint8_t *dane, size_t rozmiar)` wywołująca parser i zwracająca 0. Bez `main`, bez globalnego stanu, bez zapisu na dysk i bez sieci.
2. Zbuduj cel nakładką z `-O1 -g -fsanitize=address,undefined` przy kompilacji i linkowaniu wszystkich plików (`hfuzz-clang` dla C, `hfuzz-clang++` dla C++).
3. Zbierz ziarna: kilka małych, poprawnych plików formatu. Dla formatów tekstowych dodaj słownik tokenów (`-w`).
4. Uruchom `scripts/fuzzuj.sh CEL KORPUS WYNIKI SEKUNDY WĄTKI`: skrypt dodaje `nice`, `timeout`, osobny katalog korpusu i awarii oraz kod 3 przy znalezieniu błędu.
5. Odtwórz każdą awarię poza fuzzerem `scripts/odtworz-awarie.sh CEL WYNIKI/awarie` i przeczytaj raport z numerami linii. Awarie o tym samym skrócie stosu to ten sam błąd.
6. Napraw błąd, dodaj plik awarii do testów regresji (uruchomienie `./cel plik` ma kończyć się kodem 0), powiększ korpus i powtórz.

## Przepisy

### Pierwsza sesja na celu próbnym

```bash przepis
cp "$SKILL_DIR/assets/cel-probny.c" cel.c
hfuzz-clang -O1 -g -fsanitize=address cel.c -o cel
mkdir we && printf 'ABCDEFGHIJKL' > we/ziarno
bash "$SKILL_DIR/scripts/fuzzuj.sh" ./cel we wyniki 30 2 > raport.txt || echo "kod=$?"
grep -cE "crashes_count:[1-9]" raport.txt
ls wyniki/awarie | grep -c SIGABRT
ls we | wc -l
# oczekiwane: kod=3
# oczekiwane: 1
# oczekiwane: 1
```

Kod 3 to `--exit_code_upon_crash`: awaria znaleziona. Katalog `we` ma nadal jedno ziarno, bo nowe wejścia idą do `wyniki/korpus`.

### Odtworzenie awarii z numerami linii

```bash przepis
cp "$SKILL_DIR/assets/cel-probny.c" cel.c
hfuzz-clang -O1 -g -fsanitize=address cel.c -o cel
printf 'DANACO\xbe\xef\0\0\0\0\0\0AAAA' > awaria.fuzz
mkdir awarie && cp awaria.fuzz awarie/
bash "$SKILL_DIR/scripts/odtworz-awarie.sh" ./cel awarie > odtworzenie.txt || true
grep -c "stack-buffer-overflow" odtworzenie.txt
grep -c "cel.c:1[0-9]" odtworzenie.txt
# oczekiwane: 1
# oczekiwane: 2
```

Plik awarii to zwykłe wejście: `./cel awaria.fuzz` albo `./cel < awaria.fuzz` uruchamia go bez fuzzera. Symbolizator `llvm-symbolizer` skrypt ustawia przez `ASAN_SYMBOLIZER_PATH`; bez niego cel zbudowany clangiem pokazuje same adresy.

### Cel czytający stdin

```bash przepis
cat > stdin.c <<'EOF'
#include <stdio.h>
#include <string.h>
int main(void) {
    char wejscie[64], bufor[8];
    size_t n = fread(wejscie, 1, sizeof wejscie, stdin);
    if (n >= 4 && memcmp(wejscie, "BOOM", 4) == 0) memcpy(bufor, wejscie, n);
    return 0;
}
EOF
hfuzz-clang -O1 -g -fsanitize=address stdin.c -o stdin_cel
mkdir we && printf 'BOOM1234' > we/z
timeout 60 honggfuzz --stdin_input -i we -o korpus -W wy --run_time 20 --exit_upon_crash -n 2 -v -- ./stdin_cel > log.txt 2>&1
grep -c "Crash: saved" log.txt || true
# oczekiwane: 1
```

Ziarno ma poprawny prefiks, a awaria wymaga wejścia dłuższego niż 8 bajtów. W tej samej próbie bez `--stdin_input` honggfuzz nie dostarcza danych na stdin celu: 10 tys. iteracji bez żadnej awarii, wobec awarii po 2 s z opcją.

### Minimalizacja korpusu

```bash przepis
cp "$SKILL_DIR/assets/cel-probny.c" cel.c
hfuzz-clang -O1 -g -fsanitize=address cel.c -o cel
mkdir we && printf 'ABCDEFGHIJKL' > we/z
timeout 60 honggfuzz -i we -W wy1 --run_time 6 -n 2 -v -- ./cel > /dev/null 2>&1 || true
ls we | wc -l | awk '{ print ($1 > 1) ? "korpus urósł" : "korpus bez zmian" }'
timeout 60 honggfuzz -i we -o minimalny -W wy2 -M -n 2 -v -- ./cel > /dev/null 2>&1 || true
ls minimalny | wc -l | awk '{ print ($1 > 0) ? "minimalny zapisany" : "pusty" }'
# oczekiwane: korpus urósł
# oczekiwane: minimalny zapisany
```

Bez `-o` honggfuzz dopisuje nowe wejścia do katalogu `-i`, a `-M` bez `-o` kasuje z niego pliki. Zawsze podawaj `-o` i nie fuzzuj na jedynej kopii cennego korpusu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sesja nie kończy się | `--run_time 0` to brak limitu | zawsze `--run_time` albo `-N`, `timeout` z marginesem jako zabezpieczenie |
| korpus we `-i` rośnie lub znika | brak `-o` (zapis do katalogu wejściowego), `-M` bez `-o` kasuje | zawsze `-o` w osobnym katalogu |
| tysiące iteracji i zero awarii mimo prostego błędu | cel czyta stdin, a brak `--stdin_input` | dodaj `--stdin_input` |
| `exited with status: EXITED, exit code: 1` w pętli, brak pokrycia | C++ bez `extern "C"` przy `LLVMFuzzerTestOneInput`: powstaje zaślepka | `extern "C" int LLVMFuzzerTestOneInput(...)` |
| raport bez numerów linii | brak `-g` albo clang bez symbolizatora | `-g`, `ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer)` |
| błąd pamięci przechodzi niezauważony | brak sanitizera | `-fsanitize=address,undefined` przy kompilacji i linkowaniu |
| fuzzer zjada rdzenie serwera | domyślnie połowa rdzeni | `--threads 2`, `nice -n 10` |
| wiele plików awarii, jeden błąd | każda awaria zapisywana osobno | grupuj po skrócie stosu w nazwie i w `HONGGFUZZ.REPORT.TXT` |
| `hfuzz-clang: brak clang w PATH`, kod 127 | okrojony PATH | PATH z `/danaco-nexus/danaco-programs/bin` |

## Pliki paczki

- `references/opcje.md` — opcje honggfuzz z `--help`, tryby wejścia, limity zasobów, kody wyjścia; sięgnij, gdy potrzebujesz opcji spoza przepisów.
- `references/harness-i-cele.md` — pisanie harnessu, cel z plikiem i ze stdin, ziarna, słownik, co fuzzować; sięgnij przed pierwszym celem.
- `references/triage-i-regresje.md` — raport awarii, skrót stosu, odtworzenie, minimalizacja, testy regresji z plików awarii; sięgnij po znalezieniu awarii.
- `references/sesje-i-ci.md` — długość sesji, korpus między uruchomieniami, krótki fuzzing w CI, obciążenie serwera; sięgnij, gdy planujesz sesję dłuższą niż minuty albo potok.
- `scripts/fuzzuj.sh` — sesja z limitami, osobnym korpusem i awariami oraz kodem 3 przy awarii.
- `scripts/odtworz-awarie.sh` — odtworzenie awarii poza fuzzerem z raportem AddressSanitizer.
- `assets/cel-probny.c` — cel próbny z błędem za warunkiem w czterech krokach.
- `assets/slownik-probny.txt` — przykład słownika w formacie libFuzzera.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `honggfuzz` · danaco-id-1022 · plik `SKILL.md`
