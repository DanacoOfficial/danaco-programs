---
name: kotlinc
description: "Kompiluje kod Kotlin 2.4 na JVM bez Gradle: samodzielny JAR z biblioteką standardową (-include-runtime), klasy pod istniejący classpath, wersja bajtkodu dla JVM odbiorcy (-jvm-target), ostrzeżenia rozszerzone i kontrola -Wextra -Werror, testy na kotlin.test bez frameworku, biblioteki dołączone do kompilatora (stdlib, reflect, coroutines, kotlin-test). Używaj zawsze, gdy pada „kotlinc”, „skompiluj kod Kotlin”, „zbuduj jar z programu Kotlin”, „czy ten Kotlin się kompiluje”, „mały program narzędziowy w Kotlinie bez projektu Gradle”, „UnsupportedClassVersionError po Kotlinie”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/kotlinc); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0768
  program: kotlinc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.4.20"
---

# kotlinc — kompilator Kotlina na JVM

`kotlinc` (kompilator K2) zamienia pliki `.kt` w bajtkod JVM: katalog klas albo JAR. Program
wieloplikowy kompiluj jednym wywołaniem — start kompilatora kosztuje kilka sekund niezależnie od
rozmiaru kodu. Uruchamianie skryptów, wyrażeń i gotowych JAR-ów opisuje paczka `kotlin`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kotlinc` → nakładka `bin/kotlinc` (`JAVA_HOME` = JDK 21) → `kod/kotlin/program/kotlinc/bin/kotlinc` |
| wersja | `kotlinc-jvm 2.4.20 (JRE 21.0.12.1+1-LTS)` |
| pamięć kompilatora | skrypt ustawia `JAVA_OPTS=-Xmx512M -Xms128M`, gdy `JAVA_OPTS` jest puste |
| biblioteki | `L=/danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib`: `kotlin-stdlib.jar`, `kotlin-reflect.jar`, `kotlin-test.jar` (+ `-junit`, `-junit5`, `-testng`), `kotlinx-coroutines-core-jvm.jar`, wtyczki `kotlin-serialization-compiler-plugin.jar`, `allopen`, `compose` |
| czas | ok. 5–9 s na mały program przy obciążonym serwerze |

## Model, który trzeba rozumieć

1. Plik z funkcjami najwyższego poziomu daje klasę `<NazwaPliku>Kt`: `app/Main.kt` z `package app`
   → `app.MainKt`. `-include-runtime -d app.jar` sam wpisuje ją jako `Main-Class`.
2. Kod Kotlina zawsze potrzebuje `kotlin-stdlib.jar` przy uruchomieniu — spakuj go
   (`-include-runtime`) albo dołóż do `-cp`; inaczej `NoClassDefFoundError: kotlin/jvm/internal/Intrinsics`.
3. Domyślny bajtkod to Java 8 (major 52); `-jvm-target 17` daje 61, `21` — 65. Wybierasz wersję
   JVM odbiorcy, nie serwera.
4. Kompilator ostrzega oszczędnie: nieużywaną zmienną zgłasza dopiero `-Wextra`.

## Przepisy

### Samodzielny JAR z programu

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/raport-kt.sh"
kotlinc app/Main.kt -include-runtime -d raport.jar 2>/dev/null
java -Xmx64m -jar raport.jar dane.csv
{ java -Xmx64m -jar raport.jar 2>&1 || true; } | grep -o 'IllegalArgumentException: użycie: raport PLIK.csv'
# oczekiwane: pozycji: 2, suma: 42
# oczekiwane: IllegalArgumentException: użycie: raport PLIK.csv
```

`scripts/raport-kt.sh` zakłada `app/Main.kt` (suma kolumny CSV, wejście sprawdzane `require`),
`app/Testy.kt` i `dane.csv`. JAR z `-include-runtime` ma kilka MB, bo niesie bibliotekę standardową;
bez niej — kilka KB.

