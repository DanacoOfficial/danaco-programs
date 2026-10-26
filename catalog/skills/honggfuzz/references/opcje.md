---
skill: honggfuzz
danaco-id: danaco-id-1022
program: honggfuzz
plik: references/opcje.md
temat: "Opcje honggfuzz 2.6, tryby wejścia, limity zasobów i kody wyjścia"
---

# Opcje honggfuzz

## Kiedy czytać ten plik

Gdy potrzebujesz opcji spoza przepisów w `SKILL.md`, ustawiasz limity zasobów albo interpretujesz kod wyjścia.

## Wejście i wyjście

| Opcja | Znaczenie |
|---|---|
| `-i, --input KAT` | katalog korpusu początkowego |
| `-o, --output KAT` | gdzie trafiają nowe wejścia i skorygowany korpus; bez tej opcji używany jest katalog `-i` |
| `-W, --workspace KAT` | katalog roboczy: awarie, raport, pliki sanitizera (domyślnie `.`) |
| `--crashdir KAT` | osobny katalog awarii |
| `--covdir_new KAT` | nowe pokrycie po fazie rozruchu w osobnym katalogu |
| `-s, --stdin_input` | wejście na stdin zamiast pliku `___FILE___` |
| `-e, --extension` | rozszerzenie plików wejściowych (domyślnie `fuzz`); ustaw, gdy cel sprawdza rozszerzenie |
| `-F, --max_file_size` | maksymalny rozmiar wejścia w bajtach (domyślnie 1 MiB); dla małych formatów obniż |
| `-w, --dict PLIK` | słownik w formacie libFuzzera (`"token"`, `#` komentarz) |
| `--only_printable` | tylko drukowalne wejścia, dla protokołów tekstowych |
| `-R, --report PLIK` | miejsce raportu (domyślnie `<workspace>/HONGGFUZZ.REPORT.TXT`) |

## Sterowanie sesją

| Opcja | Znaczenie |
|---|---|
| `--run_time S` | limit czasu sesji; 0 oznacza brak limitu |
| `-N, --iterations N` | limit liczby iteracji |
| `--exit_on_time S` | zakończ, gdy przez S sekund nie pojawiło się nowe pokrycie |
| `--exit_upon_crash` | zakończ po pierwszej awarii |
| `--exit_code_upon_crash K` | kod wyjścia honggfuzza po pierwszej awarii (skrypt paczki używa 3) |
| `-n, --threads N` | liczba wątków; domyślnie liczba procesorów podzielona przez 2 |
| `-t, --timeout S` | limit jednego uruchomienia celu, domyślnie 1 s; zawieszenie to timeout, nie awaria |
| `-T, --tmout_sigvtalrm` | traktuj timeouty jak awarie |
| `-r, --mutations_per_run N` | maksymalna liczba mutacji na przebieg (domyślnie 6) |
| `-M, --minimize` | minimalizacja korpusu; bez `-o` kasuje pliki z katalogu wejściowego |
| `-x, --noinst` | tryb statyczny bez instrumentacji |
| `-V, --verifier` | weryfikacja awarii przez ponowne uruchomienie |
| `-v, --verbose` | log tekstowy zamiast interfejsu z kodami sterującymi; w logach agenta zawsze |
| `-q, --quiet`, `-d, --debug`, `-l, --logfile` | poziom i miejsce logu |
| `-S, --sanitizers` | ustawienia sanitizerów dla celu |
| `-u, --save_all`, `-U, --save_smaller` | zapis wszystkich przypadków albo mniejszych wariantów |
| `-B, --stackhash_bl PLIK` | lista skrótów stosu do pominięcia (znane, zaakceptowane błędy) |
| `-E, --env`, `--clear_env` | zmienne środowiska celu |

## Limity zasobów celu

`--rlimit_as`, `--rlimit_rss`, `--rlimit_data`, `--rlimit_stack`, `--rlimit_core` (wszystko w MiB). `--rlimit_rss` ustawia też `soft_rss_limit_mb` sanitizerów, więc cel, który rośnie bez końca, zakończy się raportem zamiast zajęcia pamięci serwera. Dla celów przetwarzających duże struktury ustaw `--rlimit_rss 2048`.

## Tryby specjalne

- `--netdriver` i `--socket_fuzzer`: fuzzing serwerów sieciowych przez bibliotekę netdriver; wymaga celu zbudowanego z odpowiednią biblioteką.
- `-c, --mutate_cmd`, `--pprocess_cmd`, `--ffmutate_cmd`: zewnętrzne polecenia mutujące lub poprawiające wygenerowane pliki, np. przeliczające sumę kontrolną formatu, której mutator losowy nie trafi.
- `--pin_thread_cpu N`: przypięcie wątków do procesorów; na serwerze współdzielonym nie używaj.

## Kody wyjścia i pliki wyniku

Honggfuzz kończy się kodem 0 po limicie czasu albo iteracji, także gdy znalazł awarie, dopóki nie ustawisz `--exit_code_upon_crash`. Wynik czytaj z pliku, nie z kodu: `HONGGFUZZ.REPORT.TXT` (opis, sygnał, adres, skrót stosu, stos), pliki `SIGABRT.*.fuzz`, `SIGSEGV.*.fuzz`, `HF.sanitizer.log.<pid>`, a w ostatnim wierszu logu `Summary iterations:… crashes_count:… timeout_count:… branch_coverage_percent:…`.

Dla celu zbudowanego nakładką gcc pole `guard_nb` w podsumowaniu wynosi 0, a dla clanga jest dodatnie; to różnica sposobu raportowania instrumentacji, nie brak działania: awaria za warunkiem w czterech krokach została znaleziona w obu wariantach w 1 do 2 s.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `honggfuzz` · danaco-id-1022 · plik `references/opcje.md`
