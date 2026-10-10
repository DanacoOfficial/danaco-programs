---
name: asprof
description: "async-profiler 4.5 (asprof) profiluje działającą JVM bez restartu i bez przebudowy: CPU (itimer, cpu), zegar ścienny (wall), alokacje obiektów (alloc), rywalizację o blokady (lock), pamięć natywną (nativemem); wynik jako tekst z rankingiem, wykres płomieniowy HTML, foldowane stosy albo JFR. Używaj zawsze, gdy pada „dlaczego aplikacja Java/Kotlin jest wolna”, „co zjada CPU w JVM”, „kto tyle alokuje”, „wątki czekają na synchronized”, „profil produkcyjnego procesu Javy”, „wykres płomieniowy JVM”. Natywne programy to valgrind lub heaptrack, Python py-spy i memray, Node 0x."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0630
  program: asprof
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.5"
---

# asprof

Profiler próbkujący dla HotSpot JVM. Dołącza się do działającego procesu przez mechanizm Dynamic
Attach JVM (gniazdo Unix, jak `jcmd`), więc nie wymaga `ptrace` ani restartu aplikacji, i widzi
zarówno ramki Javy, jak i natywne.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `asprof` → nakładka ustawia `JAVA_HOME=/danaco-nexus/danaco-programs/kod/java/jdk-21` (zmiana: `DANACO_JAVA_HOME`) → `kod/async-profiler/program/bin/asprof` |
| wersja | `Async-profiler 4.5 built on Jul 13 2026` |
| jądro | `perf_event_paranoid=4`, `ptrace_scope=1` — `-e itimer`, `-e cpu`, `alloc`, `lock` mimo to działają |
| konwerter | `kod/async-profiler/program/bin/jfrconv` (bez nakładki, wymaga `JAVA_HOME`) — JFR na HTML |
| czas | profil zbiera się przez `-d` sekund; zapis wyniku ułamek sekundy |

Kiedy co innego: zrzut wątków bez profilu — `jstack` albo `jcmd PID Thread.print`; nagranie JFR
wbudowane w JVM — `jcmd PID JFR.start`, `jfr`; program natywny — `valgrind --tool=callgrind`,
`heaptrack`; Python — `py-spy`, `memray`; Node.js — `0x`.

## Zasady pracy

1. Podawaj PID procesu `java` (`pgrep -f NazwaKlasy`, `jps -l`), nie powłoki ani skryptu startowego —
   inaczej `Could not start attach mechanism: No such file or directory`, kod 1.
2. Proces musi żyć dłużej niż `-d`; gdy skończy się wcześniej, `asprof` wypisze `Process exited`
   i zapisze to, co zdążył zebrać.
3. Na tym serwerze zaczynaj od `-e itimer` (nie zależy od liczników sprzętowych); `-e cpu` również
   działa. `-e wall` pokazuje też wątki śpiące i czekające — do opóźnień, nie do obciążenia CPU.
4. Rozszerzenie pliku `-f` wybiera format: `.txt` ranking, `.html` wykres płomieniowy, `.jfr` Java
   Flight Recorder, `.collapsed` foldowane stosy; `-o` wymusza format niezależnie od nazwy.
5. Dołączasz się tylko do JVM własnego konta; proces innego konta wymaga uruchomienia `asprof` jako
   ten użytkownik i zgodnego JDK.
6. Na produkcji profiluj krótko (`-d 30`) i zapisuj wynik do pliku; narzut `itimer` przy domyślnym
   interwale 10 ms jest niewielki.

## Przepisy

Przepisy uruchamiają program próbny `assets/Obciazenie.java` (`cpu`, `alloc` albo `lock` przez
zadaną liczbę sekund) w tle i profilują go po 2 s, gdy JVM jest gotowa do dołączenia.

### Profil CPU z rankingiem metod

```bash przepis
# limit: 120
javac -d . "$SKILL_DIR/assets/Obciazenie.java"
java -XX:ActiveProcessorCount=2 -cp . Obciazenie cpu 8 > /dev/null & P=$!
sleep 2
asprof -d 3 -e itimer -f "$PWD/cpu.txt" "$P"
grep -A2 'top$' cpu.txt | tail -1
wait
# oczekiwane: Obciazenie.liczPierwsze
```

Wiersz `--- N ns (x%), M samples` otwiera każdy stos; tabela `top` na końcu to ranking metod własnych.

### Wykres płomieniowy HTML i foldowane stosy

```bash przepis
# limit: 120
javac -d . "$SKILL_DIR/assets/Obciazenie.java"
java -XX:ActiveProcessorCount=2 -cp . Obciazenie cpu 8 > /dev/null & P=$!
sleep 2
asprof -d 2 -e cpu -f "$PWD/profil.html" "$P"
asprof -d 1 -e itimer -o collapsed -f "$PWD/stosy.collapsed" "$P"
grep -c liczPierwsze profil.html
grep -o 'Obciazenie.main;Obciazenie.liczPierwsze' stosy.collapsed | head -1
wait
# oczekiwane: 1
# oczekiwane: Obciazenie.main;Obciazenie.liczPierwsze
```

