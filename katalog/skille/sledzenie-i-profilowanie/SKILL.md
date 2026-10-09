---
name: sledzenie-i-profilowanie
description: "Obserwacja i profilowanie działających procesów na Linuksie — śledzenie wywołań systemowych (`strace`) i bibliotecznych (`ltrace`), pełny zestaw Valgrind (`valgrind`: wycieki pamięci memcheck, wyścigi wątków helgrind, profil sterty massif, profil czasu callgrind), oraz profiler systemowy `perf` i generator wykresów płomieniowych `flamegraph`/`cargo-flamegraph` — TE OSTATNIE TRZY NIE DZIAŁAJĄ w obecnej konfiguracji serwera bez sudo (potwierdzone testem, sekcja 2). Sięgaj po ten skill, gdy trzeba zobaczyć, jakie pliki/sieć/blokady otwiera program (bez modyfikowania kodu), znaleźć wyciek pamięci albo wyścig wątków w kodzie C/C++, albo zmierzyć podstawowe zużycie CPU/pamięci procesu. Do profilowania Pythona użyj `py-spy` (skill `python-kod`, działa bez tych ograniczeń uprawnień)."
license: strace — licencja LGPL-2.1+. ltrace — GNU GPLv2+. Valgrind — GNU GPLv2+ (silnik) z częściami BSD. perf — GNU GPLv2 (część jądra Linux). flamegraph (crate Rust) — MIT/Apache-2.0. Wszystkie wolne, bez ograniczeń komercyjnych.
---

# sledzenie-i-profilowanie — strace, ltrace, valgrind, perf, flamegraph

## 1. Do czego służy ta paczka i kiedy sięgać

Sześć poleceń do obserwacji DZIAŁAJĄCEGO procesu na poziomie systemu operacyjnego, bez modyfikowania
jego kodu źródłowego — w dwóch bardzo różnych sytuacjach uprawnień na tym serwerze:

- **`strace`** — loguje KAŻDE wywołanie systemowe (otwarcie pliku, zapis, połączenie sieciowe,
  blokada) z argumentami i wynikiem — „co program faktycznie robi na styku z systemem”.
- **`ltrace`** — analogicznie, ale na poziomie wywołań **bibliotek współdzielonych** (np. `malloc`,
  `strcpy`, funkcje z `libc`) — „co program robi na styku z bibliotekami”.
- **`valgrind`** — rodzina narzędzi uruchamiających program w WIRTUALNEJ maszynie instrumentującej
  KAŻDĄ instrukcję: `memcheck` (błędy pamięci — domyślne narzędzie), `helgrind` (wyścigi wątków),
  `massif` (profil zużycia sterty w czasie), `callgrind` (profil liczby wykonanych instrukcji per
  funkcja).
- **`perf`** / **`flamegraph`** / **`cargo-flamegraph`** — **PROFILOWANIE PRZEZ SPRZĘTOWE/JĄDROWE
  LICZNIKI WYDAJNOŚCI — NA TYM SERWERZE WYMAGA UPRAWNIEŃ, KTÓRYCH AGENT NIE MA** (potwierdzone testem
  bezpośrednio, sekcja 2) — opisane tu głównie po to, żeby agent **rozpoznał ograniczenie i sięgnął
  po realną alternatywę** zamiast tracić czas na debugowanie „dlaczego to nie działa”.

**Mocne strony:**
- **`strace`/`ltrace` nie wymagają specjalnych uprawnień** do śledzenia WŁASNYCH procesów potomnych
  (potwierdzone testem — działają od razu, bez sudo, bez zmiany konfiguracji jądra).
- **`valgrind memcheck`/`helgrind` znajdują DOKŁADNE miejsce błędu** (plik, linia, adres pamięci) —
  potwierdzone testem: wyciek 40 B zlokalizowany co do linii kodu (przepis 6), wyścig wątków z
  pełnymi stosami OBU konfliktujących wątków (przepis 7).
- **`/usr/bin/time -v` jako lekka, zawsze dostępna alternatywa dla `perf`** — CPU%, szczytowe zużycie
  pamięci, liczba przełączeń kontekstu, bez ŻADNYCH ograniczeń uprawnień (przepis 12).
