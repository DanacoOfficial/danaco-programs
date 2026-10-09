---
name: kotlinc
description: "Kompilator Kotlin 2.4 na JVM bez Gradle: samodzielny JAR z biblioteką standardową, klasy pod istniejący classpath, skrypty .main.kts, testy z kotlin.test, ostrzeżenia -Wextra/-Werror i docelowa wersja bajtkodu. Sięgaj przy „skompiluj/uruchom kod Kotlin”, „zbuduj jar z programu Kotlin”, „wykonaj skrypt .kts”, „czy ten Kotlin się kompiluje”, „mały program narzędziowy w Kotlinie bez projektu Gradle”."
---

# kotlinc — kompilacja i uruchamianie Kotlina bez Gradle

## 1. Kiedy sięgać, a kiedy nie

`kotlinc` (Kotlin 2.4.20, kompilator K2, działa na JDK 21) kompiluje pliki `.kt` do bajtkodu JVM
i wykonuje skrypty `.kts`. Polecenie `kotlin` (sekcja 9) uruchamia skrypty `.main.kts`, wyrażenia
i gotowe klasy. Oba są nakładkami w `/danaco-nexus/danaco-programs/bin`, które ustawiają `JAVA_HOME` na
`/danaco-nexus/danaco-programs/kod/java/jdk-21`.

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| Mały program narzędziowy, kilka plików, bez zależności z Maven Central | `kotlinc … -include-runtime -d app.jar` | jeden JAR uruchamiany `java -jar` |
| Jednorazowe przetworzenie pliku, raport, automatyzacja | `kotlin skrypt.main.kts` | bez `main()`, druga i dalsze próby z pamięci podręcznej (0,8 s) |
| Sprawdzenie, czy fragment kodu się kompiluje (przegląd, odpowiedź na pytanie) | `kotlinc plik.kt -d $TMPDIR/…` | kod wyjścia 1 i lokalizacja błędu |
| Projekt z zależnościami (Ktor, Spring, biblioteki z Maven) | `gradle` | `kotlinc` nie pobiera zależności; ręczny classpath szybko staje się nie do utrzymania |
| Aplikacja Android | `gradle` + skille `android-sdk`, `narzedzia-java-android` | potrzebne AGP, zasoby, podpis |
| Styl i zapachy kodu | `detekt`, `ktlint` (sekcja 7) | kompilator nie jest linterem |

Zasada: jeśli zadanie wymaga więcej niż dwóch bibliotek spoza tych dołączonych do kompilatora
(sekcja 4), od razu przejdź na Gradle — ręczne składanie classpath to najczęstsze źródło
`NoClassDefFoundError` u klienta.

## 2. Model, który trzeba rozumieć

1. **Plik z funkcjami na najwyższym poziomie daje klasę `<NazwaPliku>Kt`.** `Main.kt` z
   `package app` i `fun main` → klasa `app.MainKt`. To ją podajesz w `java -cp … app.MainKt`.
   `-include-runtime -d app.jar` sam wpisuje `Main-Class: app.MainKt` do manifestu.
2. **Kod Kotlina zawsze potrzebuje `kotlin-stdlib.jar` w czasie uruchomienia.** Bez niego pierwsze
   wywołanie kończy się `NoClassDefFoundError: kotlin/jvm/internal/Intrinsics`. Masz dwa wyjścia:
   spakować bibliotekę do JAR (`-include-runtime`) albo dołożyć ją do classpath.
3. **Domyślny bajtkod to Java 8 (major 52).** Bez `-jvm-target` wynik działa na każdej JVM ≥ 8.
   `-jvm-target 17` daje major 61 i pozwala korzystać z nowszych instrukcji. Wybierasz wersję JVM
   **klienta**, nie serwera.
4. **Kompilator ostrzega oszczędnie.** Domyślnie nie zgłasza np. nieużywanej zmiennej lokalnej;
   robi to dopiero `-Wextra`. Brak ostrzeżeń bez `-Wextra` nie świadczy o jakości.
5. **Start JVM i kompilatora kosztuje ok. 2 s** niezależnie od rozmiaru pliku. Kompiluj wszystkie
   pliki jednym wywołaniem, nie w pętli po plikach.

