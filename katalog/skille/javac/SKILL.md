---
name: javac
description: "Kompiluje źródła Javy do plików .class kompilatorem JDK 21 (Temurin 21.0.12.1): wiele plików i pakietów, plik argumentów @, wersja docelowa --release 8–21 ze sprawdzeniem API, moduły JPMS, ostrzeżenia -Xlint jako kontrola -Werror, kodowanie starych źródeł, nagłówki JNI. Używaj zawsze, gdy trzeba skompilować kod Java bez Gradle i Mavena, sprawdzić zgodność z Java 8, 11 albo 17, znaleźć użycie API przeznaczonego do usunięcia albo naprawić „krzaki” w polskich znakach; także gdy pada „skompiluj”, „cannot find symbol”, „UnsupportedClassVersionError”, „unmappable character”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/javac, JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0737
  program: javac
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# javac — kompilator Javy (JDK 21)

`javac` 21.0.12.1 z `/danaco-nexus/danaco-programs/kod/java/jdk-21` (nakładka w `bin/`). Systemowa
`/usr/bin/java` (OpenJDK 25) nie ma kompilatora — `javac` istnieje tylko w katalogu programów.
Komunikaty kompilatora są po angielsku niezależnie od `LANG`.

## Kiedy javac, a kiedy coś innego

| Sytuacja | Narzędzie |
|---|---|
| kilka plików, brak zależności spoza JDK albo gotowe JAR-y na `-cp` | `javac -d klasy @pliki.txt` |
| jeden plik do uruchomienia od razu | `java Plik.java` (bez osobnej kompilacji) |
| projekt z zależnościami z repozytorium Maven | `gradle` albo `mvn` (wywołują javac same) |
| Kotlin | `kotlinc` |
| reguły jakości ponad ostrzeżenia kompilatora | `checkstyle`, `pmd`, `spotbugs` |

## Najważniejsze opcje

- `-d katalog` — wynik w drzewie pakietów. Bez `-d` pliki `.class` lądują obok źródeł.
- `@pliki.txt` — lista plików z `find src -name '*.java'`; omija limit długości wiersza poleceń.
- `-cp`/`--class-path` — biblioteki (JAR-y, katalogi klas); `-p`/`--module-path` dla modułów.
- `--release N` (8–21) — bajtkod **i API** wersji N. Lepsze niż `-source`/`-target`, które
  pilnują tylko bajtkodu: kod skompilowany z `-target 8` może wołać `String.isBlank()` i paść
  na Javie 8 `NoSuchMethodError`. `--release 8` daje ostrzeżenie `[options] … obsolete` —
  wycisza je `-Xlint:-options`.
- `-Xlint:all -Werror` — każde ostrzeżenie (przestarzałe API, surowe typy, brak
  `serialVersionUID`) przerywa kompilację kodem 1; kontrola w CI.
- `-encoding` — kodowanie źródeł. JDK 21 domyślnie czyta UTF-8 niezależnie od `LANG` (JEP 400),
  więc opcja jest potrzebna tylko dla starych plików w ISO-8859-2 albo Windows-1250.
- `-g` — pełne informacje debugowania (zmienne lokalne w `jdb`); `-parameters` — nazwy parametrów
  dostępne przez refleksję (Spring, Jackson).
- `-h katalog` — nagłówki C dla metod `native` (JNI).
- `--module-source-path src -m moduł` — kompilacja modułu z `module-info.java`.

## Przepisy

Kompilacja pakietu z pliku argumentów i uruchomienie wyniku:

```bash przepis
mkdir -p src/pl/danaco/faktury
cat > src/pl/danaco/faktury/Stawka.java <<'EOF'
package pl.danaco.faktury;
public enum Stawka { PODSTAWOWA(23), OBNIZONA(8); final int procent; Stawka(int p) { procent = p; } }
EOF
cat > src/pl/danaco/faktury/Main.java <<'EOF'
package pl.danaco.faktury;
public class Main { public static void main(String[] a) {
    long netto = 10000; System.out.println("brutto: " + (netto + netto * Stawka.PODSTAWOWA.procent / 100)); } }
EOF
find src -name '*.java' > pliki.txt
javac -d klasy @pliki.txt
java -Xmx64m -cp klasy pl.danaco.faktury.Main
# oczekiwane: brutto: 12300
```