### Testy na kotlin.test bez Gradle

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/raport-kt.sh" > /dev/null
L=/danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib
kotlinc app/Main.kt app/Testy.kt -cp $L/kotlin-test.jar -d testy 2>/dev/null
java -Xmx64m -cp testy:$L/kotlin-stdlib.jar:$L/kotlin-test.jar app.TestyKt
sed -i 's/42L/43L/' app/Testy.kt
kotlinc app/Main.kt app/Testy.kt -cp $L/kotlin-test.jar -d testy2 2>/dev/null
java -Xmx64m -cp testy2:$L/kotlin-stdlib.jar:$L/kotlin-test.jar app.TestyKt 2>&1 | grep -o 'Expected <43>, actual <42>' || true
# oczekiwane: testy OK
# oczekiwane: Expected <43>, actual <42>
```

Test celowo zepsuty musi paść (kod 1) — to dowód, że test cokolwiek sprawdza. `assertEquals`,
`assertFailsWith`, `assertTrue` daje `kotlin-test.jar`.

### Kontrola ostrzeżeń

```bash przepis
# limit: 300
printf 'fun main() {\n    val x = 1\n    println("ok")\n}\n' > W.kt
kotlinc W.kt -d w1 2>&1 && echo "bez -Wextra kod=0"
kotlinc -Wextra -Werror W.kt -d w2 2>&1 || echo "z -Werror kod=$?"
# oczekiwane: bez -Wextra kod=0
# oczekiwane: W.kt:2:9: warning: variable is unused.
# oczekiwane: error: warnings found and -Werror specified
# oczekiwane: z -Werror kod=1
```

Błędy mają format `plik:wiersz:kolumna: error: …` i kod 1 — łatwy do wyłuskania w skrypcie.

### Wersja bajtkodu dla JVM odbiorcy

```bash przepis
# limit: 300
printf 'package app\nfun main() { println("ok") }\n' > Main.kt
kotlinc Main.kt -d k8 2>/dev/null && javap -v -cp k8 app.MainKt | grep 'major version'
kotlinc -jvm-target 17 Main.kt -d k17 2>/dev/null && javap -v -cp k17 app.MainKt | grep 'major version'
# oczekiwane: major version: 52
# oczekiwane: major version: 61
```

Za wysoki `-jvm-target` u odbiorcy kończy się `UnsupportedClassVersionError` przy starcie.

## Classpath i biblioteki

```bash
kotlinc Main.kt -cp biblioteka.jar -d klasy/
java -Xmx256m -cp klasy:biblioteka.jar:$L/kotlin-stdlib.jar app.MainKt
```

Więcej niż dwie biblioteki spoza `lib/` kompilatora — przejdź na `gradle`; ręczny classpath to
najczęstsze źródło `NoClassDefFoundError` u odbiorcy. Interoperacyjność z Javą: funkcje najwyższego
poziomu są metodami statycznymi `NazwaPlikuKt`, właściwości — getterami `getX()`, metody
`companion object` stają się statyczne dopiero z `@JvmStatic`.

## Pułapki

- **`Could not find or load main class Main`** — klasa nazywa się `MainKt` i ma pakiet.
- **Kilka plików z `fun main` w jednym JAR** — punkt wejścia bywa nie ten; testy kompiluj do
  osobnego katalogu.
- **`!!` na wartości z Javy** daje `NullPointerException` bez opisu — `requireNotNull(x) { "…" }`.
- **Zależności z Maven Central** kompilator nie pobiera — projekt z bibliotekami to `gradle`.
- **Duży projekt** — zwiększ `JAVA_OPTS=-Xmx1g`; domyślne 512 MB starcza na małe programy.

## Kiedy nie kotlinc

- skrypt `.main.kts`, wyrażenie, uruchomienie gotowego JAR — `kotlin`;
- projekt z zależnościami, Android — `gradle`; styl — `ktlint`; zapachy kodu — `detekt`;
- nawigacja po kodzie w edytorze albo agencie — `kotlin-lsp`.

## Pliki paczki

- `scripts/raport-kt.sh` — zakłada w bieżącym katalogu program `app/Main.kt`, test `app/Testy.kt`
  i `dane.csv`; użyj go jako wzoru małego narzędzia z testem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kotlinc` · danaco-id-0768 · plik `SKILL.md`