Plik HTML (ok. 15 kB) jest samodzielny i otwiera się w przeglądarce bez sieci. Foldowane stosy
(`stos;stos liczba`) przyjmują inne narzędzia do wykresów.

### Alokacje obiektów

```bash przepis
# limit: 120
javac -d . "$SKILL_DIR/assets/Obciazenie.java"
java -XX:ActiveProcessorCount=2 -cp . Obciazenie alloc 8 > /dev/null & P=$!
sleep 2
asprof -d 3 -e alloc -f "$PWD/alloc.txt" "$P"
grep -A2 'top$' alloc.txt | tail -1
wait
# oczekiwane: byte[]
```

Profil alokacji pokazuje typy i stosy, które alokują najwięcej bajtów (próbkowanie przez TLAB; próg
`--alloc 512k`). `--live` zostawia tylko obiekty nadal żywe — do szukania przyczyny rosnącej sterty.

### Rywalizacja o blokadę

```bash przepis
# limit: 120
javac -d . "$SKILL_DIR/assets/Obciazenie.java"
java -XX:ActiveProcessorCount=2 -cp . Obciazenie lock 8 > /dev/null & P=$!
sleep 2
asprof -d 3 -e lock -f "$PWD/lock.txt" "$P"
grep -A2 'top$' lock.txt | tail -1
grep -m1 -o 'Obciazenie.inkrementuj' lock.txt
wait
# oczekiwane: java.lang.Object
# oczekiwane: Obciazenie.inkrementuj
```

Ranking `top` podaje klasę monitora (`synchronized (BLOKADA)` na `Object`), a stosy — metodę, która
na niego czeka. Suma czasu oczekiwania wielu wątków może przekroczyć `-d`.

### Sesja start/stop i JFR

```bash przepis
# limit: 120
javac -d . "$SKILL_DIR/assets/Obciazenie.java"
java -XX:ActiveProcessorCount=2 -cp . Obciazenie cpu 8 > /dev/null & P=$!
sleep 2
asprof start -e itimer -f "$PWD/nagranie.jfr" "$P"
sleep 2
asprof stop "$P" > /dev/null
jfr summary nagranie.jfr | grep -o 'jdk.ExecutionSample'
wait
# oczekiwane: jdk.ExecutionSample
```

`start` i `stop` obejmują dowolny fragment pracy (np. czas trwania żądania testowego). Format JFR
wskaż przy `start` (JFR zapisuje się w trakcie); tekst i HTML możesz podać dopiero przy
`stop -f`. JFR na wykres:
`JAVA_HOME=/danaco-nexus/danaco-programs/kod/java/jdk-21 /danaco-nexus/danaco-programs/kod/async-profiler/program/bin/jfrconv nagranie.jfr wykres.html`.

## Opcje warte znajomości

| Opcja | Znaczenie |
|---|---|
| `-e itimer\|cpu\|wall\|alloc\|lock\|nativemem` | zdarzenie; `--all` włącza cpu, wall, alloc, live, nativemem i lock naraz |
| `-d s`, `-i ns` | czas trwania i interwał próbkowania |
| `-t` | osobne stosy dla każdego wątku |
| `-I wzorzec`, `-X wzorzec` | tylko stosy zawierające wzorzec albo bez nich |
| `-s`, `--dot` | krótkie nazwy klas, nazwy z kropkami |
| `--begin metoda`, `--end metoda` | profil tylko między wejściem w wskazane metody |
| `--title`, `--minwidth`, `--reverse` | wygląd wykresu płomieniowego |
| `list PID` | zdarzenia obsługiwane przez daną JVM |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Could not start attach mechanism` | PID nie jest procesem JVM | `pgrep -f Klasa`, `jps -l` |
| `Process exited` przed końcem | JVM zakończyła się w trakcie `-d` | krótsze `-d` albo dłuższe obciążenie |
| `Process N not found` | proces już nie istnieje albo jest innego konta | sprawdź `ps -o user,pid` |
| profil prawie pusty | aplikacja czekała (I/O, blokady) | `-e wall` albo `-e lock` |
| wykres pełen ramek `Interpreter` | profil tuż po starcie, przed JIT | profiluj po rozgrzaniu aplikacji |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/Obciazenie.java` | gdy potrzebujesz JVM z przewidywalnym obciążeniem CPU, alokacjami albo rywalizacją o blokadę do sprawdzenia profilera |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `asprof` · danaco-id-0630 · plik `SKILL.md`
