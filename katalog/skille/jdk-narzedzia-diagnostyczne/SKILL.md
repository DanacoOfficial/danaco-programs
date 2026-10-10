---
name: jdk-narzedzia-diagnostyczne
description: "Rzadziej używane narzędzia JDK 21: jdeprscan (audyt użycia API przestarzałego i przeznaczonego do usunięcia przed migracją Javy, także w cudzych JAR-ach), jhsdb (agent serwisowy: stos, sterta i zakleszczenia z żywej JVM przez sudo albo z pliku core), jstatd i rmiregistry (zdalne statystyki JVM), jmod i jimage (moduły JPMS, obraz modułów, okrojony runtime przez jlink), serialver (serialVersionUID). Sięgaj przy „czy ta biblioteka zadziała na nowszej Javie”, „JVM wisi i jstack nie pomaga”, „analiza zrzutu core procesu Javy”, „zbuduj moduł / mały runtime”, „zgodność serializacji klasy”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# jdk-narzedzia-diagnostyczne — jdeprscan, jhsdb, jstatd, jmod, jimage, serialver

## 1. Miejsce w zestawie JDK

Codzienne narzędzia (`java`, `javac`, `jar`, `jcmd`, `jstack`, `jmap`, `jstat`, `jfr`, `jlink`,
`jdeps`) opisuje skill `jdk-21`. Ten skill obejmuje narzędzia do zadań wyjątkowych. Wszystkie
pochodzą z `/danaco-nexus/danaco-programs/kod/java/jdk-21` (Temurin 21.0.12.1), są w PATH.

| Pytanie | Narzędzie | Typowy czas |
|---|---|---|
| Czy kod lub biblioteka używa API, które zniknie w nowszej Javie? | `jdeprscan` | ~1 s na JAR |
| JVM nie odpowiada na `jcmd`/`jstack`, potrzebny stan „siłą” albo z pliku core | `jhsdb` | sekundy |
| Statystyki GC wielu JVM z jednego miejsca, przez sieć | `jstatd` + `jstat`/`jps` | stałe |
| Własny moduł z bibliotekami natywnymi do `jlink`, zawartość obrazu JDK | `jmod`, `jimage` | sekundy |
| Stały `serialVersionUID` klasy zapisywanej na dysk/w sieci | `serialver` | ułamek s |

`jrunscript` usunięto z katalogu — JDK 21 nie ma silnika JavaScript (Nashorn zniknął w JDK 15);
do skryptów: `jshell`, `java Plik.java`, `kotlin x.main.kts`.

## 2. jdeprscan — audyt przed migracją Javy

### Jak myśleć o wyniku

- `forRemoval=true` — API zostanie usunięte; kod przestanie się **uruchamiać** (`NoSuchMethodError`)
  na wersji, w której je usunięto. To jest blokada migracji.
- Samo „deprecated” — ostrzeżenie; zwykle działa jeszcze latami, ale warto zaplanować wymianę.
- jdeprscan widzi tylko **użycie API JDK** w skompilowanych klasach. Nie widzi refleksji
  (`Class.forName("…")`), nie zgłasza własnych adnotacji `@Deprecated` klasy.
- Uzupełnienie: `jdeps --jdk-internals app.jar` wykrywa użycie wewnętrznych API JDK (`sun.misc.*`),
  które po migracji blokuje silna enkapsulacja modułów — to drugi, równie częsty powód porażki.

### Przepis: biblioteka zależna, bez źródeł

Sprawdzone 01.10.2026 na `commons-lang-2.6.jar` (z pakietu ZAP na serwerze):

```bash
JAR=/danaco-nexus/danaco-programs/bezpieczenstwo/zap/program/lib/commons-lang-2.6.jar
jdeprscan --for-removal "$JAR" 2>/dev/null | head      # 28 zgłoszeń, 1,1 s
jdeprscan "$JAR" 2>/dev/null | grep -c 'uses deprecated'   # 32 łącznie
jdeprscan "$JAR" 2>/dev/null | sed -E 's/.*uses deprecated (method|class|field) ([^ ]+).*/\2/; s/::.*//' \
  | sort | uniq -c | sort -rn | head                     # 7 × java/lang/Integer, 4 × Long, Float, Double…
jdeps --print-module-deps "$JAR"                         # java.base,java.sql — moduły potrzebne do jlink
```

Przykładowe zgłoszenie: `class org/apache/commons/lang/mutable/MutableInt uses deprecated method
java/lang/Integer::<init>(I)V (forRemoval=true)`. Interpretacja dla klienta: biblioteka używa
konstruktorów `new Integer(…)` przeznaczonych do usunięcia; zastąpić ją `commons-lang3` (aktualna
seria) zamiast łatać.

Decyzje:

- Skanuj **wszystkie JAR-y z classpath aplikacji**, nie tylko własny kod — zależności to
  najczęstsza blokada migracji. Grupuj wynik po bibliotece i decyduj: aktualizacja wersji,
  zamiana biblioteki, poprawka własnego kodu.
