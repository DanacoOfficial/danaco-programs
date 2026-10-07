# Dodatkowe flagi i wybór narzędzia (materiał uzupełniający)

Ten plik zawiera treść, która w `SKILL.md` zajęłaby zbyt dużo miejsca na rzeczy używane rzadziej:
pełne listy flag trzech narzędzi (na podstawie ich `--help`, nie wszystkie pozycje przetestowane
osobno — oznaczone wprost) oraz zbiorczą tabelę „pytanie klienta → narzędzie → skill” obejmującą
całą rodzinę profilerów na serwerze Nexusa, nie tylko te cztery z tej paczki.

## heaptrack_print — pełna lista flag (uzupełnienie tabeli z SKILL.md sekcja 3)

Flagi `-f`, `-l`, `-n`, `-d`, `-F`, `-M`, `--filter-bt-function` są opisane i przetestowane w
`SKILL.md` (przepisy 5–7). Pozostałe, dostępne wg `heaptrack_print --help`, **nieprzetestowane
osobno w tej sesji** (składnia poniżej pochodzi z opisu narzędzia, nie z uruchomienia):

| Flaga | Znaczenie |
|---|---|
| `-t`, `--shorten-templates` (domyślnie `=1`, włączone) | skraca długie identyfikatory szablonów C++ w wypisywanych stosach — czytelniejsze stosy dla kodu z dużą ilością szablonów/STL |
| `-m`, `--merge-backtraces` (domyślnie `=1`, włączone) | scala identyczne stosy wywołań w jedną pozycję zamiast wypisywać każde wystąpienie osobno; ostrzeżenie z `--help`: scalony szczyt zużycia **nie jest dokładny** (`NOTE: the merged peak consumption is not correct`) — przy analizie dokładnego szczytu pamięci per-alokacja rozważ `-m 0` |
| `-s`, `--sub-peak-limit` (domyślnie 5) | ile wariantów stosu wywołań pokazać pod każdą scaloną pozycją peaku |
| `-H`, `--print-histogram <plik>` | zapisuje histogram rozmiarów alokacji do osobnego pliku (format do dalszego przetworzenia, nie do bezpośredniego czytania) |
| `-a`, `--print-allocators` (domyślnie `=1`, włączone) | sekcja „MOST CALLS TO ALLOCATION FUNCTIONS” — już widoczna w domyślnym wyjściu (przepis 5) |
| `-T`, `--print-temporary` (domyślnie `=1`, włączone) | sekcja „MOST TEMPORARY ALLOCATIONS” — już widoczna w domyślnym wyjściu (przepis 5) |
| `-p`, `--print-peaks` (domyślnie `=1`, włączone) | sekcja „PEAK MEMORY CONSUMERS” — już widoczna w domyślnym wyjściu (przepis 5) |
| `--flamegraph-cost-type <typ>` | dla `-F`: co ma reprezentować wysokość słupka w foldowanych stosach — `allocations` (domyślnie), `temporary`, `leaked`, `peak` |
| `--massif-threshold <procent>` (domyślnie 1) | dla `-M`: próg, poniżej którego alokacje grupowane są w zbiorczą pozycję „below threshold” |
| `--massif-detailed-freq <N>` (domyślnie 2) | dla `-M`: co która migawka ma być szczegółowa (mniejsza częstość = mniejszy plik) |
| `--suppressions <plik>` | wczytaj listę tłumionych „wycieków” w formacie sufiksów LSAN (`leak:wzorzec` per wiersz) — do pomijania znanych, akceptowalnych alokacji bibliotek systemowych |
| `--disable-embedded-suppressions` | ignoruj tłumienia osadzone w samym pliku danych (funkcja `__lsan_default_suppressions` w profilowanym programie) |
| `--disable-builtin-suppressions` | ignoruj wbudowane w `heaptrack_print` tłumienia znanych alokacji bibliotek systemowych |
| `--print-suppressions` (domyślnie `=0`) | pokaż statystykę dopasowanych tłumień |

Praktyczna uwaga potwierdzona w przepisie 4/5: nawet przy prostym programie testowym (dwie funkcje
alokujące) domyślne wyjście zawiera jedną dodatkową pozycję spoza kodu klienta —
`call_init`/`_dl_init` z `/lib64/ld-linux-x86-64.so.2` (73,73 KB — inicjalizacja dynamicznego
linkera). To normalne tło procesu, nie błąd w profilowanym kodzie; przy realnych programach z wieloma
bibliotekami współdzielonymi takich pozycji tła będzie więcej — filtruj po nazwie własnego pliku
źródłowego (`--filter-bt-function` albo zwykłe przejrzenie, czy pozycja wskazuje na kod klienta czy
na `/usr/lib/...`/`/lib64/...`).

