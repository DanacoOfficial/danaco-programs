---
name: java
description: "Uruchamia programy JVM z JDK 21 (Eclipse Temurin 21.0.12.1): klasy, pliki JAR (-jar), aplikacje modułowe (-p, -m), pojedynczy plik .java bez kompilacji i skrypty z wierszem #!. Używaj zawsze, gdy trzeba uruchomić program w Javie albo narzędzie dostarczone jako JAR, sprawdzić wersję JDK i moduły, ustawić stertę -Xmx, wymusić polski albo angielski format liczb, zakończyć JVM przy braku pamięci; także gdy pada „uruchom jar”, „odpal klasę”, „skrypt w Javie”, „OutOfMemoryError”, „która Java jest na serwerze”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/java, nakładka ustawia JAVA_HOME na JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0736
  program: java
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# java — uruchamianie programów JVM (JDK 21)

`java` z katalogu programów to nakładka `/danaco-nexus/danaco-programs/bin/java`, która ustawia
`JAVA_HOME=/danaco-nexus/danaco-programs/kod/java/jdk-21` i uruchamia Temurin 21.0.12.1+1 (LTS).
Pełny JDK (346 MB) leży w `kod/java/jdk-21`, opis źródła w `kod/java/WERSJA`. Na serwerze jest też
`/usr/bin/java` — to OpenJDK 25 bez `javac`, spoza katalogu; w PATH wygrywa nakładka, ale skrypty
wołające `/usr/bin/java` albo nadpisujące PATH trafią na inną wersję.

## Kiedy który sposób uruchomienia

| Zadanie | Polecenie |
|---|---|
| pojedynczy plik źródłowy bez kompilacji (tylko JDK, jeden plik) | `java -Xmx256m Plik.java argumenty` |
| skrypt z wierszem `#!` (plik bez końcówki `.java`) | `#!/danaco-nexus/danaco-programs/bin/java --source 21 -Xmx64m` |
| skompilowane klasy | `java -Xmx256m -cp klasy:lib/* pl.danaco.Main` |
| wykonywalny JAR (`Main-Class` w manifeście) | `java -Xmx512m -jar aplikacja.jar` |
| aplikacja modułowa | `java -Xmx256m -p mods -m pl.danaco.app/pl.danaco.app.Main` |
| wersja, moduły, ustawienia JVM | `java -version`, `java --list-modules`, `java -XshowSettings:vm -version` |

Program wielu plików kompiluje się `javac`, pakuje `jar`, a projekt z zależnościami buduje `gradle`
albo `mvn` — `java` tylko uruchamia.

## Pamięć: zawsze `-Xmx`

Bez `-Xmx` JVM przyjmuje stertę maksymalną 25% RAM serwera: `MaxHeapSize = 32178700288` (30 GB,
`{ergonomic}`). Proces z wyciekiem zajmie wtedy pamięć innych usług, zanim dostanie
`OutOfMemoryError`. Dlatego każde uruchomienie dostaje `-Xmx` dobrane do zadania (narzędzie CLI:
64–512 MB). Dla procesów w tle dodaj `-XX:+ExitOnOutOfMemoryError` — JVM kończy się kodem 3 zamiast
działać dalej w stanie niespójnym. Zrzut sterty przy awarii: `-XX:+HeapDumpOnOutOfMemoryError
-XX:HeapDumpPath=$TMPDIR/zrzut.hprof` (plik jest wielkości sterty i zawiera dane aplikacji — nigdy do `~`).

Gdy nie kontrolujesz wiersza poleceń (skrypt startowy cudzej aplikacji), ustaw
`JDK_JAVA_OPTIONS=-Xmx512m` — launcher `java` wypisze wtedy na stderr
`NOTE: Picked up JDK_JAVA_OPTIONS: -Xmx512m`.

## Przepisy

Pojedynczy plik źródłowy z argumentami i polskimi znakami. Format liczb zależy od locale JVM (z
`LANG`), więc wyjście do dalszego parsowania uruchamiaj z jawnym `-Duser.language`:

```bash przepis
cat > Witaj.java <<'EOF'
public class Witaj {
    public static void main(String[] a) {
        String kto = a.length > 0 ? a[0] : "świecie";
        System.out.println("Zażółć gęślą jaźń, " + kto + "!");
        System.out.printf("kwota: %.2f%n", 1234.5);
    }
}
EOF
java -Xmx64m -Duser.language=pl -Duser.country=PL Witaj.java Ala
java -Xmx64m -Duser.language=en -Duser.country=US Witaj.java
# oczekiwane: Zażółć gęślą jaźń, Ala!
# oczekiwane: kwota: 1234,50
# oczekiwane: kwota: 1234.50
```

Domyślna sterta bez `-Xmx`, sterta ograniczona i zakończenie JVM kodem 3 przy braku pamięci
(tak ustawiaj usługi i zadania w tle):

