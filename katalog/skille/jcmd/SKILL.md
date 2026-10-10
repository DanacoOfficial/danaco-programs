---
name: jcmd
description: "Wysyła polecenia diagnostyczne do działającej JVM przez Attach API: zrzut wątków, histogram i zrzut sterty, flagi i właściwości, pamięć natywna, nagrania Java Flight Recorder (start, zrzut, gotowe widoki), wymuszenie GC (jcmd z JDK 21.0.12.1 Temurin). Używaj zawsze jako głównego narzędzia diagnostyki działającej aplikacji Java — gdy pada „usługa Java wisi”, „zrzut sterty”, „profil CPU JVM”, „nagraj JFR”, „ile pamięci natywnej zjada JVM”, „wymuś GC”, „lista JVM”, także gdy użytkownik nie wymienia jcmd."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jcmd, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0740
  program: jcmd
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1+1"
---

# jcmd — polecenia diagnostyczne JVM

`jcmd <PID|klasa-główna> <polecenie> [opcje]` wykonuje polecenie wewnątrz JVM tego samego konta.
Zastępuje `jstack`, `jmap` i `jinfo` jednym narzędziem i daje rzeczy, których one nie mają:
nagrania JFR, pamięć natywną, wymuszenie GC. `jcmd -l` (albo samo `jcmd`) listuje JVM jak `jps -lm`.
Zamiast PID można podać pełną nazwę klasy głównej (`jcmd pl.danaco.Magazyn VM.uptime`) — polecenie
trafi do wszystkich JVM tej klasy.

Każda odpowiedź zaczyna się wierszem `<PID>:`. Lista poleceń danej JVM: `jcmd <PID> help`,
opis jednego: `jcmd <PID> help GC.heap_dump`.

## Najważniejsze polecenia

| Zadanie | Polecenie |
|---|---|
| zrzut wątków (jak `jstack -l`) | `Thread.print -l` |
| zrzut wątków do pliku JSON | `Thread.dump_to_file -format=json /ścieżka/w.json` |
| histogram sterty (jak `jmap -histo:live`) | `GC.class_histogram` |
| zrzut sterty | `GC.heap_dump -gz=1 /ścieżka/s.hprof.gz` |
| podsumowanie sterty | `GC.heap_info` |
| wymuszenie pełnego GC | `GC.run` |
| flagi z pochodzeniem wartości | `VM.flags -all` |
| zmiana flagi zarządzalnej | `VM.set_flag HeapDumpOnOutOfMemoryError true` |
| właściwości, wiersz poleceń, czas działania | `VM.system_properties`, `VM.command_line`, `VM.uptime` |
| pamięć natywna (wymaga `-XX:NativeMemoryTracking=summary` przy starcie) | `VM.native_memory summary` |
| metaspace i klasy | `VM.metaspace`, `VM.classloader_stats` |
| nagranie JFR | `JFR.start`, `JFR.check`, `JFR.dump`, `JFR.stop`, `JFR.view` |

## Przepisy

Przepisy uruchamiają aplikację testową `pl.danaco.Magazyn` (`assets/Magazyn.java`) przez
`scripts/jvm-testowa.sh` i kończą ją przez `trap … EXIT`.

Lista JVM i polecenie po nazwie klasy głównej — bez szukania PID:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
jcmd -l | grep "^$P "
jcmd pl.danaco.Magazyn VM.command_line | grep java_command
# oczekiwane: pl.danaco.Magazyn praca 60
# oczekiwane: java_command: pl.danaco.Magazyn praca 60
```

Profil CPU bez restartu: ciągłe nagranie JFR, gotowy widok najgorętszych metod prosto z działającej
JVM, zrzut nagrania do pliku i zatrzymanie. `JFR.start` bez `duration` nagrywa do `JFR.stop`
(limit 250 MB):

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
jcmd "$P" JFR.start name=profil
sleep 3
jcmd "$P" JFR.view hot-methods | head -8
jcmd "$P" JFR.dump name=profil filename="$PWD/profil.jfr"
jcmd "$P" JFR.stop name=profil
test -s profil.jfr && echo "nagranie zapisane"
# oczekiwane: pl.danaco.Magazyn.przelicz(long)
# oczekiwane: Stopped recording "profil"
# oczekiwane: nagranie zapisane
```

Pamięć natywna (poza stertą: wątki, kod JIT, metaspace, bufory) — gdy proces zajmuje w `top`
znacznie więcej niż `-Xmx`. Śledzenie trzeba włączyć flagą przy starcie:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60 -XX:NativeMemoryTracking=summary)
trap 'kill $P 2>/dev/null || true' EXIT
jcmd "$P" VM.native_memory summary | grep -E 'Total:|Java Heap'
# oczekiwane: Total: reserved=
# oczekiwane: Java Heap (reserved=65536KB
```

Zrzut sterty do istniejącego pliku **nie nadpisuje go i kończy się kodem 0** — sprawdzaj
komunikat albo usuwaj stary plik, inaczej analizujesz zrzut sprzed godziny:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
jcmd "$P" GC.heap_dump -gz=1 "$PWD/sterta.hprof.gz"
jcmd "$P" GC.heap_dump -gz=1 "$PWD/sterta.hprof.gz"; echo "kod=$?"
jcmd "$P" Nieznane.polecenie || echo "nieznane polecenie: kod=$?"
# oczekiwane: Heap dump file created
# oczekiwane: File exists
# oczekiwane: kod=0
# oczekiwane: nieznane polecenie: kod=1
```

## Pułapki

- **Ścieżki bezwzględne.** Względna ścieżka pliku liczy się od katalogu roboczego procesu JVM, nie
  od Twojego. Zrzuty i nagrania kieruj do `$TMPDIR` albo katalogu projektu, nigdy do `~`.
- **`GC.heap_dump` i `GC.class_histogram` wymuszają pełne GC** (pauza aplikacji); zrzut ma rozmiar
  zajętej sterty — używaj `-gz=1`. Zrzut zawiera dane klientów i hasła.
- **`-overwrite`** pozwala nadpisać plik zrzutu; bez niego istniejący plik zostaje, a kod wyjścia
  i tak jest 0.
- **Tylko JVM własnego konta**; `-XX:+DisableAttachMechanism` wyłącza jcmd. JVM bez perfdata
  (`-XX:-UsePerfData`) nie ma na liście `jcmd -l`, ale przyjmuje polecenia po PID.
- `VM.native_memory` bez flagi startowej odpowiada „Native memory tracking is not enabled”.
- Liczby w wynikach (`1,131 s`, `413,8 kB`) mają przecinek w polskim locale.

## Kiedy nie jcmd

- Ciągłe próbki GC co sekundę — `jstat`.
- Analiza gotowego pliku `.jfr` (podsumowania, eksport JSON, wiele widoków) — `jfr`.
- Okno z wykresami pamięci i wątków — `jconsole`.
- Debugowanie krok po kroku, punkty przerwania — `jdb`.
- Proces martwy, jest plik core — `jhsdb`.

## Pliki paczki

- `scripts/jvm-testowa.sh` — kompiluje i uruchamia w tle aplikację testową (`praca`, `wyciek`,
  `zakleszczenie`) z dodatkowymi opcjami JVM, wypisuje PID; użyj w przepisach i do ćwiczeń.
- `assets/Magazyn.java` — źródło aplikacji testowej; metoda `przelicz` to gorąca pętla widoczna w JFR.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jcmd` · danaco-id-0740 · plik `SKILL.md`