## asprof — flagi dostępne, ale nieprzetestowane w tej sesji

Zdarzenia i flagi `-e cpu`, `-e itimer`, `-e alloc`, `-e lock`, `-d`, `-f`, wraz z `--alloc`/`--lock`
jako progi, są przetestowane w `SKILL.md` (przepisy 10–14). Pozostałe, wg pełnego `asprof --help`
(uruchomionego bez argumentów), warte odnotowania na przyszłość:

| Flaga/zdarzenie | Znaczenie |
|---|---|
| `-e nativemem` + `--nativemem <bajty>` | profilowanie natywnych alokacji JVM (poza stertą Javy — bufory JNI, biblioteki natywne) — inne niż `-e alloc` (który mierzy obiekty Javy) |
| `-e wall` + `--wall <interwał>` | profil zegara ściennego wszystkich wątków niezależnie od stanu (w tym śpiących/zablokowanych) — inaczej niż `cpu`/`itimer`, które mierzą tylko czas aktywnego wykonania |
| `-e cache-misses` | zdarzenie sprzętowe (licznik cache CPU) — **prawdopodobnie ma ten sam problem z `perf_event_paranoid` co `samply`**, nie testowano wprost w tej sesji; jeśli JVM go obsługuje przez własny mechanizm (jak `cpu`, przepis 11), może zadziałać mimo ograniczenia — wymaga potwierdzenia przed obietnicą klientowi |
| `-t`, `--threads` | rozbij wynik per wątek zamiast zbiorczo |
| `-s`, `--simple` | krótkie nazwy klas zamiast w pełni kwalifikowanych (FQN) |
| `-g`, `--sig` | dopisz sygnatury metod do nazw w wyniku |
| `--dot` | nazwy klas z kropką zamiast ukośnika (`java.lang.String` zamiast `java/lang/String`) |
| `-j <głębokość>` | maksymalna głębokość zbieranego stosu Javy (domyślna zależy od wersji) |
| `--begin <funkcja>` / `--end <funkcja>` | rozpocznij/zakończ profilowanie automatycznie, gdy JVM wykona wskazaną metodę — profilowanie tylko wybranego fragmentu długo działającej aplikacji |
| `--trace <metoda>` | instrumentacja pojedynczej metody z opcjonalnym progiem opóźnienia |
| `-o jfr` / `--jfropts`/`--jfrsync` | format Java Flight Recorder — otwiera się narzędziami spoza serwera (Java Mission Control), przydatny, gdy klient chce przeanalizować wynik lokalnie na własnym komputerze zamiast w przeglądarce |
| `-o otlp` | eksport w formacie OpenTelemetry — integracja z zewnętrznym systemem obserwowalności (poza zakresem tej piaskownicy, wymagałby sieci poza pośrednikiem) |
| `--all` | skrót włączający jednocześnie `cpu`, `wall`, `alloc`, `live`, `nativemem`, `lock` |
| `-I <wzorzec>` / `-X <wzorzec>` | ograniczenie wyniku do/z pominięciem stosów pasujących do wzorca — przydatne przy dużych aplikacjach, gdzie interesuje tylko jeden pakiet/moduł |

## memray — podpolecenia dostępne, ale nieprzetestowane w tej sesji

`run`, `flamegraph`, `table`, `summary`, `stats`, `tree` (jako potwierdzona pułapka) są przetestowane
w `SKILL.md`. Dodatkowo, wg `memray --help`:

- **`memray parse <plik.bin>`** — wypisuje surowe rekordy z pliku wynikowego, wiersz po wierszu; opisane
  jako narzędzie do debugowania samego formatu pliku, nie do zwykłej analizy alokacji klienta —
  **nieprzetestowane**, prawdopodobnie przydatne tylko przy podejrzeniu uszkodzonego pliku `.bin`.
- **`memray transform <plik.bin>`** — konwersja do innych formatów raportu; **nieprzetestowane**,
  dokładny zestaw formatów docelowych wymaga sprawdzenia `--help` w razie potrzeby.
- **`memray live` / `run --live` / `run --live-remote`** — podgląd alokacji na żywo przez
  interaktywnego klienta terminalowego łączącego się na porcie (domyślnie losowym, `--live-port` do
  ustawienia na sztywno). **Nieprzetestowane w tej sesji** — na podstawie potwierdzonego zawieszenia
  `memray tree` (też oparty na Textual) racjonalne jest założenie, że `live` ma ten sam wymóg
  prawdziwego terminala/klienta i **nie nadaje się do wywołania bezinteraktywnego** przez agenta;
  traktuj jak `tree`, dopóki ktoś nie potwierdzi inaczej bezpośrednim testem.
