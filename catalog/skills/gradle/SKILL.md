---
name: gradle
description: "Buduje, testuje, uruchamia i pakuje projekty Java, Kotlin i Android opisane skryptami build.gradle.kts albo build.gradle (Gradle 9.8 na JDK 21): zadania build, test, run, installDist, dependencies, szkielet projektu gradle init, praca offline z pamięci zależności serwera. Używaj zawsze, gdy projekt ma build.gradle(.kts) albo gradlew, gdy pada „zbuduj projekt Gradle”, „gradle build nie przechodzi”, „nowy projekt Java lub Kotlin”, „budowa aplikacji Android”, „drzewo zależności Gradle”, także gdy użytkownik nie wymienia gradle."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/gradle, Gradle 9.8.0 w /danaco-nexus/danaco-programs/code/gradle, JDK 21); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0726
  program: gradle
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "9.8.0"
---

# gradle — budowa projektów JVM i Android

Nakładka `/danaco-nexus/danaco-programs/bin/gradle` uruchamia Gradle 9.8.0 na JDK 21
(`JAVA_HOME` ustawia, gdy brak). Pamięć Gradle:

- `GRADLE_USER_HOME=/danaco-nexus/danaco-cache/accounts/<konto>/gradle` — prywatna dla konta
  (demony, dystrybucje, pobrane zależności), z `/etc/profile.d`;
- `GRADLE_RO_DEP_CACHE=/danaco-nexus/danaco-cache/packages/gradle/caches` — wspólne zależności tylko do
  odczytu (głównie biblioteki AndroidX i Android Gradle Plugin).

## Zadania i opcje

| Polecenie | Co robi |
|---|---|
| `gradle --no-daemon build` | kompilacja, testy, JAR, dystrybucje |
| `gradle --no-daemon test --tests 'pl.danaco.*Test'` | wybrane testy |
| `gradle --no-daemon run --args='a b'` | uruchomienie aplikacji (wtyczka `application`) |
| `gradle --no-daemon installDist` | katalog `build/install/<nazwa>` ze skryptem startowym |
| `gradle --no-daemon dependencies --configuration runtimeClasspath` | drzewo zależności |
| `gradle --no-daemon tasks` | dostępne zadania |
| `--offline` | bez sieci — tylko zależności z pamięci |
| `-q`, `--console=plain` | mniej wyjścia, bez animacji w logu |

**`--no-daemon` zawsze w pracy agenta.** Demon zostaje w tle po zakończeniu (setki MB pamięci).
Jeśli projekt już go uruchomił: `gradle --stop`. Ceną jest start JVM przy każdym wywołaniu
(na obciążonym serwerze 20–30 s nawet dla małego projektu).

## Przepisy

Przepisy tworzą projekt skryptem `scripts/projekt-przykladowy.sh` (Kotlin DSL, wtyczka
`application`, bez zależności zewnętrznych) i budują go offline.

Budowa, uruchomienie i gotowe artefakty — JAR i archiwa dystrybucji ze skryptami startowymi:

```bash przepis
sh "$SKILL_DIR/scripts/projekt-przykladowy.sh"
gradle --offline --no-daemon -q build run
ls build/libs build/distributions
# limit: 300
# oczekiwane: faktury: 42
# oczekiwane: faktury.jar
# oczekiwane: faktury.zip
```

Błąd kompilacji: kod 1 i komunikat javac z plikiem i wierszem:

```bash przepis
sh "$SKILL_DIR/scripts/projekt-przykladowy.sh"
echo 'package pl.danaco; public class Zly { int x = "tekst"; }' > src/main/java/pl/danaco/Zly.java
gradle --offline --no-daemon -q build > budowa.log 2>&1 || echo "kod=$?"
grep -m1 'error:' budowa.log
# limit: 300
# oczekiwane: kod=1
# oczekiwane: Zly.java:1: error: incompatible types: String cannot be converted to int
```

Nowy projekt bez pytań: `gradle init` z kompletem opcji (bez nich czeka na odpowiedzi z terminala).
Szablon wpisuje JUnit i Guavę do katalogu wersji — pierwsza budowa takiego projektu potrzebuje sieci:

```bash przepis
gradle init --type java-application --dsl kotlin --test-framework junit-jupiter --package pl.danaco.demo \
  --project-name demo --no-split-project --java-version 21 --no-comments --offline --no-daemon -q
ls
grep -E '^(guava|junit-jupiter) =' gradle/libs.versions.toml
# limit: 300
# oczekiwane: gradlew
# oczekiwane: settings.gradle.kts
# oczekiwane: junit-jupiter =
```

Zależność, której nie ma w pamięci, przy `--offline` kończy się kodem 1 — zbuduj raz z siecią:

```bash przepis
sh "$SKILL_DIR/scripts/projekt-przykladowy.sh"
printf 'repositories { mavenCentral() }\ndependencies { implementation("org.example:nie-ma:9.9.9") }\n' >> build.gradle.kts
gradle --offline --no-daemon -q build > budowa.log 2>&1 || echo "kod=$?"
grep -m1 -o 'No cached version of org.example:nie-ma:9.9.9 available for offline mode' budowa.log
# limit: 300
# oczekiwane: kod=1
# oczekiwane: No cached version of org.example:nie-ma:9.9.9 available for offline mode
```

## Pułapki

- **`./gradlew` w projekcie** pobiera z sieci wersję Gradle zapisaną w
  `gradle/wrapper/gradle-wrapper.properties` (do `GRADLE_USER_HOME`). Gdy projekt wymaga
  konkretnej wersji — używaj wrappera; gdy nie — `gradle` z serwera (9.8.0) jest szybszy.
  Wrapper nie przechodzi przez nakładkę: w starszej sesji najpierw
  `. /etc/profile.d/51-danaco-cache.sh` i `export JAVA_HOME=/danaco-nexus/danaco-programs/code/java/jdk-21`.
- **Pamięć**: demon i workery to JVM — w `gradle.properties` projektu
  `org.gradle.jvmargs=-Xmx1g`; aplikacji z `run` dodaj `applicationDefaultJvmArgs` z `-Xmx`.
- **Android**: Android Gradle Plugin i AndroidX są częściowo we wspólnej pamięci; SDK leży
  w `/danaco-nexus/danaco-programs/code/android/sdk` (`ANDROID_HOME`). Pierwsza budowa nowego
  projektu Android pobiera setki MB.
- **Kod 0 bez testów**: `-x test` albo `build` bez testów w projekcie — sprawdzaj
  `build/test-results/`.
- Wyniki (`build/`) zostają w projekcie; nie buduj w `~`.

## Kiedy nie gradle

- Projekt z `pom.xml` — `mvn`.
- Pojedyncze pliki — `javac`, `java`; Kotlin bez projektu — `kotlinc`, `kotlin`.
- Styl i analiza Kotlina — `ktlint`, `detekt`; refaktoryzacje receptami — `openrewrite`.
- Aplikacje Flutter i .NET MAUI — narzędzia z dziedziny mobilne.

## Pliki paczki

- `scripts/projekt-przykladowy.sh` — tworzy w bieżącym katalogu projekt `faktury` (Kotlin DSL,
  `application`, `-Xmx64m` dla `run`) budujący się offline; użyj w przepisach i do prób zadań.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gradle` · danaco-id-0726 · plik `SKILL.md`
