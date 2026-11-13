---
skill: afl-fuzz
danaco-id: danaco-id-1000
program: afl-fuzz
plik: references/results-and-triage.md
temat: "Odczyt wyników afl-fuzz: crashes, hangs, fuzzer_stats, odtworzenie przypadku i raport dla klienta"
---
# Wyniki i triaż

## Kiedy czytać ten plik

Sięgnij po ten plik po zakończeniu fuzzingu: żeby ocenić, co znaleziono, odtworzyć przypadek i opisać go w
raporcie.

## Układ katalogu wyników

| Ścieżka | Zawartość |
|---|---|
| `wyniki/default/crashes/` | przypadki kończące się sygnałem; nazwa ma `sig:06` (SIGABRT), `sig:11` (SIGSEGV) itd. |
| `wyniki/default/hangs/` | przypadki przekraczające limit czasu `-t` |
| `wyniki/default/queue/` | korpus z nowym pokryciem |
| `wyniki/default/fuzzer_stats` | liczniki: `execs_done`, `execs_per_sec`, `bitmap_cvg`, `saved_crashes`, `saved_hangs`, `stability` |
| `wyniki/default/plot_data` | dane do `afl-plot wyniki/default wykresy/` |

W katalogu `crashes/` leży też `README.txt`, którego nie licz jako przypadku (pliki przypadków zaczynają się od `id:`).

## Obie listy na tym serwerze

Z potokowym `core_pattern` i domyślnym `-t 1000` awaria bywa zapisana w `hangs/` (próba: 3 z 3 uruchomień). Sprawdzaj więc
oba katalogi, a przy `-t 2000` awarie wracają do `crashes/`. Przypadek z `hangs/` weryfikuj uruchomieniem: kod
134 (SIGABRT) lub 139 (SIGSEGV) oznacza awarię, a kod 0 po dłuższym czasie prawdziwe zawieszenie.

## Odtworzenie bez AFL

```bash
./cel < wyniki/default/crashes/id:000000,sig:06,...      # stdin
./cel wyniki/default/crashes/id:000000,sig:06,...        # cel z @@
```

Dla błędów pamięci zbuduj cel także z `AFL_USE_ASAN=1` albo zwykłym `clang -fsanitize=address -g` i uruchom przypadek:
raport ASan wskazuje plik i wiersz (`ASAN_SYMBOLIZER_PATH=/danaco-nexus/danaco-programs/bin/llvm-symbolizer`).
Skrócenie przypadku: `afl-tmin -t 2000 -i przypadek -o minimalny -- ./cel`.

## Ocena

| Pytanie | Sposób |
|---|---|
| czy to ten sam błąd | porównaj ślad stosu z ASan; wiele przypadków często daje jedno miejsce |
| czy to błąd bezpieczeństwa | zapis poza buforem lub użycie po zwolnieniu: tak; `abort()` z `assert`: błąd logiki |
| czy fuzzing zadziałał | `bitmap_cvg` rośnie, `corpus_count` większe niż liczba ziaren, `stability` blisko 100% |
| kiedy zakończyć | brak nowych znalezisk i przyrostu pokrycia przez kilkadziesiąt minut, `last_find` w `fuzzer_stats` |

## Raport

Podaj: wersję AFL++, sposób budowy celu, ziarna i słownik, czas i liczbę wykonań, liczbę unikalnych miejsc awarii,
minimalny przypadek (heksadecymalnie) i ślad stosu. Przypadki z `crashes/` mogą zawierać dane klienta, więc
trzymaj je w katalogu projektu, nie w miejscach współdzielonych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `afl-fuzz` · danaco-id-1000 · plik `references/results-and-triage.md`