## 3. Przepis: narzędzie CLI jako samodzielny JAR

Przykład sprawdzony 01.10.2026 na danaco-nexus: program sumujący kolumnę pliku CSV.

```bash
mkdir -p "$TMPDIR/raport" && cd "$TMPDIR/raport"
cat > Main.kt <<'EOF'
package app

import java.io.File

data class Pozycja(val nazwa: String, val kwota: Long)

fun wczytaj(plik: String): List<Pozycja> =
    File(plik).readLines().drop(1).filter { it.isNotBlank() }.map {
        val (n, k) = it.split(";")
        Pozycja(n.trim(), k.trim().toLong())
    }

fun main(args: Array<String>) {
    require(args.isNotEmpty()) { "uzycie: raport PLIK.csv" }
    val p = wczytaj(args[0])
    println("pozycji: ${p.size}, suma: ${p.sumOf { it.kwota }}")
}
EOF
printf 'nazwa;kwota\nA;10\nB;32\n' > dane.csv
kotlinc -Wextra Main.kt -include-runtime -d raport.jar
java -jar raport.jar dane.csv          # pozycji: 2, suma: 42
java -jar raport.jar; echo $?          # IllegalArgumentException: uzycie…, kod 1
```

Zmierzone: kompilacja 2,3 s, szczytowo 616 MB RAM; `raport.jar` ma 5,7 MB, z czego prawie
wszystko to biblioteka standardowa. Ten sam kod bez `-include-runtime` daje JAR 4,3 KB.

Decyzje po drodze:

- **Pakiet (`package app`) zawsze.** Klasy w pakiecie domyślnym trudno używać z innego kodu
  i `detekt` je zgłasza.
- **Wejście sprawdzaj `require(…)` (kod 1, czytelny komunikat), nie `!!`.** `!!` daje
  `NullPointerException` bez opisu — najgorszy komunikat dla użytkownika.
- **Kod wyjścia programu**: nieobsłużony wyjątek kończy JVM kodem 1. Gdy skrypt wywołujący
  rozróżnia przyczyny, użyj `kotlin.system.exitProcess(2)` w gałęziach błędów.
- **`-include-runtime` czy osobny classpath?** JAR wysyłany komuś albo uruchamiany przez cron —
  `-include-runtime`. Kilka programów w jednym katalogu albo wtyczka do aplikacji Javy — bez
  runtime, a `kotlin-stdlib.jar` raz na classpath (sekcja 4).

## 4. Przepis: classpath, biblioteki dołączone do kompilatora, wersja JVM

Biblioteki leżą w `/danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib` (sprawdzone 01.10.2026):
`kotlin-stdlib.jar`, `kotlin-reflect.jar`, `kotlin-test.jar` (+ warianty `-junit`, `-junit5`,
`-testng`), `kotlinx-coroutines-core-jvm.jar`, wtyczka kompilatora `kotlinx-serialization`.
Nie szukaj ich `find /` — ścieżka jest stała.

```bash
L=/danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib
kotlinc Main.kt -d klasy/                          # same klasy: klasy/app/MainKt.class, Pozycja.class
java -cp klasy:$L/kotlin-stdlib.jar app.MainKt dane.csv
kotlinc Main.kt -cp biblioteka.jar -d klasy/       # kompilacja z cudzą biblioteką (Java albo Kotlin)
java -cp klasy:biblioteka.jar:$L/kotlin-stdlib.jar app.MainKt
```

Wersja bajtkodu — sprawdź, zanim wyślesz JAR klientowi z inną Javą:

```bash
kotlinc -jvm-target 17 Main.kt -d k17/
javap -v -cp k17 app.MainKt | grep major     # major version: 61 (Java 17); domyślnie 52 (Java 8)
```

Tabela: 52 = Java 8, 55 = 11, 61 = 17, 65 = 21. Za wysoki target u klienta kończy się
`UnsupportedClassVersionError` przy starcie.

## 5. Przepis: testy bez Gradle (`kotlin.test`)

Do małego narzędzia nie stawiaj Gradle tylko po to, by mieć testy. `kotlin-test.jar` daje
asercje (`assertEquals`, `assertFailsWith`, `assertTrue`), a test to zwykły `main`:

