---
skill: locust
danaco-id: danaco-id-1036
program: locust
plik: references/results-and-thresholds.md
temat: "Odczyt wyników Locust: pliki CSV, percentyle, punkt przełamania, wąskie gardło generatora i raport dla klienta"
---
# Wyniki i progi

## Kiedy czytać ten plik

Sięgnij po ten plik po teście: żeby odczytać liczby, ocenić, czy test jest wiarygodny, i opisać wynik klientowi.

## Pliki wyników

| Plik | Zawartość |
|---|---|
| `PREFIKS_stats.csv` | wiersz na adres i wiersz `Aggregated`: liczba żądań, błędy, średnia, percentyle (50%, 66%, … 99.99%), `Requests/s`, `Failures/s` |
| `PREFIKS_stats_history.csv` | przebieg w czasie (co sekundę), potrzebny do wykresu obciążenia i punktu przełamania |
| `PREFIKS_failures.csv` | rodzaje błędów z licznikami |
| `PREFIKS_exceptions.csv` | wyjątki w kodzie scenariusza |
| `report.html` | raport z wykresami (opcja `--html`) |

`--csv-full-history` zapisuje pełną historię każdego adresu. `--json-file X` zapisuje `X.json` i nie drukuje tabeli.

## Jak czytać liczby

- **Percentyle**: p50 to typowy użytkownik, p95 i p99 to ogon. Podawaj p95 jako główny wskaźnik, bo średnia ukrywa wolne odpowiedzi.
- **Requests/s**: przepustowość; rośnie z liczbą użytkowników do punktu nasycenia, potem płaska lub spada.
- **Odsetek błędów**: powyżej 1% przy obciążeniu docelowym oznacza przekroczenie możliwości lub błąd scenariusza.
- **Pierwsze sekundy**: rozgrzewanie połączeń i pamięci podręcznych zawyża czasy; użyj `--reset-stats` po narośnięciu użytkowników.

## Punkt przełamania

1. Uruchom serię testów z rosnącą liczbą użytkowników (10, 20, 40, 80) po 60 s każdy, a przy dużym zakresie użyj `LoadTestShape`.
2. Dla każdego kroku zapisz p95, RPS i odsetek błędów (`scripts/progi.py` drukuje wartości).
3. Punkt przełamania to pierwszy krok, w którym p95 przekracza próg lub RPS przestaje rosnąć mimo wzrostu użytkowników.
4. Pojemność robocza to ok. 70% tej wartości.

## Wiarygodność pomiaru

- Procesor generatora poniżej 80% podczas testu (`top`); inaczej wynik mierzy generator.
- Cel i generator na jednym serwerze konkurują o procesor, więc liczby traktuj względnie i zaznacz to w raporcie.
- Test powtórz trzykrotnie; różnice p95 powyżej 20% oznaczają niestabilne środowisko.
- Limity systemu: `ulimit -n` ogranicza liczbę połączeń; błędy połączeń rosnące z `-u` to zwykle ten limit.

## Raport dla klienta

Podaj: scenariusz i proporcje zadań, środowisko (wersja Locust, maszyna, cel), obciążenie (użytkownicy, tempo,
czas), tabelę p50, p95, p99, RPS i błędów dla każdego kroku, punkt przełamania, wskazane wąskie gardło (jeśli
zmierzone) i pliki dowodowe (`*_stats.csv`, `report.html`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `locust` · danaco-id-1036 · plik `references/results-and-thresholds.md`
