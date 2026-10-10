---
name: jlink
description: "Buduje okrojony runtime Javy z wybranych modułów JDK 21.0.12.1 (Temurin) i modułów aplikacji: własny katalog z bin/java, launcherem aplikacji, domyślnymi opcjami JVM (np. -Xmx), wybranymi językami (polskie nazwy miesięcy), bez nagłówków i stron man, z kompresją. Używaj zawsze, gdy pada „mały runtime Javy”, „aplikacja Java bez instalowania JDK”, „minimalna Java do kontenera”, „runtime dla jpackage”, „zmniejsz obraz z Javą”, także gdy użytkownik nie wymienia jlink."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jlink, moduły z /danaco-nexus/danaco-programs/kod/java/jdk-21/jmods); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0750
  program: jlink
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jlink — własny runtime Javy

`jlink` składa z plików `jmods` JDK (i modułów aplikacji z `-p`) samodzielny katalog runtime:
`bin/java`, biblioteki, tylko wskazane moduły. Odbiorca nie potrzebuje zainstalowanej Javy.
Pełny JDK 21 ma 346 MB; runtime z samym `java.base` po `--strip-debug --compress zip-6` — 40 MB.

## Opcje

| Opcja | Do czego |
|---|---|
| `--add-modules m1,m2` | moduły główne (zależności dochodzą same); listę daje `jdeps --print-module-deps` |
| `-p mods` | ścieżka modułów aplikacji (JDK `jmods` dołącza się sam) |
| `--launcher nazwa=moduł/klasa` | skrypt `bin/nazwa` uruchamiający aplikację |
| `--add-options=-Xmx256m` | opcje JVM wbudowane w runtime (dla każdego uruchomienia) |
| `--include-locales=pl` | tylko wybrane języki z `jdk.localedata` |
| `--strip-debug --no-header-files --no-man-pages` | odchudzenie |
| `--compress zip-0`…`zip-9` | kompresja zasobów (mniejszy runtime, wolniejszy start) |
| `--output katalog` | katalog wynikowy — **nie może istnieć** |

## Przepisy

Minimalny runtime z `java.base` i program na nim. Bez modułu `jdk.localedata` Java nie zna
polskich nazw miesięcy i po cichu wypisuje angielskie — dołącz go z `--include-locales=pl`:

```bash przepis
cat > Data.java <<'JAVA'
public class Data { public static void main(String[] a) {
    System.out.println(java.time.format.DateTimeFormatter.ofPattern("d MMMM yyyy", java.util.Locale.of("pl", "PL"))
        .format(java.time.LocalDate.of(2026, 10, 10))); } }
JAVA
javac -d klasy Data.java
jlink --add-modules java.base --strip-debug --no-header-files --no-man-pages --compress zip-6 --output rt
rt/bin/java --list-modules
rt/bin/java -Xmx32m -cp klasy Data
jlink --add-modules java.base,jdk.localedata --include-locales=pl --strip-debug --no-header-files --no-man-pages --output rt-pl
rt-pl/bin/java -Xmx32m -cp klasy Data
# limit: 300
# oczekiwane: java.base@21.0.12.1
# oczekiwane: 10 Oct 2026
# oczekiwane: 10 października 2026
```

Aplikacja modułowa z własnym launcherem i wbudowanym `-Xmx` — odbiorca uruchamia `bin/zegar`:

```bash przepis
mkdir -p src/pl.danaco.zegar/pl/danaco/zegar
echo 'module pl.danaco.zegar { }' > src/pl.danaco.zegar/module-info.java
cat > src/pl.danaco.zegar/pl/danaco/zegar/Main.java <<'JAVA'
package pl.danaco.zegar;
public class Main { public static void main(String[] a) {
    System.out.println("zegar na Javie " + Runtime.version().feature() + ", sterta " + Runtime.getRuntime().maxMemory() / 1048576 + " MB"); } }
JAVA
javac -d mods --module-source-path src -m pl.danaco.zegar
jlink -p mods --add-modules pl.danaco.zegar --launcher zegar=pl.danaco.zegar/pl.danaco.zegar.Main \
  --add-options=-Xmx64m --strip-debug --no-header-files --no-man-pages --output app
app/bin/zegar
grep MODULES app/release
# limit: 300
# oczekiwane: zegar na Javie 21, sterta 64 MB
# oczekiwane: MODULES="java.base pl.danaco.zegar"
```

Ponowna budowa do istniejącego katalogu kończy się błędem — usuń stary runtime przed budową:

```bash przepis
jlink --add-modules java.base --strip-debug --no-header-files --no-man-pages --output rt
jlink --add-modules java.base --output rt || echo "kod=$?"
# limit: 300
# oczekiwane: directory already exists: rt
# oczekiwane: kod=1
```

## Pułapki

- **Brakujący moduł wychodzi dopiero w działaniu** (`ClassNotFoundException`,
  `NoClassDefFoundError`): refleksji i `ServiceLoader` nie widzi `jdeps`. Typowe dodatki:
  `jdk.crypto.ec` (TLS), `jdk.localedata` (polskie formaty), `java.naming`, `jdk.zipfs`,
  `jdk.charsets` (Windows-1250, ISO-8859-2). Zawsze uruchom testy aplikacji na gotowym runtime.
- **Tylko ta sama platforma**: runtime z tego serwera działa na Linuksie x86_64. Dla Windows
  potrzebne są `jmods` JDK dla Windows (`-p` do nich) albo budowa na Windows.
- **Aplikacja nie-modułowa** (zwykły JAR na classpath) nie trafia do runtime — buduj runtime
  z modułów JDK, a JAR uruchamiaj `rt/bin/java -cp app.jar`; pakiet z launcherem zrobi `jpackage`.
- **`--add-options`** obowiązuje każde uruchomienie runtime; inaczej `bin/java` bez `-Xmx`
  przyjmie 30 GB sterty na tym serwerze.
- Budowa trwa kilka sekund i zajmuje kilkanaście wątków CPU — uruchamiaj z `nice`.
- Wynik zapisuj w katalogu projektu (`build/runtime`) albo `$TMPDIR`, nie w `~`.

## Kiedy nie jlink

- Instalator `deb`/`rpm` albo katalog aplikacji z launcherem i ikoną — `jpackage` (sam woła jlink).
- Lista potrzebnych modułów — `jdeps --print-module-deps`.
- Moduł z bibliotekami natywnymi i konfiguracją do dołączenia — najpierw `jmod create`.
- Natywny plik wykonywalny bez JVM — GraalVM `native-image` (nie ma go na serwerze).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jlink` · danaco-id-0750 · plik `SKILL.md`