- **`valgrind --tool=callgrind` jako alternatywa dla `perf`/`flamegraph`** przy analizie „która
  funkcja zjada najwięcej czasu” — wolniejsza (instrumentacja software'owa, nie liczniki sprzętowe),
  ale działa BEZ ŻADNYCH specjalnych uprawnień (przepis 11).

**Kiedy NIE używać i czym zastąpić:**
- **Profilowanie kodu Pythona** → `py-spy` (skill `python-kod`) — działa bez ograniczeń uprawnień
  opisanych tu dla `perf`, bo próbkuje stos przez `ptrace` na WŁASNYM potomku, nie przez liczniki
  jądra.
- **Fuzzing/sanitizery dla C/C++/Rust** → `clang`/`cargo-narzedzia-jakosci` (skille osobne) — inny
  cel (znajdowanie błędów przez losowe dane), nie obserwacja normalnego przebiegu.
- **Debugowanie interaktywne z breakpointami** → `debugery-natywne` (`gdb`/`lldb`) — `strace`/
  `ltrace`/`valgrind` OBSERWUJĄ bez zatrzymywania, debuger ZATRZYMUJE program w konkretnym miejscu.
- **Profilowanie z prawdziwymi licznikami sprzętowymi CPU** (cache misses, branch mispredictions) →
  **niedostępne na tym serwerze bez sudo** — jeśli zadanie absolutnie tego wymaga, zgłoś to jako
  ograniczenie środowiska wymagające interwencji administratora (zmiana `perf_event_paranoid`), nie
  próbuj obejść przez sztuczki bez uprawnień.

**Zamienniki na serwerze:** `py-spy` (profilowanie Pythona, skill `python-kod`), `clang`
+ sanitizery (wykrywanie błędów pamięci/wątków jako ALTERNATYWA dla `valgrind`, szybsza, ale wymaga
przekompilowania kodu — `valgrind` działa na GOTOWEJ binarce bez rekompilacji), `debugery-natywne`
(zatrzymanie i inspekcja zamiast obserwacji przebiegu).

## 2. Uruchamianie na serwerze Nexusa — kluczowe ograniczenie uprawnień

```
strace -V     # strace -- version 6.19
ltrace --version   # ltrace 0.7.91
valgrind --version # valgrind-3.26.0
perf --version     # perf version 7.0.14
flamegraph --version  # flamegraph 0.6.14
```
`/usr/bin/strace`, `/danaco-nexus/danaco-programs/bin/ltrace`, `/danaco-nexus/danaco-programs/bin/valgrind`, `/usr/bin/perf` — pakiety systemowe;
`/danaco-nexus/danaco-programs/bin/flamegraph` i `cargo flamegraph` (podkomenda cargo) — patrz skill
`cargo-narzedzia-jakosci` dla wersji Rust tego samego problemu.

**Potwierdzone bezpośrednim testem: `perf_event_paranoid` na tym serwerze ma wartość `4`**
(`cat /proc/sys/kernel/perf_event_paranoid`) — **najbardziej restrykcyjny możliwy poziom**. Każda
próba `perf stat`/`perf record` (i w konsekwencji `flamegraph`/`cargo flamegraph`, które używają
`perf` pod spodem) kończy się identycznym, szczegółowym błędem:
```
Error: No supported events found. Access to performance monitoring and observability
operations is limited. Consider adjusting /proc/sys/kernel/perf_event_paranoid setting...
without CAP_PERFMON, CAP_SYS_PTRACE or CAP_SYS_ADMIN Linux capability.
```
Agent w piaskownicy **nie ma sudo** (zakaz wprost w warunkach pracy), więc **nie może** zmienić tego
ustawienia — to NIE jest błąd instalacji ani wersji, tylko świadoma polityka bezpieczeństwa serwera.
**Zawsze sprawdź `cat /proc/sys/kernel/perf_event_paranoid` PRZED próbą `perf`/`flamegraph`/`cargo
flamegraph`** — wartość `2` lub wyższa (a tym bardziej `4`) oznacza, że te trzy narzędzia nie
zadziałają i trzeba od razu sięgnąć po alternatywę (`/usr/bin/time -v`, `valgrind --tool=callgrind`,
`py-spy` dla Pythona) zamiast tracić czas na próby.

**`strace`/`ltrace`/`valgrind` nie mają tego ograniczenia** — działają na WŁASNYCH procesach
potomnych bez specjalnych uprawnień (potwierdzone testem, sekcja 4), są jednak (szczególnie
`valgrind`) znacząco WOLNIEJSZE niż normalne wykonanie (instrumentacja każdej instrukcji) — nie
uruchamiaj ich na dużych, długo działających procesach bez wcześniejszego oszacowania czasu na
mniejszej próbce.

## 3. Przegląd opcji istotnych w praktyce

**`strace [-f] [-c] [-e trace=KATEGORIA] PROGRAM`**

| Opcja | Działanie |
|---|---|
| `-e trace=openat,write` | ogranicz log do WYBRANYCH wywołań (zamiast wszystkich — czytelniejsze) |
| `-e trace=file`/`network`/`process`/`signal` | gotowe kategorie zbiorcze zamiast wymieniania pojedynczych wywołań |
| `-f` | śledzi też procesy potomne (fork/clone) — bez tego widzisz tylko proces główny |
| `-c` | tryb podsumowania: tabela liczby wywołań i czasu per typ, zamiast pełnego logu chronologicznego |
| `-o PLIK` | zapisz log do pliku zamiast stderr |

**`ltrace PROGRAM`** — analogicznie do `strace`, ale dla funkcji bibliotecznych; `-e
NAZWA_FUNKCJI` ogranicza do konkretnych funkcji, `-c` daje podsumowanie jak w `strace`.

**`valgrind --tool=NARZĘDZIE [opcje] PROGRAM`**

| Narzędzie | Działanie |
|---|---|
| `memcheck` (domyślne, bez `--tool`) | błędy pamięci: wycieki, użycie po zwolnieniu, odczyt niezainicjowanej pamięci; `--leak-check=full` pełny szczegółowy raport wycieków z stosem alokacji |
| `helgrind` | wyścigi danych między wątkami — pełny stos OBU konfliktujących dostępów |
| `massif` | profil zużycia sterty W CZASIE (`--massif-out-file=PLIK`, potem `ms_print PLIK` do czytelnego wykresu ASCII) |
| `callgrind` | profil liczby wykonanych instrukcji per funkcja (`--callgrind-out-file=PLIK`, potem `callgrind_annotate PLIK`) — **działający bez sudo zamiennik `perf`/`flamegraph`** dla „która funkcja zjada najwięcej czasu” |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/sledzenie-i-profilowanie/`, kilka małych programów C kompilowanych
`clang -O0 -g` (celowe błędy/zachowania do zaobserwowania).

**1. `strace` — podstawowe śledzenie wywołań systemowych**
```
strace -e trace=openat,write ./plikowy
```
(program otwiera i zapisuje plik). Wynik potwierdzony testem:
```
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
openat(AT_FDCWD, "test_strace.txt", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 3
write(3, "dane\n", 5)                   = 5
```
Dokładny deskryptor pliku (`3`), dokładne flagi otwarcia, dokładna liczba zapisanych bajtów —
odpowiedź na „czy program faktycznie zapisał to, co powinien, do właściwego pliku”.

**2. `strace -c` — podsumowanie liczby i czasu wywołań**
```
strace -c ./plikowy
```
Wynik potwierdzony testem — tabela z kolumnami % czasu, sekundy, liczba wywołań per typ (`brk`,
`fstat`, `mmap`, `read`...), wiersz `total` na końcu (`100,00  0,000085  ...  36  1  total`) —
szybki przegląd „ile razy program faktycznie dotknął systemu” bez czytania pełnego chronologicznego
logu.

**3. `strace -f` — śledzenie procesów potomnych**
```
strace -f -e trace=process ./z_forkiem
```
Wynik potwierdzony testem: `clone(...) = 2849986` (nowy PID dziecka), potem log **osobno
oznaczony numerem PID** dla obu procesów (`[pid 2849985] exit_group(0)`, `[pid 2849986]
exit_group(0)`) — bez `-f` log pokazałby WYŁĄCZNIE proces rodzica, tracąc całą aktywność dziecka.

**4. `ltrace` — śledzenie wywołań biblioteki C**
```
ltrace ./alokacje
```
Wynik potwierdzony testem — dokładne argumenty i wartości zwracane:
```
malloc(64)                            = 0x637f8354e010
strcpy(0x637f8354e010, "test danaco") = 0x637f8354e010
free(0x637f8354e010)                  = <void>
```
Widoczne na poziomie WYŻSZYM niż `strace` (który pokazałby tylko `brk`/`mmap` związane z alokacją
pamięci przez `malloc`, nie samo wywołanie `malloc` jako takie) — `ltrace` do problemów na poziomie
API biblioteki, `strace` do problemów na styku z jądrem.

**5. Pułapka potwierdzona testem: `perf` na tym serwerze**
```
perf stat -e cpu-clock ls
```
Wynik potwierdzony testem: pełny, opisowy błąd cytowany w sekcji 2 (`perf_event_paranoid` = 4,
brak `CAP_PERFMON`) — NIE próbuj dalej z innymi zdarzeniami `-e`, przyczyna jest systemowa, nie
związana z konkretnym licznikiem.

**6. `valgrind memcheck` — wykrycie wycieku pamięci z dokładną lokalizacją**
```
valgrind --leak-check=full ./wyciek
```
(program alokuje 40 B i nigdy nie zwalnia). Wynik potwierdzony testem:
```
HEAP SUMMARY: in use at exit: 40 bytes in 1 blocks; total heap usage: 1 allocs, 0 frees
40 bytes in 1 blocks are definitely lost in loss record 1 of 1
   at 0x4850858: malloc (vg_replace_malloc.c:447)
   by 0x4001158: main (wyciek.c:3)
LEAK SUMMARY: definitely lost: 40 bytes in 1 blocks
```
`main (wyciek.c:3)` wskazuje DOKŁADNĄ linię alokacji, która nigdy nie została zwolniona — gotowe do
naprawy bez dalszego śledztwa.

**7. `valgrind helgrind` — wykrycie wyścigu danych między wątkami**
```
valgrind --tool=helgrind ./wyscig2
```
Wynik potwierdzony testem: `Possible data race during write of size 4 ... by thread #3` z pełnym
stosem (`praca (wyscig2.c:3)` → `mythread_wrapper` → `start_thread` → `clone`), zaraz potem `This
conflicts with a previous write ... by thread #2` z analogicznym stosem, i jawnie nazwany symbol
konfliktu: `Address 0x4004024 is 0 bytes inside data symbol "licznik"`. Dokładnie ta sama klasa błędu
co `-fsanitize=thread` w skillu `clang`, ale **bez potrzeby rekompilacji kodu** — użyteczne, gdy masz
tylko gotową binarkę klienta, nie źródła do ponownej kompilacji z sanitizerem.

**8. `valgrind massif` — profil zużycia sterty w czasie**
```
valgrind --tool=massif --massif-out-file=massif.out ./pamiec
ms_print massif.out
```
(program alokuje 50×100 KB, potem zwalnia wszystko). Wynik potwierdzony testem: `ms_print` narysował
CZYTELNY wykres ASCII zużycia pamięci w czasie, ze szczytem **4,769 MB** dokładnie odpowiadającym
50×100 000 B ≈ 4,77 MB zaalokowanym jednocześnie — wizualne potwierdzenie, KIEDY w czasie działania
programu zużycie pamięci osiąga maksimum, bez potrzeby zewnętrznego narzędzia do wykresów.

**9. `valgrind callgrind` — profil liczby wykonanych instrukcji (zamiennik `perf`)**
```
valgrind --tool=callgrind --callgrind-out-file=callgrind.out ./cel
callgrind_annotate callgrind.out
```
(program: prosta pętla 200 milionów iteracji). Wynik potwierdzony testem: `Events: Ir` (instruction
reads — licznik instrukcji, odpowiednik „ile pracy CPU” liczony programowo, nie przez sprzętowy
licznik jak `perf`), `Collected: 138574` (próbek), `callgrind_annotate` wypisał sformatowany raport
per funkcja gotowy do analizy „która funkcja odpowiada za największą liczbę wykonanych instrukcji” —
**to jest realnie działający zamiennik `perf`/`flamegraph` na tym serwerze**, kosztem znacznie
większego spowolnienia programu podczas pomiaru (instrumentacja software'owa każdej instrukcji).

**10. Pułapka potwierdzona testem: `flamegraph` — identyczne ograniczenie co `perf`**
```
flamegraph -o flame.svg -- ./cel
```
Wynik potwierdzony testem: `Failure to open event 'cpu/cycles/Pu' on PMU 'cpu'` — DOKŁADNIE ten sam
błąd `perf_event_paranoid`, bo `flamegraph` wewnętrznie wywołuje `perf record`. Nie oczekuj innego
zachowania niż w przepisie 5.

**11. Pułapka potwierdzona testem: `cargo flamegraph` — to samo ograniczenie dla Rust**
```
cargo flamegraph --output flame_rust.svg
```
Wynik potwierdzony testem: identyczny komunikat `perf_event_paranoid`, `failed to sample program,
exited with code: Some(255)` — potwierdza, że ograniczenie dotyczy WARSTWY SYSTEMOWEJ (jądro Linux),
nie konkretnego języka/narzędzia. Dla Rust zamiennikiem jest `cargo llvm-cov` (pokrycie, skill
`cargo-narzedzia-jakosci`) do analizy testów, i `valgrind --tool=callgrind` (przepis 9, działa
identycznie na binarce Rust jak na C) do profilu czasu wykonania.

**12. Alternatywa bez ograniczeń: `/usr/bin/time -v` — podstawowe metryki zasobów**
```
/usr/bin/time -v ./cel
```
Wynik potwierdzony testem — bez ŻADNYCH ograniczeń uprawnień, pełny raport:
```
Percent of CPU this job got: 88%
Maximum resident set size (kbytes): 1720
Minor (reclaiming a frame) page faults: 80
Voluntary context switches: 1
```
Nie zastępuje wykresu płomieniowego (nie pokazuje ROZKŁADU czasu per funkcja), ale daje NATYCHMIAST
dostępne podstawowe metryki (czas ściany, % wykorzystania CPU, szczytowa pamięć) do szybkiej oceny
„czy ten proces jest w ogóle wydajnościowo podejrzany”, zanim sięgniesz po cięższe narzędzie
(`callgrind`, przepis 9).

## 4a. Wzorce diagnozy — od objawu do polecenia (sprawdzone 02.10.2026)

Stan uprawnień bez zmian: `perf_event_paranoid = 4`, `ptrace_scope = 1` — `perf`/`flamegraph` nie
działają, `strace`/`ltrace`/`valgrind` działają na procesach uruchamianych przez siebie.

| Objaw | Polecenie | Na co patrzeć |
|---|---|---|
| „program wolno zapisuje/czyta” | `strace -c -f -o s.txt PROGRAM` | liczba `write`/`read` vs ilość danych |
| „nie widzi konfiguracji / pliku” | `strace -f -e trace=%file --status=failed PROGRAM` | ścieżki z `ENOENT`/`EACCES` — gdzie program naprawdę szuka |
| „wisi przy połączeniu” | `strace -f -T -e trace=connect,poll,read PROGRAM` | `<czas>` przy wywołaniu, `= 0 (Timeout)` |
| „do którego pliku to pisze?” | `strace -y -e trace=write PROGRAM` | `-y` zamienia numer deskryptora na ścieżkę |
| „gdzie ucieka CPU” (C/C++/Rust) | `valgrind --tool=callgrind` + `callgrind_annotate` | funkcje z największym `Ir` |
| „rośnie pamięć” | `valgrind --tool=massif` + `ms_print`; Python — skill `profilowanie-aplikacji` (memray) | szczyt i miejsce alokacji |

**Przepis 13 — zapis niebuforowany w liczbach.** Ten sam program Pythona zapisujący 20 000 wierszy:
plik otwarty `buffering=0` → `strace -c`: **20 000** wywołań `write` (99,6% czasu wywołań
systemowych); zwykły `open(…, "w")` → **14** wywołań `write`. Objaw w kodzie klienta: tysiące
`write` po kilka bajtów = brak bufora (Python `buffering=0`, C `setvbuf(_IONBF)`, zapis bajt po
bajcie w pętli). Naprawa: bufor, zapis wsadowy.

**Przepis 14 — skąd program czyta konfigurację.**
```bash
strace -f -e trace=%file --status=failed -o f.txt git config --list
grep -oE '"[^"]*config[^"]*"' f.txt | sort -u
```
Wynik: 43 nieudane operacje na plikach, m.in. `"/danaco-nexus/danaco-user/admin/.config/git/config"`,
`"/danaco-nexus/danaco-user/admin/.gitconfig"` — lista miejsc, w które można położyć konfigurację, bez
czytania dokumentacji. `--status=failed` (strace 6.x) zostawia tylko nieudane wywołania.

**Przepis 15 — zawieszone połączenie.**
```bash
strace -f -T -e trace=connect,poll,read -o n.txt timeout 5 curl -s -m 3 http://10.255.255.1:81/
```
W `n.txt`: `poll([{fd=4, events=POLLOUT} …], 2, 1000) = 0 (Timeout) <1.001138>` powtarzane do
limitu — program czeka na zestawienie połączenia TCP (adres nieosiągalny), a nie na odpowiedź
serwera. Rozróżnienie: zawieszenie na `connect`/`poll(POLLOUT)` = sieć/zapora; na `read` po udanym
`connect` = wolny serwer.

**Przepis 16 — deskryptor → ścieżka.**
`strace -y -e trace=write python3 -c 'open("a.log","w").write("x")'` →
`write(3</…/st/a.log>, "x", 1) = 1`.

**Koszt narzędzi (program C, pętla 50 mln iteracji):** natywnie 0,03 s; `valgrind` memcheck 0,53 s
(~18×); callgrind 1,05 s (~35×); `/usr/bin/time -v` bez narzutu (szczyt RSS 1720 KB). Skaluj dane
wejściowe pod valgrindem (mniejsza próbka), a czasy porównuj tylko w obrębie jednego narzędzia.

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** przed jakąkolwiek próbą `perf`/`flamegraph`/`cargo flamegraph` na tym serwerze
  ZAWSZE najpierw `cat /proc/sys/kernel/perf_event_paranoid` (sekcja 2) — oszczędza czas, wynik jest
  przewidywalny i potwierdzony.
- **Wydajność:** `strace`/`ltrace` — narzut minimalny na proste programy (potwierdzone testem, log
  pojawia się natychmiast); `valgrind` — zmierzone 02.10.2026: memcheck ~18×,
  callgrind ~35× wolniej niż natywnie (sekcja 4a) — zawsze testuj najpierw na MAŁEJ próbce
  danych/iteracji, zanim uruchomisz na pełnym, realnym obciążeniu.
- **Pułapka `perf_event_paranoid=4`** (sekcja 2, przepisy 5/10/11) — najważniejsza pułapka całej
  paczki; nie trać czasu na warianty `-e` czy flagi `perf`/`flamegraph`, przyczyna jest systemowa.
- **Pułapka `-f` pominięte w `strace`** (przepis 3) — bez tej flagi cała aktywność procesów
  potomnych jest NIEWIDOCZNA w logu, co może prowadzić do błędnego wniosku „program nic nie robi”,
  gdy w rzeczywistości cała praca dzieje się w dziecku.
- **Limit `valgrind`** — wymaga binarki naprawdę wykonywalnej na tej architekturze (x86_64) i nie
  obsłuje wszystkich instrukcji egzotycznych/najnowszych rozszerzeń SIMD w pełni — dla typowego kodu
  C/C++/Rust bez problemu, dla kodu intensywnie wykorzystującego najnowsze instrukcje wektorowe
  sprawdź wersję Valgrind i listę wspieranych instrukcji.
- **Limit `ltrace`** — mniej aktywnie rozwijany projekt niż `strace`; dla programów silnie
  zoptymalizowanych/statycznie linkowanych bywa mniej niezawodny (może nie rozpoznać wszystkich
  wywołań bibliotecznych) — traktuj jako uzupełnienie `strace`, nie jedyne źródło prawdy.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`py-spy`** (skill `python-kod`) — profilowanie Pythona BEZ ograniczenia `perf_event_paranoid`
  (inny mechanizm, próbkowanie stosu przez `ptrace` na własnym potomku) — pierwszy wybór dla kodu
  Pythona zamiast prób z `perf`.
- **`clang`+sanitizery** (skill osobny) — szybsza alternatywa dla `valgrind memcheck`/`helgrind`,
  kosztem konieczności rekompilacji kodu z flagą `-fsanitize=...` — wybierz `valgrind`, gdy masz tylko
  gotową binarkę bez źródeł/możliwości rekompilacji.
- **`gdb`/`lldb`** (skill `debugery-natywne`) — naturalny KOLEJNY krok po zlokalizowaniu problemu
  przez `strace`/`valgrind`: zatrzymanie programu DOKŁADNIE w problematycznym miejscu do głębszej
  interaktywnej analizy.
- **`cargo-narzedzia-jakosci`** (`cargo-flamegraph`, `cargo-llvm-cov`) — te same ograniczenia
  `perf_event_paranoid` i te same alternatywy, w kontekście projektów Rust.
- **Weryfikacja wyniku bez GUI**: `strace -c` (bramka: nietypowo duża liczba wywołań konkretnego
  typu może wskazywać na pętlę/nieefektywność), `valgrind --leak-check=full` kod wyjścia i sekcja
  `LEAK SUMMARY` (bramka: `definitely lost: 0 bytes` = czysto), `ms_print`/`callgrind_annotate`
  (bramki liczbowe zamiast interaktywnego GUI kcachegrind, niedostępnego w piaskownicy bez ekranu).

**Łańcuch typowej diagnozy „program klienta działa wolno/dziwnie”**: `strace -c PROGRAM` (przepis
2 — czy nie ma nietypowo dużej liczby wywołań systemowych, np. tysięcy `read` po 1 bajcie zamiast
buforowanego odczytu) → jeśli podejrzenie dotyczy pamięci, `valgrind --leak-check=full` (przepis 6)
→ jeśli podejrzenie dotyczy wątków, `valgrind --tool=helgrind` (przepis 7) → jeśli trzeba wiedzieć
KTÓRA funkcja zjada czas CPU, `valgrind --tool=callgrind` + `callgrind_annotate` (przepis 9, jedyna
w pełni działająca ścieżka profilowania czasu na tym serwerze) → poprawka kodu → powtórzenie tego
samego zestawu narzędzi na poprawionej wersji jako potwierdzenie, że wskaźniki (liczba wywołań,
brak wycieków, brak wyścigów, rozkład instrukcji) faktycznie się poprawiły, nie tylko subiektywne
wrażenie „szybciej”.

**Dlaczego warto od razu sprawdzić `perf_event_paranoid`, zanim zaplanujesz zadanie wymagające
`perf`/`flamegraph`:** jeśli zadanie użytkownika explicite prosi o „wykres płomieniowy” albo
„profil `perf`”, a `perf_event_paranoid` wynosi 4 (potwierdzone na tym serwerze), **uczciwa
odpowiedź to od razu zaproponowanie `valgrind --tool=callgrind`** (przepis 9) jako w pełni
funkcjonalnego zamiennika, z jasnym zastrzeżeniem o większym spowolnieniu — zamiast najpierw próbować
`perf`, dostawać przewidywalny błąd, i dopiero potem szukać alternatywy. Ta wiedza z góry oszczędza
co najmniej jedną nieudaną próbę przy każdym takim zadaniu.

## 7. Licencja

Pełna lista opcji każdego narzędzia: `strace -h`, `ltrace --help`, `valgrind --help --tool=NAZWA`
(opcje specyficzne per narzędzie Valgrind), `perf --help` — wszystkie działają bez żadnych
ograniczeń uprawnień (tylko samo URUCHOMIENIE profilowania sprzętowego jest zablokowane).

`strace`: **LGPL-2.1+**. `ltrace`: **GNU GPLv2+**. `valgrind`: **GNU GPLv2+** (część komponentów na
licencjach BSD-podobnych). `perf`: **GNU GPLv2** (dystrybuowany jako część narzędzi jądra Linux).
`flamegraph` (crate Rust używany przez `cargo flamegraph`/samodzielne polecenie `flamegraph`):
**MIT/Apache-2.0** (dual). Wszystkie wolne, użycie komercyjne (diagnostyka kodu klienta) bez
ograniczeń. Brak modeli AI, brak zależności od danych objętych osobną licencją.