```bash
cat > Testy.kt <<'EOF'
package app
import kotlin.test.assertEquals
import java.io.File
fun main() {
    val f = File.createTempFile("test", ".csv")
    f.writeText("nazwa;kwota\nX;5\n\nY;7\n")          // pusty wiersz w środku
    val p = wczytaj(f.path)
    assertEquals(2, p.size)
    assertEquals(12L, p.sumOf { it.kwota })
    println("testy OK")
}
EOF
kotlinc Main.kt Testy.kt -cp $L/kotlin-test.jar -d testy/
java -cp testy:$L/kotlin-stdlib.jar:$L/kotlin-test.jar app.TestyKt; echo $?
```

Sprawdzone 01.10.2026: `testy OK`, kod 0; po celowym zepsuciu oczekiwanej wartości
`AssertionError: Expected <13>, actual <12>.` i kod 1 — nadaje się na bramkę w skrypcie.
Pułapka z tej próby: `File.createTempFile` wymaga prefiksu co najmniej 3 znaków (`"t"` →
`IllegalArgumentException`).

Co testować w takim narzędziu: wiersz nagłówka, puste wiersze, wiersz z błędną liczbą (czy
komunikat wskazuje numer wiersza), pusty plik, kodowanie (UTF-8 jest domyślne w JDK 21).

## 6. Przepis: skrypty `.main.kts`

```bash
cat > raport.main.kts <<'EOF'
import java.io.File
val wiersze = File(args[0]).readLines().drop(1)
println("suma: " + wiersze.sumOf { it.split(";")[1].toLong() })
EOF
kotlin raport.main.kts dane.csv        # suma: 42
```

Zmierzone 01.10.2026: pierwsze uruchomienie 2,1 s, kolejne 0,8 s (skompilowany skrypt trafia do
`~/.cache/main.kts.compiled.cache`, `.cache` jest dowiązaniem do `/danaco-nexus/danaco-cache/konta/<konto>/xdg`; w piaskownicy Nexusa `~` to katalog
zadania, więc pamięć skryptów nie przetrwa zadania);
`kotlinc -script raport.main.kts dane.csv` — 1,1 s.

- Rozszerzenie **`.main.kts`** (nie samo `.kts`) włącza `args`, `@file:DependsOn` i
  `@file:Repository`. `DependsOn` pobiera z Maven Central — działa (sieć jest), ale wynik zależy
  od dostępności repozytorium; w skrypcie dla klienta przypnij wersję, nigdy `+` ani `latest`.
- Skrypt nadaje się do jednorazowej pracy. Jeśli ma żyć dłużej niż zadanie albo przekracza ok. 100
  wierszy — przenieś go do `Main.kt` z testem (sekcja 5).

## 7. Jakość kodu: ostrzeżenia, detekt, ktlint

Kompilator pokazuje tylko część problemów. Pełna kontrola małego projektu to trzy kroki:

```bash
kotlinc -Wextra -Werror *.kt -d "$TMPDIR/sprawdz"      # ostrzeżenia rozszerzone jako błędy
detekt --input .                                        # zapachy kodu (skill detekt)
ktlint '**/*.kt'                                        # styl oficjalny; ktlint --format poprawia
```

Na pliku z sekcji 3 z dodaną nieużywaną zmienną (sprawdzone 01.10.2026):

| Narzędzie | Wynik |
|---|---|
| `kotlinc` | brak ostrzeżeń, kod 0 |
| `kotlinc -Wextra` | `Main.kt:16:9: warning: variable is unused.`, kod 0 |
| `kotlinc -Wextra -Werror` | ten sam komunikat, kod 1, brak wyniku |
| `detekt --input Main.kt` | 4 zgłoszenia (`UnusedPrivateProperty`, `MagicNumber`, `MatchingDeclarationName`, `InvalidPackageDeclaration`), kod 2, 0,7 s |
| `ktlint 1.8.0` | 3 × `standard:class-signature` (zbyt długa sygnatura data class) |

