---
name: jhsdb
description: "HotSpot Serviceability Agent z JDK 21: czyta stan JVM z zewnątrz przez ptrace albo z pliku core — stosy wątków z wykrywaniem zakleszczeń (jstack), sterta i histogram obiektów (jmap), flagi (jinfo), liczniki (jsnap), konsola clhsdb. Działa, gdy JVM wisi i nie odpowiada na jcmd ani jstack. Używaj, gdy pada „jhsdb”, „JVM nie odpowiada na jstack”, „zakleszczenie w zawieszonej Javie”, „analiza pliku core procesu Javy”, „ptrace failed … Operacja niedozwolona”, „stan JVM po awarii”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jhsdb, JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0747
  program: jhsdb
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jhsdb — agent serwisowy HotSpot

Zwykłe narzędzia (`jcmd`, `jstack`, `jmap`) proszą JVM o odpowiedź przez Attach API — zawieszona JVM
nie odpowie. jhsdb czyta pamięć procesu z zewnątrz (ptrace) albo z pliku core, bez współpracy JVM.
Kolejność wyboru: najpierw `jcmd PID Thread.print`, `jstack`, `jcmd PID GC.class_histogram`; jhsdb
dopiero, gdy nie odpowiadają albo proces już nie żyje (core).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jhsdb` → `kod/java/jdk-21/bin/jhsdb` (Temurin 21.0.12.1) |
| ptrace | `kernel.yama.ptrace_scope = 1`: jhsdb nie jest rodzicem JVM, więc `--pid` kończy się „ptrace(PTRACE_ATTACH, ..) failed … Operacja niedozwolona” (kod 1) |
| obejście bez sudo | JVM uruchomiona przez `prctl(PR_SET_PTRACER, PR_SET_PTRACER_ANY)` pozwala na ptrace temu samemu kontu — robi to `scripts/jvm-testowa.sh` |
| obejście dla obcej JVM | `sudo /danaco-nexus/danaco-programs/kod/java/jdk-21/bin/jhsdb …` (pełna ścieżka — sudo nie widzi PATH programów) |

**Na czas odczytu proces jest zatrzymany.** Na produkcji uprzedź właściciela usługi i zrób jeden odczyt,
nie pętlę. jhsdb musi pochodzić z tej samej wersji JDK co badana JVM.

## Przepisy

### Zakleszczenie wątków

```bash przepis
PID=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" zakleszczenie 60)
sleep 1
jhsdb jstack --pid "$PID" 2>&1 | grep -E 'Found one Java-level deadlock|which is held by'
kill "$PID"
# oczekiwane: Found one Java-level deadlock:
# oczekiwane: which is held by "kasjer"
# oczekiwane: which is held by "magazynier"
```

### Sterta, histogram i flagi

```bash przepis
PID=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" wyciek 60 -XX:+UseG1GC)
sleep 2
jhsdb jmap --heap --pid "$PID" 2>&1 | grep -E 'Garbage-First|MaxHeapSize'
jhsdb jmap --histo --pid "$PID" 2>&1 | grep -m1 'Magazyn\$Zamowienie'
printf 'flags MaxHeapSize\nquit\n' | jhsdb clhsdb --pid "$PID" 2>&1 | grep 'MaxHeapSize ='
kill "$PID"
# oczekiwane: Garbage-First (G1) GC
# oczekiwane: MaxHeapSize              = 67108864 (64.0MB)
# oczekiwane: pl.danaco.Magazyn$Zamowienie
# oczekiwane: MaxHeapSize = 67108864 command line
```

Rosnąca liczba obiektów jednej klasy w kolejnych histogramach to obraz wycieku. `clhsdb` przyjmuje polecenia
ze stdin (`flags`, `universe`, `threads`, `inspect ADRES`), zawsze z `quit` na końcu.

### Zwykła JVM: odmowa ptrace

```bash przepis
mkdir -p src && cp "$SKILL_DIR/assets/Magazyn.java" src/ && javac -d klasy src/Magazyn.java
java -Xmx64m -cp klasy pl.danaco.Magazyn praca 30 > app.log 2>&1 &
PID=$!; sleep 2
jhsdb jstack --pid "$PID" > jhsdb.log 2>&1 || echo "kod $?"
grep -m1 -o 'ptrace(PTRACE_ATTACH, ..) failed' jhsdb.log
kill "$PID"
# oczekiwane: kod 1
# oczekiwane: ptrace(PTRACE_ATTACH, ..) failed
```

Dla JVM, której nie uruchomiłeś z zezwoleniem: `sudo` z pełną ścieżką albo zrzut core i analiza offline.

### Zrzut core i analiza offline

```bash przepis-bez-uruchomienia
# powód: gcore obcego procesu wymaga sudo, a plik core zawiera całą pamięć procesu (także dane klientów)
sudo "$(command -v gcore)" -o "$TMPDIR/jvm" "$PID"            # zapisuje jvm.<PID>, proces działa dalej
sudo chown "$USER" "$TMPDIR/jvm.$PID"
du -h "$TMPDIR/jvm.$PID"                                      # plik rzadki: ls pokazuje rozmiar sterty maksymalnej
jhsdb jstack --core "$TMPDIR/jvm.$PID" --exe /danaco-nexus/danaco-programs/kod/java/jdk-21/bin/java
```

`--exe` musi wskazywać tę samą binarkę `java`, która utworzyła zrzut. Jądro kieruje automatyczne zrzuty do
apport, więc nie licz na to, że core „sam się zapisze”. Po analizie usuń plik core (`rm`), nigdy nie
dołączaj go do zgłoszeń.

## Polecenia

| Polecenie | Do czego |
|---|---|
| `jstack --pid P` / `--core C --exe JAVA` | stosy wątków, wykrywanie zakleszczeń; `--locks`, `--mixed` (ramki natywne) |
| `jmap --heap`, `--histo`, `--binaryheap --dumpfile F` | konfiguracja i zajętość sterty, histogram klas, zrzut sterty |
| `jinfo --flags`, `--sysprops` | flagi JVM i właściwości systemowe |
| `jsnap` | liczniki wydajności (perf data) |
| `clhsdb` | konsola poleceń agenta (stdin) |

## Pułapki

- **ptrace_scope = 1** — bez zezwolenia albo sudo zawsze „Operacja niedozwolona”.
- **Zatrzymanie procesu** na czas odczytu — nie uruchamiaj w pętli na produkcji.
- **Inna wersja JDK** — JVM z OpenJDK 25 (`/usr/bin/java`) badaj jhsdb z tego samego JDK.
- **Plik core** to cała pamięć procesu (hasła, dane) — tylko w `$TMPDIR`, usuń po analizie.

## Kiedy nie jhsdb

- JVM odpowiada — `jcmd`, `jstack`, `jmap`, `jstat` (bez zatrzymania procesu i bez ptrace);
- nagrywanie zachowania w czasie — `jfr` (`jcmd PID JFR.start`);
- warstwa natywna (JNI, awarie `hs_err_pid`) — `gdb`.

## Pliki paczki

- `scripts/jvm-testowa.sh` — `TRYB [SEKUNDY] [OPCJE_JVM]`: kompiluje `assets/Magazyn.java`, uruchamia JVM
  z `-Xmx64m` i zezwoleniem na ptrace dla tego konta, wypisuje PID; tryby `praca`, `wyciek`, `zakleszczenie`.
- `assets/Magazyn.java` — aplikacja ćwiczeniowa z trzema trybami awarii; sięgnij po nią przy próbach
  narzędzi diagnostycznych JVM.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jhsdb` · danaco-id-0747 · plik `SKILL.md`
