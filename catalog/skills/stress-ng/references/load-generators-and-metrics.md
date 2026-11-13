---
skill: stress-ng
danaco-id: danaco-id-1258
program: stress-ng
plik: references/load-generators-and-metrics.md
temat: "Dobór obciążników stress-ng do pytania, metody CPU i pamięci, odczyt metryk bogo ops, YAML, klasy"
---

# Obciążniki i metryki stress-ng

## Kiedy czytać ten plik

Czytaj, gdy trzeba dobrać obciążnik do konkretnego pytania (stabilność procesora, błędy pamięci, zachowanie
dysku, narzut planisty), albo zinterpretować tabelę metryk i plik YAML po próbie.

## Dobór obciążnika do pytania

| Pytanie | Obciążnik i parametry | Co sprawdza |
|---|---|---|
| czy procesor jest stabilny pod pełnym obciążeniem | `--cpu 1 --cpu-method all --verify --timeout 30s` | poprawność obliczeń na jednym wątku |
| przepustowość operacji zmiennoprzecinkowych | `--cpu 1 --cpu-method matrixprod` | mnożenie macierzy, jednostki FP i pamięć podręczna |
| czy pamięć RAM nie zwraca błędów | `--vm 1 --vm-bytes 256M --vm-method all --verify` | wzorce zapisu i odczytu z kontrolą |
| przepustowość pamięci | `--stream 1 --stream-index 3` | kopiowanie, skalowanie, dodawanie tablic |
| zachowanie przy małej pamięci | `--vm 1 --vm-bytes 512M --vm-keep` | stronicowanie i swap (tylko za zgodą właściciela) |
| zapis i odczyt plików | `--hdd 1 --hdd-bytes 64M --temp-path "$TMPDIR"` | system plików, sterownik, urządzenie |
| fsync i dziennik | `--fsync 1`, `--sync-file 1` | opóźnienie trwałego zapisu |
| przełączanie kontekstu i potoki | `--switch 2`, `--pipe 2` | narzut planisty |
| pamięć podręczna procesora | `--cache 1`, `--l1cache 1` | rozmiar i zachowanie poziomów pamięci podręcznej |
| gniazda i jądro | `--sock 1`, `--futex 1` | stos sieciowy i synchronizacja |
| chłodzenie, alarmy temperatury | `--cpu 4 --cpu-load 50 --tz --timeout 60s` | temperatury stref (`--tz`) przy częściowym obciążeniu |

Każda kolumna „parametry” zawiera tylko bezpieczne wartości startowe. Zwiększanie liczby instancji i czasu
uzgadniaj z właścicielem serwera.

## Metody procesora i pamięci

`--cpu-method` wybiera algorytm (komunikat błędu po `stress-ng --cpu-method help` wypisuje wszystkie dostępne
wartości): `matrixprod` (mnożenie macierzy), `fft`, `sqrt`, `hanoi`, `int64`, `double`, `all` (kolejno wszystkie).
Domyślne `all` obejmuje kilkadziesiąt metod i daje mniej powtarzalne liczby niż jedna wybrana — do porównań
wybierz jedną metodę i podawaj ją w raporcie.

`--vm-method` wybiera wzorzec pamięci (lista tak samo: `stress-ng --vm-method help`): `flip` (odwracanie bitów),
`walk-1d`, `walk-0a`, `zero-one`, `galpat-0`, `prime-0`, `rowhammer`, `all`. Wzorce `galpat` i `walk` są wolne,
ale wykrywają błędy pamięci; `rowhammer` obciąża komórki sąsiednich wierszy i nie nadaje się do zwykłej próby.

## Odczyt tabeli metryk

Z `--metrics` (albo `--metrics-brief`) program wypisuje po zakończeniu tabelę:

| Kolumna | Znaczenie |
|---|---|
| `bogo ops` | liczba wykonanych operacji w całym czasie |
| `real time (secs)` | czas zegarowy obciążnika |
| `usr time`, `sys time` | czas procesora w trybie użytkownika i jądra, sumarycznie |
| `bogo ops/s (real time)` | operacje na sekundę czasu zegarowego — liczba do porównań |
| `bogo ops/s (usr+sys time)` | operacje na sekundę czasu procesora |
| `CPU used per instance (%)` | wykorzystanie procesora przez instancję, ok. 100% przy `--cpu 1` bez limitu |
| `RSS Max (KB)` | największy zestaw rezydentny |

Wiersze `skipped`, `passed`, `failed`, `metrics untrustworthy` pod tabelą mówią o poprawności całej próby.

**Bogo ops to jednostka względna.** Operacja `cpu` i operacja `vm` to coś zupełnie innego; porównuje się ten
sam obciążnik, z tą samą metodą, tą samą liczbą instancji i tym samym czasem na dwóch maszynach albo
przed i po zmianie.

## Plik YAML

`--yaml plik.yaml` zapisuje sekcje: `build-info` (kompilator), `system-info` (wersja stress-ng, host,
jądro, `totalram`, `freeram`, liczba procesorów, `ticks-per-second`) i `metrics` (lista obciążników). Pola
metryk: `stressor`, `bogo-ops`, `bogo-ops-per-second-usr-sys-time`, `bogo-ops-per-second-real-time`,
`wall-clock-time`, `user-time`, `system-time`, `cpu-usage-per-instance`, `max-rss`. Do porównań
automatycznych czytaj plik YAML (np. `python3 -c "import yaml"` w środowisku `narzedzia`), a nie tabelę
tekstową.

## Obserwacja podczas próby

W drugim terminalu (albo po próbie) czytaj stan systemu: `uptime`, `vmstat 1 5`, `sar`, `sensors`.
stress-ng ma też własne wskaźniki: `--vmstat 1` (pamięć i procesy), `--thermalstat 1` (temperatury i
obciążenie CPU), `--tz` (strefy termiczne w wyniku), `--ios` (średnie szybkości I/O). Dodaj je do polecenia,
gdy zlecenie dotyczy temperatur lub zasobów.

## Zasady raportu

W raporcie podaj: wersję (`stress-ng 0.22.01`), pełne polecenie, liczbę wątków maszyny, czas próby, liczby
`bogo ops/s (real time)`, wiersze `passed/failed/skipped/metrics untrustworthy` oraz stan obciążenia
serwera przed próbą (`uptime`). Próbę powtórz co najmniej 3 razy i podaj medianę, bo wynik zależy od
innych procesów na maszynie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stress-ng` · danaco-id-1258 · plik `references/load-generators-and-metrics.md`