- **`run --aggregate`** — zapisuje zagregowane statystyki zamiast pełnej listy alokacji; mniejszy
  plik wynikowy kosztem szczegółowości (np. brak pełnej historii czasowej do `--temporal`
  we `flamegraph`). Przydatne przy bardzo długich profilowaniach, gdzie pełny zapis alokacji urósłby
  nadmiernie — **nieprzetestowane**, brak zmierzonej różnicy rozmiaru w tej sesji.
- **`run --compress-on-exit` / `--no-compress`** — kompresja pliku wynikowego LZ4 po zakończeniu;
  domyślne zachowanie zależy od wersji — **nie sprawdzano wprost**, w testach tej sesji pliki `.bin`
  (12–13 KB dla programów rzędu dziesiątek MB szczytu) już były małe bez jawnej flagi.
- **`run --trace-python-allocators`** — śledzi też wewnętrzny alokator pul obiektów CPythona
  (`pymalloc`), dający drobniejszy wgląd niż domyślne śledzenie na poziomie `malloc`/`free` — przydatne
  przy analizie fragmentacji pamięci samego interpretera, nie kodu klienta — **nieprzetestowane**.

## Zbiorcza tabela wyboru narzędzia (cała rodzina profilerów na serwerze)

| Pytanie klienta | Narzędzie | Skill |
|---|---|---|
| Wyciek/szczyt pamięci w programie C/C++ | `heaptrack` | **ten skill**, przepisy 4–9 |
| Błędny dostęp do pamięci w C/C++ (nie rozmiar, tylko poprawność) | `valgrind --tool=memcheck`, `-fsanitize=address` | `sledzenie-i-profilowanie`, `narzedzia-c-cpp` |
| Która funkcja C/C++ zjada czas CPU | `gprof` (wymaga `-pg`) albo `valgrind --tool=callgrind` (bez rekompilacji) | **ten skill** przepis 3, `sledzenie-i-profilowanie` przepis 9 |
| Wyścig wątków w C/C++ | `valgrind --tool=helgrind` | `sledzenie-i-profilowanie` |
| Jakie pliki/sieć/blokady otwiera program (bez zmiany kodu) | `strace`, `ltrace` | `sledzenie-i-profilowanie` |
| Zużycie pamięci Pythona, ze stosem wywołań do linii kodu | `memray` | **ten skill**, przepisy 15–19 |
| Profil czasu CPU/linia-po-linii Pythona | `py-spy` | `python-kod` |
| Profil CPU + pamięć + GPU Pythona linia-po-linii naraz | `scalene` | `profilery-wydajnosci` |
| Profil CPU aplikacji Node.js (flame graph z V8) | `0x` | `profilery-wydajnosci` |
| Profil CPU/alokacji/blokad aplikacji JVM (Java/Kotlin/Scala) | `asprof` (async-profiler) | **ten skill**, przepisy 10–14 |
| Profil CPU dowolnego programu natywnego (próbkowanie sprzętowe) | `samply` — **niedziałające tu**, patrz zamienniki wyżej | **ten skill**, przepisy 1–2 (diagnoza), 3 (zamiennik) |
| Prosty pomiar szczytu RSS całego procesu, bez szczegółów | `/usr/bin/time -v` | `sledzenie-i-profilowanie` |
| Powtarzalny pomiar czasu wykonania polecenia (nie profil wewnętrzny) | `hyperfine` | rejestr sekcji „Testy i przeglądarki” |

Zasada ogólna widoczna w całej tej rodzinie skilli: **żadne narzędzie oparte na `perf_event_open`
(liczniki sprzętowe CPU) nie działa w tej piaskownicy** (`perf_event_paranoid=4`, potwierdzone
niezależnie w trzech miejscach: `samply`, surowy `perf`, `flamegraph`/`cargo-flamegraph`) — zamienniki
to zawsze narzędzia oparte na instrumentacji kompilatora (`gprof`) albo emulacji/przechwytywaniu
wywołań (`valgrind`, `heaptrack` przez `LD_PRELOAD`, `strace`/`ltrace` przez `ptrace`). Druga,
niezależna restrykcja (`yama/ptrace_scope=1`) blokuje dodatkowo **dołączanie do już działającego
procesu** wszędzie, gdzie mechanizm dołączania opiera się na `ptrace`/debugger API (`heaptrack -p`,
`memray attach`, prawdopodobnie też `gdb -p` na cudzym procesie) — JVM jest tu wyjątkiem, bo
`asprof`/`jattach` korzystają z wbudowanego w samą JVM mechanizmu Dynamic Attach przez gniazdo Unix,
niezwiązanego z `ptrace`.