- `--release N` porównuje z listą przestarzałych API wersji N (8–21) — ustaw **docelową** wersję
  migracji, nie bieżącą. `jdeprscan --list --for-removal --release 21` wypisuje 103 pozycje.
- Ostrzeżenia `warning: unknown enum constant …` na stderr dotyczą adnotacji z brakujących
  bibliotek (np. `javax.jws`) — nie wpływają na wynik; odfiltruj `2>/dev/null` albo dodaj
  `--class-path`.
- Kod wyjścia jest 0 także przy zgłoszeniach — bramka w skrypcie musi liczyć linie
  (`grep -c 'forRemoval=true'`).

## 3. jhsdb — gdy zwykłe narzędzia nie wystarczają

`jhsdb` (HotSpot Serviceability Agent) czyta pamięć JVM z zewnątrz przez `ptrace` albo z pliku
core. Nie potrzebuje współpracy JVM, więc działa, gdy proces wisi, ma zablokowany safepoint albo
nie odpowiada na Attach API.

**Kolejność wyboru:** `jcmd PID Thread.print` / `jstack` / `jcmd PID GC.class_histogram` (skill
`jdk-21`, działają bez sudo, sprawdzone 01.10.2026) → dopiero gdy nie odpowiadają: `jhsdb`.

### Uprawnienia na danaco-nexus

`kernel.yama.ptrace_scope = 1` — zwykłe konto może śledzić tylko własnych potomków, a `jhsdb`
nim nie jest:

```bash
jhsdb jstack --pid $PID
# ERROR: ptrace(PTRACE_ATTACH, ..) failed for PID: Operacja niedozwolona   (kod 1)
sudo /danaco-nexus/danaco-programs/kod/java/jdk-21/bin/jhsdb jstack --pid $PID      # Debugger attached successfully.
sudo /danaco-nexus/danaco-programs/kod/java/jdk-21/bin/jhsdb jmap --heap --pid $PID  # G1, MaxHeapSize, zajętość
```

Pełna ścieżka przy `sudo` jest konieczna (sudo nie widzi PATH katalogu programów). **Na czas
odczytu proces jest zatrzymany** — na produkcji uprzedź właściciela usługi, rób jeden odczyt, nie
pętlę. `jhsdb` musi pochodzić z tej samej wersji JDK co badana JVM.

### Przepis: zrzut core i analiza offline

Gdy proces trzeba zrestartować natychmiast, a przyczynę zbadać później (sprawdzone 01.10.2026):

```bash
sudo $(command -v gcore) -o "$TMPDIR/jvm" $PID        # zapisuje jvm.<PID>, proces działa dalej
sudo chown "$USER" "$TMPDIR/jvm.$PID"
du -h "$TMPDIR/jvm.$PID"                              # plik rzadki: ls pokazał 36 GB, na dysku 189 MB
jhsdb jstack --core "$TMPDIR/jvm.$PID" --exe /danaco-nexus/danaco-programs/kod/java/jdk-21/bin/java
```

Wynik zawiera stosy wątków Javy (`- Dlugi.main(java.lang.String[]) @bci=36, line=1`), bez sudo.
Pozorny rozmiar pliku core odpowiada zarezerwowanej stercie (`MaxHeapSize` 30 GB), nie zużyciu —
zawsze sprawdzaj `du`, nie `ls`. Core zawiera całą pamięć procesu, także hasła i dane klientów:
trzymaj go w `$TMPDIR`, po analizie usuń (`rm`), nigdy nie dołączaj do zgłoszeń.

Jądro serwera kieruje automatyczne zrzuty do apport (`core_pattern = |/usr/share/apport/…`), więc
na „sam się zapisze” nie licz — używaj `gcore`.

## 4. jstatd — zdalne statystyki JVM

```bash
jstatd -p 11001 -J-Djava.rmi.server.hostname=127.0.0.1 &      # „jstatd started (bound to //:11001/JStatRemoteHost)”
jps -l 127.0.0.1:11001                                          # lista JVM konta
jstat -gcutil $PID@127.0.0.1:11001 1000 5                       # 5 próbek co 1 s
```

Sprawdzone 01.10.2026: działa, także odczyt `jstat` przez RMI. Hostname musi być jawny, bo nazwa
serwera rozwiązuje się na `127.0.1.1` (`getent hosts danaco-nexus`). Port tylko z zakresu
przydzielonego zadaniu, nasłuch tylko lokalnie. jstatd nie ma uwierzytelniania — nie wystawiaj go
poza `127.0.0.1`; do zdalnego monitoringu produkcji lepszy jest JFR (`jcmd PID JFR.start`, skill
`jdk-21`). Po pracy zatrzymaj demon (`kill` po PID z `ss -ltnp`).

`rmiregistry PORT` to sam rejestr RMI — potrzebny tylko przy własnych usługach RMI (dziś rzadkość;
nowy kod: HTTP/gRPC). Sprawdzenie działania: połączenie na port, nie samo `ps`.

## 5. jmod, jimage i okrojony runtime

### Kiedy jmod jest potrzebny

