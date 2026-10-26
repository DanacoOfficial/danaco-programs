---
skill: honggfuzz
danaco-id: danaco-id-1022
program: honggfuzz
plik: references/sesje-i-ci.md
temat: "Planowanie sesji fuzzingu, korpus między uruchomieniami, krótki fuzzing w CI i obciążenie serwera"
---

# Sesje i CI

## Kiedy czytać ten plik

Gdy planujesz fuzzing dłuższy niż kilka minut, wpinasz go w potok albo uruchamiasz na serwerze współdzielonym.

## Obciążenie serwera

Fuzzing z definicji zajmuje procesor do końca limitu. Zawsze: `nice -n 10`, `--run_time` (twardy limit wewnątrz narzędzia), `timeout` z marginesem 30 do 60 s jako siatka bezpieczeństwa, `--threads` od 1 do 4. Dodaj `--rlimit_rss`, gdy cel może rosnąć w pamięci. `scripts/fuzzuj.sh` robi to w jednym wywołaniu.

## Długość sesji

- Cel próbny z błędem za kilkoma warunkami: sekundy.
- Prawdziwy parser: minuty do godzin; nowe pokrycie pojawia się szybko na początku, potem rzadko. `--exit_on_time 300` kończy sesję po pięciu minutach bez nowego pokrycia.
- Odczytuj `branch_coverage_percent` i `new_units_added` z ostatniego wiersza `Summary`: brak wzrostu pokrycia oznacza, że harness nie dociera do kodu (zła funkcja, zbyt wczesny `return`, wymagane inicjalizacje).

## Korpus między uruchomieniami

Trzymaj korpus w trwałym katalogu projektu (`fuzz/korpus/`), nie w katalogu tymczasowym. Przed commitem zminimalizuj: `honggfuzz -M -i fuzz/korpus -o fuzz/korpus-min -- ./cel`, sprawdź wynik i podmień katalog. Duże korpusy trzymaj w `git-lfs`.

## Krótki fuzzing w CI

- Na zmienionym parserze: sesja 1 do 5 minut z korpusem z repozytorium, `--exit_upon_crash --exit_code_upon_crash 3`.
- Odtworzenie wszystkich plików z `tests/awarie/` jako testy regresji (kod 0 wymagany).
- Długie sesje (godziny) poza głównym potokiem, np. nocne, z zapisem nowych wejść do korpusu.
- Wynik: kod 3 oznacza awarię; artefakty to katalog awarii i `HONGGFUZZ.REPORT.TXT`.

## Sprzątanie

Po sesji zostaw w wyniku pliki awarii, raport i zminimalizowany korpus. Skompilowane cele, `HF.sanitizer.log.*` i pośrednie korpusy usuń; w projekcie katalogi wyników dopisz do `.gitignore`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `honggfuzz` · danaco-id-1022 · plik `references/sesje-i-ci.md`
