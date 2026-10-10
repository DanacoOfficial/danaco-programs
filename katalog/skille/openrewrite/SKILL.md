---
name: openrewrite
description: "OpenRewrite (rewrite-maven-plugin 6.46.1, Java 21) automatycznie refaktoryzuje i migruje projekty Maven gotowymi przepisami: Java 8 do 11, 17 i 21, Spring Boot 3.x, JUnit 4 do 5, porządki analizy statycznej i własne zestawy w rewrite.yml. Polecenie openrewrite dryRun pokazuje łatkę bez zmian, run zapisuje je w plikach. Paczka daje skrypt refaktor-java.sh (czysty git, kompilacja przed i po, podsumowanie łatki, sprawdzenie idempotencji), projekt próbny i wzorzec zestawu. Używaj przy zmigruj projekt Javy na 21, zamień JUnit 4 na 5, zaktualizuj Spring Boot, posprzątaj kod Javy automatycznie. Proste wzorce w wielu językach to ast-grep, analizę bez zmian prowadzi pmd i spotbugs."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (mvn i JDK 21 w nakładce); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0809
  program: openrewrite
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "rewrite-maven-plugin 6.46.1"
---

# openrewrite

OpenRewrite zmienia kod na drzewie składni z rozumieniem typów i zależności, więc przepisy migrują też `pom.xml`. `openrewrite` to nakładka na rewrite-maven-plugin: pierwszy argument to cel (`dryRun`, `run`,
`discover`, `help`), reszta trafia do Mavena. Opłaca się przy zmianach systematycznych (cały projekt, wiele modułów, setki wystąpień); jedną zmianę w kilku miejscach szybciej zrobi `ast-grep` albo rename
w serwerze języka.

## Kiedy openrewrite, a kiedy inny program

| Zmiana | Wybór |
|---|---|
| migracja wersji Javy, Spring Boot, JUnit, porządki w projekcie Maven | `openrewrite` (gotowy przepis) |
| prosty wzorzec i zamiennik w dowolnym języku | `ast-grep`, `comby` |
| zmiana nazwy jednego symbolu | serwer języka (`jdtls`, `gopls rename`) |
| JS i TS z logiką | `jscodeshift` |
| Python | `ruff --fix` |
| sama analiza bez zmian | `pmd`, `spotbugs` |
| projekt Gradle | wtyczka `org.openrewrite.rewrite` w `build.gradle`; nakładka obsługuje tylko Maven |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `openrewrite CEL -Drewrite.activeRecipes=PRZEPIS` w katalogu z `pom.xml` |
| wtyczka | rewrite-maven-plugin 6.46.1; katalogi przepisów: `rewrite-static-analysis`, `rewrite-migrate-java` 3.42.1, `rewrite-spring` 6.37.1 |
| `--version`, `--help` | nie działają (Maven bierze je za cel); pomoc: `openrewrite help` |
| przepisy | `openrewrite discover` wypisuje ponad 3000 wierszy z nazwami (około 2000 przepisów) w 6 s |
| czas | dryRun zestawu analizy statycznej 8–13 s, pełna procedura ze skryptem około 40 s |
| łatka | `target/rewrite/rewrite.patch` |
| pamięć POM | `/danaco-nexus/danaco-cache/konta/<konto>/rewrite-cache` (nakładka) |

## Procedura bezpiecznej refaktoryzacji

Czysty git na osobnej gałęzi, kompilacja i testy przechodzą przed zmianą, podgląd (`dryRun`) i przegląd semantyki łatki, `run`, kompilacja, testy i formater, na końcu idempotencja (drugie `dryRun` bez zmian).
Zmiana automatyczna to osobny commit. `scripts/refaktor-java.sh PRZEPIS` wykonuje wszystkie kroki poza testami projektu i przeglądem semantyki, który zostaje po stronie recenzenta.

## Przepisy

Wszystkie przepisy pracują na kopii projektu próbnego z `assets/projekt-probny` (Maven, Java 21, klasa z kilkoma wzorcami do uporządkowania).

### Pełna procedura jednym skryptem

```bash przepis
# limit: 300
cp -r $SKILL_DIR/assets/projekt-probny/. .
git init -q . && git add -A && git -c user.email=a@example.com -c user.name=a commit -qm start
$SKILL_DIR/scripts/refaktor-java.sh org.openrewrite.staticanalysis.CommonStaticAnalysis
# oczekiwane: kompilacja przed: OK
# oczekiwane: łatka: 1 plików
# oczekiwane: kompilacja po: OK
# oczekiwane: idempotencja: OK
```