`jlink` przyjmuje katalog z modułem albo modularny JAR — **jmod nie jest wymagany** (sprawdzone:
`jlink --module-path mod/ …` działa). Format `.jmod` ma sens, gdy moduł niesie biblioteki natywne
(`--libs`), polecenia (`--cmds`) albo pliki konfiguracji (`--config`), które `jlink` ma
rozmieścić w runtime.

### Przepis: moduł → runtime 40 MB (sprawdzone 01.10.2026)

```bash
mkdir -p src/pl/danaco/raport
echo 'module pl.danaco.raport { exports pl.danaco.raport; }' > src/module-info.java
cat > src/pl/danaco/raport/Main.java <<'EOF'
package pl.danaco.raport;
public class Main { public static void main(String[] a) { System.out.println("raport OK"); } }
EOF
javac -d mod src/module-info.java src/pl/danaco/raport/Main.java
jmod create --class-path mod --main-class pl.danaco.raport.Main raport.jmod
jmod describe raport.jmod          # exports, requires java.base mandated, main-class
jlink --module-path raport.jmod --add-modules pl.danaco.raport --launcher raport=pl.danaco.raport \
  --strip-debug --no-header-files --no-man-pages --compress zip-6 --output rt
rt/bin/raport                      # raport OK
du -sh rt                          # 40 MB (bez kompresji 53 MB); pełny JDK — kilkaset MB
rt/bin/java --list-modules         # java.base, pl.danaco.raport
```

Błędy po drodze, które `jmod create` zgłasza: klasa w pakiecie domyślnym (`… in the unnamed
package`) i brak `module-info.class` (`module-info.class not found`). Moduły aplikacji z
zależnościami niemodularnymi: najpierw `jdeps --print-module-deps app.jar` (np.
`java.base,java.sql`), potem `jlink --add-modules` z tą listą, aplikacja na classpath.

`jimage list|info|verify|extract …/jdk-21/lib/modules` — przegląd obrazu modułów JDK; `verify`
bez komunikatu to szybki test, czy instalacja JDK nie jest uszkodzona.

## 6. serialver — zgodność serializacji

```bash
javac -d kl Model.java              # package pl.danaco; class Model implements Serializable
serialver -classpath kl pl.danaco.Model
# pl.danaco.Model:    private static final long serialVersionUID = 3080241347365324644L;
```

Bez jawnego pola JVM wylicza identyfikator z pól i metod — dodanie metody pomocniczej zmienia go
i stare dane przestają się wczytywać (`InvalidClassException: local class incompatible`). Gdy
klasa ma już dane zapisane produkcyjnie: wpisz wartość wyliczoną przez `serialver` dla **starej**
wersji klasy, wtedy zmiany zgodne (nowe pole) nie zepsują odczytu. Nowy kod: zamiast serializacji
Javy — JSON/Protobuf (skill `buf`).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ptrace(PTRACE_ATTACH, ..) failed … Operacja niedozwolona` | `ptrace_scope=1`, jhsdb nie jest rodzicem | `sudo` z pełną ścieżką albo `gcore` + `--core` |
| `sudo: jhsdb: command not found` | sudo ma własny PATH | `/danaco-nexus/danaco-programs/kod/java/jdk-21/bin/jhsdb` |
| `Can't attach to the core file` | zła ścieżka core albo `--exe` z innego JDK | ścieżka bezwzględna, ten sam `java` |
| plik core „36 GB” | plik rzadki, zarezerwowana sterta | `du -h`; usuń po analizie |
| `ConnectException … 127.0.1.1` przy jstatd | nazwa hosta → 127.0.1.1 | `-J-Djava.rmi.server.hostname=127.0.0.1` |
| jdeprscan pusty, a aplikacja pada na nowej Javie | refleksja albo API wewnętrzne | `jdeps --jdk-internals`, testy na docelowej JVM |
| `jmod: … in the unnamed package` / `module-info.class not found` | to nie jest moduł JPMS | pakiet nazwany + `module-info.java` |
| `InvalidClassException: local class incompatible` | zmieniony `serialVersionUID` | jawne pole z wartością starej klasy |

## 8. Weryfikacja i sprzątanie

- jdeprscan: liczba `forRemoval=true` = 0 dla wersji docelowej albo lista z decyzją dla każdej
  biblioteki.
- jhsdb/core: stos zawiera ramki Javy (nazwy klas aplikacji), nie tylko ramki natywne.
- runtime z jlink: `rt/bin/java --list-modules` i uruchomienie aplikacji na danych testowych.
- Sprzątanie: demony `jstatd`/`rmiregistry` zatrzymane, pliki core i katalogi `rt` usunięte przez
  `rm` (kosz).

## 9. Łączenie z innymi programami

- `jdk-21` — `jcmd`, `jstack`, `jmap`, JFR, `jlink`, `jdeps`, `jpackage` (instalator z runtime z sekcji 5).
- `debugery-natywne` — `gdb`/`gcore` dla warstwy natywnej JVM (JNI, awarie `hs_err_pid`).
- `analiza-statyczna-java-kotlin` — SpotBugs/PMD po jdeprscan, gdy migracja obejmuje też porządki w kodzie.
- `kotlinc` — kod Kotlina skanuje się jdeprscan tak samo (to bajtkod JVM).

