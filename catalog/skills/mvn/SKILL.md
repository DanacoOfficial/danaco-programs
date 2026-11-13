---
name: mvn
description: "Buduje, testuje i pakuje projekty Java opisane plikiem pom.xml (Apache Maven 3.9.12 na JDK 21): cykl validate–compile–test–package–verify–install, testy JUnit przez surefire, drzewo zależności, praca offline ze wspólnego repozytorium serwera. Używaj zawsze, gdy projekt ma pom.xml albo pada „zbuduj projekt Maven”, „mvn test”, „dlaczego testy nie przechodzą”, „drzewo zależności”, „konflikt wersji bibliotek”, „zbuduj JAR albo WAR aplikacji Spring”, także gdy użytkownik nie wymienia mvn."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/mvn, Maven w /danaco-nexus/danaco-programs/code/maven/program, JDK 21); repozytorium lokalne /danaco-nexus/danaco-cache/packages/maven; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0790
  program: mvn
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.9.12"
---

# mvn — Apache Maven

Nakładka `/danaco-nexus/danaco-programs/bin/mvn` uruchamia Maven 3.9.12 na JDK 21 i pilnuje
repozytorium lokalnego: `MAVEN_OPTS=-Dmaven.repo.local=/danaco-nexus/danaco-cache/packages/maven`
(z `/etc/profile.d`, zapasowo w nakładce). To wspólne repozytorium serwera — są w nim już
m.in. JUnit 5.11.0, surefire 3.3.0, compiler 3.13.0, jar 3.4.x, dependency 3.7.0, więc typowy
projekt buduje się **offline** (`-o`). Domyślne `~/.m2` jest niedostępne (`~` zamknięty do zapisu).

## Cykl życia i polecenia

| Polecenie | Co robi |
|---|---|
| `mvn -B -ntp verify` | kompilacja, testy, JAR i kontrole — standard w CI |
| `mvn -B -ntp test` | do testów włącznie |
| `mvn -B -ntp -DskipTests package` | JAR/WAR bez testów |
| `mvn -B -ntp -Dtest=KlasaTest#metoda test` | jeden test |
| `mvn -B -ntp dependency:tree` | drzewo zależności (konflikty wersji) |
| `mvn -B -ntp -o …` | offline — tylko to, co jest w repozytorium lokalnym |
| `mvn -B -ntp -pl moduł -am verify` | jeden moduł projektu wielomodułowego z zależnymi |

`-B` (tryb wsadowy, bez kolorów i pytań) i `-ntp` (bez pasków pobierania) dodawaj zawsze
w skryptach — inaczej log zalewają tysiące wierszy postępu. Każdy etap cyklu wykonuje wszystkie
poprzednie (`verify` = `compile` + `test` + `package` + …).

## Przepisy

Przepisy tworzą projekt skryptem `scripts/projekt-przykladowy.sh` (Java 21, JUnit 5.11.0)
i budują go offline z repozytorium serwera.

Pełna budowa z testami i uruchomienie wyniku:

```bash przepis
sh "$SKILL_DIR/scripts/projekt-przykladowy.sh"
mvn -B -ntp -o verify | grep -E 'Tests run:|BUILD'
java -Xmx64m -cp target/kalkulator-1.0.jar pl.danaco.Kalkulator
# limit: 300
# oczekiwane: Tests run: 1, Failures: 0, Errors: 0, Skipped: 0
# oczekiwane: BUILD SUCCESS
# oczekiwane: suma 5
```

Test, który nie przechodzi: kod 1 i wiersz z oczekiwaną i otrzymaną wartością. Szczegóły
każdego testu leżą w `target/surefire-reports/`:

```bash przepis
sh "$SKILL_DIR/scripts/projekt-przykladowy.sh"
sed -i 's/assertEquals(5,/assertEquals(6,/' src/test/java/pl/danaco/KalkulatorTest.java
mvn -B -ntp -o test > budowa.log 2>&1 || echo "kod=$?"
grep -m1 'expected:' budowa.log
ls target/surefire-reports | grep -c KalkulatorTest
# limit: 300
# oczekiwane: kod=1
# oczekiwane: expected: <6> but was: <5>
```

Drzewo zależności — skąd przyszła biblioteka i w jakiej wersji:

```bash przepis
sh "$SKILL_DIR/scripts/projekt-przykladowy.sh"
mvn -B -ntp -o dependency:tree | grep -E 'junit-(jupiter-engine|platform-engine)'
# limit: 300
# oczekiwane: \- org.junit.jupiter:junit-jupiter-engine:jar:5.11.0:test
# oczekiwane: org.junit.platform:junit-platform-engine:jar:1.11.0:test
```

Offline nie pobierze niczego nowego — brakująca wersja kończy się kodem 1 z jasnym komunikatem.
Wtedy zbuduj raz bez `-o` (z siecią); pobrane artefakty trafią do wspólnego repozytorium:

```bash przepis
sh "$SKILL_DIR/scripts/projekt-przykladowy.sh"
sed -i 's#<version>5.11.0</version>#<version>5.99.0</version>#' pom.xml
mvn -B -ntp -o test > budowa.log 2>&1 || echo "kod=$?"
grep -m1 -o 'in offline mode and the artifact [^ ]*' budowa.log
# limit: 300
# oczekiwane: kod=1
# oczekiwane: in offline mode and the artifact org.junit.jupiter:junit-jupiter-api:jar:5.99.0
```

## Pułapki

- **Własne `MAVEN_OPTS` bez `-Dmaven.repo.local`** przenosi repozytorium do `~/.m2` i budowa pada
  na braku prawa zapisu — dopisuj swoje opcje do istniejących: `MAVEN_OPTS="$MAVEN_OPTS -Xmx1g"`.
- **Kod 0 nie znaczy, że testy przeszły**, jeśli ktoś dał `-DskipTests` albo
  `-Dmaven.test.failure.ignore=true` — sprawdzaj wiersz `Tests run:`.
- **Pamięć**: Maven to JVM z domyślną stertą 30 GB, a surefire uruchamia osobną JVM na testy —
  w dużych projektach `MAVEN_OPTS="$MAVEN_OPTS -Xmx1g"` i `-DargLine=-Xmx512m`.
- **Wrapper `./mvnw`** w projekcie pobiera własną wersję Mavena z sieci; na serwerze używaj `mvn`
  (3.9.12), chyba że projekt wymaga innej wersji.
- **Wspólne repozytorium** zapisują konta z grupy `danaco-programs-users-access`; w piaskownicy Nexusa nakładka
  przełącza się na prywatne repozytorium konta z wspólnym tylko do odczytu.
- Pierwsza budowa nowego projektu z siecią pobiera dziesiątki MB; kolejne są offline-gotowe.

## Kiedy nie mvn

- Projekt z `build.gradle` / `build.gradle.kts` — `gradle`.
- Pojedyncze pliki bez zależności — `javac` i `java`.
- Automatyczne refaktoryzacje i migracje wersji (Spring Boot, JUnit 4 → 5) — `openrewrite`.
- Analiza jakości — `pmd`, `spotbugs`, `checkstyle`; Sonar — `sonar-scanner`.

## Pliki paczki

- `scripts/projekt-przykladowy.sh` — tworzy w bieżącym katalogu projekt `kalkulator` (pom.xml,
  klasa i test JUnit 5) budujący się offline; użyj w przepisach i do prób celów Maven.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mvn` · danaco-id-0790 · plik `SKILL.md`