```bash przepis
cat > Pamiec.java <<'EOF'
import java.util.*;
class Pamiec { public static void main(String[] a) { List<byte[]> l = new ArrayList<>(); while (true) l.add(new byte[1 << 20]); } }
EOF
java -XX:+PrintFlagsFinal -version | grep -w MaxHeapSize
java -Xmx32m -XshowSettings:vm -version 2>&1 | grep 'Max. Heap'
java -Xmx32m -XX:+ExitOnOutOfMemoryError Pamiec.java && kod=0 || kod=$?
echo "kod wyjścia: $kod"
# oczekiwane: {ergonomic}
# oczekiwane: Max. Heap Size: 32.00M
# oczekiwane: Terminating due to java.lang.OutOfMemoryError: Java heap space
# oczekiwane: kod wyjścia: 3
```

Aplikacja modułowa: ścieżka modułów `-p`, moduł i klasa główna `-m`, opis modułu
`--describe-module` (sprawdzenie, czego moduł wymaga, zanim zbudujesz runtime):

```bash przepis
mkdir -p src/pl.danaco.powitanie/pl/danaco/powitanie
echo 'module pl.danaco.powitanie { requires java.sql; }' > src/pl.danaco.powitanie/module-info.java
cat > src/pl.danaco.powitanie/pl/danaco/powitanie/Main.java <<'EOF'
package pl.danaco.powitanie;
public class Main { public static void main(String[] a) {
    System.out.println("moduł " + Main.class.getModule().getName()); } }
EOF
javac -d mods --module-source-path src -m pl.danaco.powitanie
java -Xmx64m -p mods -m pl.danaco.powitanie/pl.danaco.powitanie.Main
java -Xmx64m -p mods --describe-module pl.danaco.powitanie
# oczekiwane: moduł pl.danaco.powitanie
# oczekiwane: requires java.sql
```

Skrypt w Javie z wierszem `#!`: plik bez końcówki `.java`, opcje w jednym wierszu (launcher sam
dzieli argument zaczynający się od `--source`), kod wyjścia z `System.exit`:

```bash przepis
printf '#!/danaco-nexus/danaco-programs/bin/java --source 21 -Xmx64m\n' > suma
cat >> suma <<'EOF'
class Suma { public static void main(String[] a) {
    long s = 0; for (String x : a) s += Long.parseLong(x);
    System.out.println("suma: " + s); System.exit(s > 100 ? 1 : 0); } }
EOF
chmod +x suma && ./suma 40 2
./suma 99 2 || echo "kod wyjścia: $?"
# oczekiwane: suma: 42
# oczekiwane: kod wyjścia: 1
```

## Pułapki

- **`/usr/bin/java` to inna Java** (OpenJDK 25, bez `javac`). Gradle, Android i skrypty z pełną
  ścieżką kieruj na JDK 21 przez `JAVA_HOME=/danaco-nexus/danaco-programs/kod/java/jdk-21`.
- **Tryb pojedynczego pliku** kompiluje w pamięci jeden plik i widzi tylko JDK. Klasy z innych
  plików i biblioteki wymagają `javac` albo `--class-path` z gotowymi JAR-ami.
- **Locale z `LANG=pl_PL.UTF-8`**: `printf`, `DateTimeFormatter` i `NumberFormat` piszą przecinek
  dziesiętny i polskie nazwy miesięcy. Przy `LC_ALL=C` polskie znaki na stdout zamieniają się w `?`;
  pomaga `-Dstdout.encoding=UTF-8`.
- **Pliki zapisywane przez aplikację** (logi, pamięć podręczna, `user.home`) kieruj do katalogu
  projektu albo `$TMPDIR` — `~` jest zamknięty do zapisu. W razie potrzeby `-Duser.home=$TMPDIR/dom`.
- **Kasowanie wyników** przez `rm` trafia do kosza; zrzuty sterty i duże pliki usuwaj od razu po
  analizie, bo kosz opróżnia się raz na dobę.

## Powiązane programy

- `javac` — kompilacja wielu plików; `jar` — pakowanie; `jshell` — pojedyncze wyrażenia bez klasy
  i `main`.
- `gradle`, `mvn` — projekty z zależnościami; `kotlin` — skrypty i programy w Kotlinie.
- `jcmd`, `jstack`, `jmap`, `jfr` — diagnostyka działającej JVM (wątki, sterta, profilowanie).
- `jlink`, `jpackage` — runtime i pakiet aplikacji dla odbiorcy bez zainstalowanej Javy.

## Aliasy

`jrunscript` jest poleceniem pakietu JDK opisanym tą paczką. W JDK 21 nie ma silnika JavaScript
(Nashorn usunięto w JDK 15): `jrunscript -q` nie wypisuje żadnego silnika, a `jrunscript -e …`
kończy się komunikatem `script engine for language js can not be found`. Do skryptów używaj
`java Plik.java`, skryptu z `#!` (przepis wyżej) albo `jshell`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `java` · danaco-id-0736 · plik `SKILL.md`