`--release` sprawdza API wersji docelowej: `String.isBlank()` jest od Javy 11, więc kompilacja
dla Javy 8 kończy się błędem, zanim kod trafi do klienta ze starą JVM:

```bash przepis
cat > Tekst.java <<'EOF'
public class Tekst { public static void main(String[] a) { System.out.println("pusty: " + " ".isBlank()); } }
EOF
javac --release 11 -d k11 Tekst.java && java -Xmx64m -cp k11 Tekst
javac --release 8 -Xlint:-options -d k8 Tekst.java 2>&1 || echo "kod wyjścia: $?"
# oczekiwane: pusty: true
# oczekiwane: error: cannot find symbol
# oczekiwane: symbol:   method isBlank()
# oczekiwane: kod wyjścia: 1
```

Kontrola jakości: ostrzeżenie o API przeznaczonym do usunięcia przechodzi przy zwykłej kompilacji,
a z `-Xlint:all -Werror` zatrzymuje budowę:

```bash przepis
cat > Kwota.java <<'EOF'
public class Kwota { public static void main(String[] a) { Integer x = new Integer(5); System.out.println(x); } }
EOF
javac -d k Kwota.java
javac -Xlint:all -Werror -d k Kwota.java || echo "kontrola: kod $?"
# oczekiwane: warning: [removal] Integer(int) in Integer has been deprecated and marked for removal
# oczekiwane: error: warnings found and -Werror specified
# oczekiwane: kontrola: kod 1
```

Stare źródło w ISO-8859-2: domyślny UTF-8 odrzuca bajty polskich liter, `-encoding` naprawia
odczyt (przy `LC_ALL=C` dodaj `-Dstdout.encoding=UTF-8` przy uruchamianiu):

```bash przepis
printf 'class Zolw { public static void main(String[] a) { System.out.println("\xbf\xf3\xb3w"); } }\n' > Zolw.java
javac -d k Zolw.java 2>&1 || echo "kod wyjścia: $?"
javac -encoding ISO-8859-2 -d k Zolw.java
java -Xmx64m -Dstdout.encoding=UTF-8 -cp k Zolw
# oczekiwane: unmappable character (0xBF) for encoding UTF-8
# oczekiwane: żółw
```

Nagłówek JNI dla metody `native` (ilustracja; wynik `naglowki/Liczby.h` z funkcją
`Java_Liczby_dodaj`):

```bash
javac -h naglowki -d klasy Liczby.java
```

## Pułapki

- **Pamięć kompilatora**: `javac` to też JVM z domyślną stertą 30 GB. Przy dużych drzewach źródeł
  ogranicz ją `-J-Xmx1g`.
- **`UnsupportedClassVersionError`** na serwerze klienta oznacza bajtkod nowszy niż jego JVM:
  kompiluj z `--release` równym wersji klienta (wersję pliku pokaże `javap -v`, major 65 = Java 21,
  52 = Java 8).
- **Brak `-d`** zostawia `.class` w katalogu źródeł, a kolejne `jar -C` zabiera je razem ze
  źródłami.
- **Kod wyjścia** 0 przy samych ostrzeżeniach — kontrola w skrypcie wymaga `-Werror`.
- Wyniki kompilacji trzymaj w katalogu projektu albo `$TMPDIR`; stare katalogi klas usuwaj `rm -r`
  (kosz), żeby usunięte źródła nie zostawiały klas-sierot.

## Powiązane programy

- `java` — uruchamianie wyniku i pojedynczych plików bez kompilacji; `jar` — pakowanie klas.
- `javap` — wersja i bajtkod skompilowanej klasy; `jdeprscan` — przestarzałe API w gotowych JAR-ach
  bez źródeł.
- `gradle`, `mvn` — kompilacja projektów z zależnościami; `kotlinc` — Kotlin.
- `javadoc` — dokumentacja z tych samych źródeł.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `javac` · danaco-id-0737 · plik `SKILL.md`