Jak czytać detekt: `MatchingDeclarationName` i `InvalidPackageDeclaration` mówią o układzie
plików (plik `Main.kt` z jedną klasą `Pozycja`, pakiet `app` poza katalogiem `app/`) — w
narzędziu jednoplikowym można je wyłączyć konfiguracją; `UnusedPrivateProperty` i `MagicNumber`
to realne uwagi. Kryterium oddania kodu: `kotlinc -Wextra -Werror` przechodzi, detekt bez
zgłoszeń poza świadomie wyłączonymi, `ktlint` czysty po `--format`.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NoClassDefFoundError: kotlin/jvm/internal/Intrinsics` | brak biblioteki standardowej przy uruchomieniu | `-include-runtime` albo `$L/kotlin-stdlib.jar` w `-cp` |
| `Could not find or load main class Main` | klasa nazywa się `MainKt` (i ma pakiet) | `java -cp … app.MainKt`; sprawdź `unzip -l app.jar` |
| `UnsupportedClassVersionError … class file version 61.0` u klienta | `-jvm-target` wyższy niż jego Java | skompiluj z niższym `-jvm-target`, zweryfikuj `javap -v` |
| `error: unresolved reference 'x' on receiver of type 'List<…>'` | literówka albo brak importu/biblioteki | format `plik:wiersz:kolumna: error:`; kod wyjścia 1 |
| JAR uruchamia nie ten `main` | kilka plików z `fun main` | jeden punkt wejścia na JAR; testy w osobnym katalogu wynikowym |
| `NullPointerException` bez opisu | `!!` na wartości z Javy (typ platformowy) | `?:` z komunikatem, `requireNotNull(x) { "…" }` |
| Kompilacja „zawiesza się” kilka sekund | normalny start JVM (ok. 2 s) | jedno wywołanie dla wszystkich plików |
| `kotlin --help` → `unknown option` | ta flaga nie istnieje | `kotlin -version`, `kotlinc -help` |

## 9. Polecenie `kotlin`

`kotlin` (`/danaco-nexus/danaco-programs/bin/kotlin`) uruchamia kod Kotlin 2.4.20 na JDK 21: wyrażenie (`-e`),
skrypt `.kts`/`.main.kts`, JAR albo klasę z `main`.

| Wywołanie | Wynik w próbie |
|---|---|
| `kotlin -version` | „Kotlin version 2.4.20 (JRE 21…)” |
| `kotlin -e 'println(6*7)'` | `42` |
| `kotlin raport.main.kts dane.csv` | skrypt dostaje argumenty w `args` |
| `kotlin -cp aplikacja.jar app.MainKt` | uruchomienie klasy z JAR (stdlib dokładana automatycznie) |

## 10. Weryfikacja przed oddaniem

1. `kotlinc -Wextra -Werror` — kod 0.
2. Testy z sekcji 5 — kod 0, a test celowo zepsuty — kod 1 (dowód, że test cokolwiek sprawdza).
3. `java -jar app.jar` z poprawnym wejściem, z brakiem argumentu i z błędnym plikiem — czytelny
   komunikat i niezerowy kod w obu przypadkach błędnych.
4. `javap -v` — wersja bajtkodu zgodna z JVM odbiorcy.
5. `unzip -p app.jar META-INF/MANIFEST.MF` — właściwa `Main-Class`.
6. Sprzątnij `$TMPDIR/…` (`rm -r`, trafia do kosza).

## 11. Łączenie z innymi programami

- `javac`, `jar`, `javap`, `jlink`, `jpackage` — skill `jdk-21` (np. `jpackage` zrobi instalator
  `.deb` z JAR-a z sekcji 3).
- `detekt` — skill `detekt`; `ktlint` — skill `jakosc-i-bezpieczenstwo-repozytorium`.
- Analiza bajtkodu SpotBugs na klasach Kotlina (bez `-include-runtime`!) — skill
  `analiza-statyczna-java-kotlin`.
- Projekt z zależnościami i Android — `gradle`, skille `android-sdk`, `narzedzia-java-android`.
- Wzorce interoperacyjności Java ↔ Kotlin (`@JvmStatic`, gettery, `ModelKt`) —
  `references/wzorce-i-narzedzia.md`.

Licencja: Kotlin i biblioteka standardowa — Apache 2.0; JAR z `-include-runtime` można
dystrybuować bez dodatkowych warunków.