Przepis `CommonStaticAnalysis` zamienia w próbie `new ArrayList<String>()` na `new ArrayList<>()`, pętlę if-else na `return wpisy.isEmpty()` i `new Integer(…)` na `Integer.valueOf(…)`; łatka +5 −8 wierszy.
Podgląd bez zapisu: `refaktor-java.sh PRZEPIS -n`.

### Nazwa przepisu z katalogu

```bash przepis
openrewrite discover > przepisy.txt 2>&1
grep -c "org.openrewrite.java.migrate.UpgradeToJava21" przepisy.txt
grep -m1 -o "org.openrewrite.java.spring.boot3.UpgradeSpringBoot_3_5" przepisy.txt
grep -m1 -o "org.openrewrite.java.testing.junit5.JUnit4to5Migration" przepisy.txt
# oczekiwane: org.openrewrite.java.spring.boot3.UpgradeSpringBoot_3_5
# oczekiwane: org.openrewrite.java.testing.junit5.JUnit4to5Migration
```

Stary pakiet `org.openrewrite.java.cleanup.*` nie istnieje; używaj `org.openrewrite.staticanalysis.*`. Nazwy i etapy migracji: `references/przepisy-java.md`.

### Własny zestaw przepisów w rewrite.yml

```bash przepis
# limit: 300
cp -r $SKILL_DIR/assets/projekt-probny/. .
cp $SKILL_DIR/assets/rewrite-porzadki.yml rewrite.yml
openrewrite dryRun -Drewrite.activeRecipes=pl.danaco.Porzadki 2>&1 | grep -o "BUILD SUCCESS"
grep -c 'ArrayList<>' target/rewrite/rewrite.patch
# oczekiwane: BUILD SUCCESS
# oczekiwane: 1
```

Plik `rewrite.yml` w katalogu projektu jest czytany domyślnie; zestaw łączy `UseDiamondOperator`, `SimplifyBooleanReturn` i `PrimitiveWrapperClassConstructorToValueOf`.

### Błędna nazwa przepisu

```bash przepis
# limit: 300
cp -r $SKILL_DIR/assets/projekt-probny/. .
git init -q . && git add -A && git -c user.email=a@example.com -c user.name=a commit -qm start
$SKILL_DIR/scripts/refaktor-java.sh org.openrewrite.java.cleanup.Nic > "$TMPDIR/wynik.txt" 2>&1 || echo "kod=$?"
grep -o "nie ma przepisu" "$TMPDIR/wynik.txt"
# oczekiwane: kod=4
# oczekiwane: nie ma przepisu
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `run` zmienia pliki w miejscu | brak podglądu | zawsze `dryRun` i przegląd `target/rewrite/rewrite.patch`, osobny commit |
| `openrewrite --help` daje BUILD FAILURE | flaga traktowana jak cel | `openrewrite help` |
| działa tylko w katalogu z `pom.xml` | nakładka obsługuje Maven | Gradle przez wtyczkę w `build.gradle` |
| `Recipe(s) not found` | stara albo błędna nazwa | `openrewrite discover`, `org.openrewrite.staticanalysis.*` |
| testy padają po zmianie | przepis zmienił zachowanie (null, `final`) | przegląd łatki wg `references/semantyka-i-bledy.md` |
| drugie uruchomienie nadal zmienia kod | przepis nieidempotentny | zgłoś, nie stosuj powtórnie |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/refaktor-java.sh` | każda refaktoryzacja projektu Maven: kontrola git, kompilacja przed i po, podsumowanie łatki, idempotencja, `-n` tylko podgląd |
| `assets/projekt-probny/pom.xml` | projekt Maven (Java 21) do prób przepisów bez ryzyka dla prawdziwego kodu |
| `assets/projekt-probny/src/main/java/pl/danaco/Zamowienia.java` | klasa z wzorcami do uporządkowania (rozwlekłe `new ArrayList<String>()`, if-else zwracający boolean, `new Integer`) |
| `assets/rewrite-porzadki.yml` | wzór własnego zestawu przepisów w `rewrite.yml` |
| `references/przepisy-java.md` | nazwy przepisów, etapy migracji Javy i frameworków, `rewrite.yml`, Gradle i inne języki |
| `references/semantyka-i-bledy.md` | przegląd zmian semantycznych w łatce, procedura, tabela błędów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openrewrite` · danaco-id-0809 · plik `SKILL.md`
