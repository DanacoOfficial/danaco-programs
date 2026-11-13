---
name: kotlin
description: "Uruchamia kod Kotlin 2.4 na JDK 21 bez Gradle: wyrażenia (kotlin -e), skrypty .main.kts z argumentami i zależnościami z Maven Central (@file:DependsOn), gotowe JAR-y i klasy z main skompilowane przez kotlinc; skompilowane skrypty trafiają do pamięci podręcznej, więc kolejne uruchomienia są szybsze. Używaj zawsze, gdy pada „kotlin”, „uruchom skrypt Kotlin”, „.main.kts”, „jednorazowy skrypt w Kotlinie”, „policz coś wyrażeniem Kotlin”, „uruchom jar z programu Kotlin”, także do automatyzacji, gdzie zespół zna Kotlina lepiej niż Pythona."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/kotlin); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0766
  program: kotlin
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.4.20"
---

# kotlin — uruchamianie kodu Kotlin

`kotlin` to wrapper z dystrybucji kompilatora: kompiluje w locie wyrażenia i skrypty, a gotowe
klasy i JAR-y uruchamia na JVM. Kompilację programu do JAR robi `kotlinc`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kotlin` → nakładka `bin/kotlin` (`JAVA_HOME` = JDK 21) → `kod/kotlin/program/kotlinc/bin/kotlin` |
| wersja | `Kotlin version 2.4.20 (JRE 21.0.12.1+1-LTS)` |
| pamięć JVM | `JAVA_OPTS` (domyślnie `-Xmx512M -Xms128M`) albo `-J-Xmx…` razem z `-J-Xms…` |
| pamięć skryptów | `~/.cache/main.kts.compiled.cache` (`~/.cache` wskazuje pamięć konta) |
| czas | wyrażenie ok. 5 s, nowy skrypt ok. 7 s, skrypt z pamięci ok. 3,5 s (obciążony serwer) |

Co uruchamia (`-howtorun guess`): `pakiet.Klasa` — `main` z klasy; `plik.jar` — jak `java -jar`;
`skrypt.kts` / `.main.kts` — kompilacja i wykonanie; `-e 'wyrażenie'` — obliczenie.

## Przepisy

### Wyrażenie i zwykły skrypt

```bash przepis
# limit: 300
kotlin -e 'println(listOf(10, 32).sum())'
printf 'println("argumentów: " + args.size)\n' > s.kts
kotlin s.kts a b c
# oczekiwane: 42
# oczekiwane: argumentów: 3
```

### Skrypt .main.kts na pliku CSV

```bash przepis
# limit: 300
printf 'nazwa;kwota\nA;10\n\nB;32\n' > dane.csv
cat > raport.main.kts <<'E'
import java.io.File
val wiersze = File(args[0]).readLines().drop(1).filter { it.isNotBlank() }
println("suma: " + wiersze.sumOf { it.split(";")[1].toLong() })
E
kotlin raport.main.kts dane.csv
# oczekiwane: suma: 42
```

Rozszerzenie `.main.kts` (nie samo `.kts`) włącza adnotacje `@file:DependsOn`, `@file:Repository`
i `@file:Import`. Skrypt dłuższy niż ok. 100 wierszy albo żyjący dłużej niż zadanie przenieś do
programu z testem (`kotlinc`).

### Zależność z Maven Central

```bash przepis
# limit: 600
mkdir skrypt && cd skrypt
cat > data.main.kts <<'E'
@file:DependsOn("org.jetbrains.kotlinx:kotlinx-datetime-jvm:0.6.1")
println("dzień: " + kotlinx.datetime.LocalDate(2026, 10, 10).dayOfWeek)
E
kotlin -J-Duser.home="$PWD/../dom" data.main.kts 2>&1 | tail -1
# oczekiwane: dzień: SATURDAY
```

Resolver skryptów zapisuje pobrane biblioteki w `~/.m2/repository` i nie czyta `maven.repo.local`.
Katalog domowy konta jest zamknięty do zapisu, więc bez `-J-Duser.home=KATALOG` adnotacja kończy się
ostrzeżeniem `artifactResolutionException … /danaco-nexus/danaco-cache/accounts/<konto>/.m2` i błędem
kompilacji. Wskaż katalog spoza bieżącego katalogu roboczego — sprawdzone 10.10.2026: z
`user.home` wewnątrz bieżącego katalogu biblioteka się pobiera, ale kompilacja kończy się
`unresolved reference`; z katalogiem obok (`../dom`, `$TMPDIR/kotlin-dom`) działa. Wersję zależności zawsze przypinaj — bez `+`
ani `latest`.

### Gotowy JAR i klasa z main

```bash przepis
# limit: 300
mkdir -p app
printf 'package app\nfun main(args: Array<String>) = println("witaj " + args.joinToString())\n' > app/Main.kt
kotlinc app/Main.kt -d klasy 2>/dev/null
kotlin -cp klasy app.MainKt Ala
kotlinc app/Main.kt -include-runtime -d app.jar 2>/dev/null
kotlin app.jar Ola
# oczekiwane: witaj Ala
# oczekiwane: witaj Ola
```

Przy klasie `kotlin` sam dokłada bibliotekę standardową do classpath; JAR uruchamia jak `java -jar`
(bez dokładania — stąd `-include-runtime`).

## Pułapki

- **Pamięć skryptów działa po treści** — po zmianie zależności w `@file:DependsOn` skrypt kompiluje
  się od nowa; niezmieniony skrypt z błędną zależnością może działać „z pamięci”.
- **`-J-Xmx` bez `-J-Xms`** mniejszego od maksimum kończy się `Initial heap size set to a larger value
  than the maximum heap size` (domyślne `-Xms128M`) — podawaj oba albo `JAVA_OPTS="-Xmx256m -Xms64m"`.
- **`kotlin --help` nie istnieje** — `kotlin -help`, `kotlin -version`.
- **`-J-Duser.home`** zmienia też `System.getProperty("user.home")` w uruchamianym kodzie.

## Kiedy nie kotlin

- kompilacja programu do JAR, kontrola ostrzeżeń, wersja bajtkodu — `kotlinc`;
- projekt z wieloma zależnościami — `gradle`; krótki kod Javy — `jshell`, `java Plik.java`;
- styl i zapachy kodu — `ktlint`, `detekt`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kotlin` · danaco-id-0766 · plik `SKILL.md`
