---
skill: openrewrite
danaco-id: danaco-id-0809
program: openrewrite
plik: references/przepisy-java.md
temat: "Przepisy OpenRewrite dla Javy: nazwy, etapy migracji i własne zestawy"
---

# Przepisy OpenRewrite dla Javy: nazwy, etapy migracji i własne zestawy

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz przepis do migracji wersji Javy, Spring Boot albo JUnit, gdy chcesz złożyć własny zestaw przepisów w `rewrite.yml` albo gdy nie wiesz, jak znaleźć nazwę przepisu w
zainstalowanych katalogach (`rewrite-static-analysis`, `rewrite-migrate-java` 3.42.1, `rewrite-spring` 6.37.1).

## Spis treści

- Jak działa nakładka
- Wybór przepisu
- Etapy dużych migracji
- Własny zestaw w rewrite.yml
- Gradle i inne języki

## Jak działa nakładka

`openrewrite` to nakładka na `mvn … org.openrewrite.maven:rewrite-maven-plugin:6.46.1:<cel>`. Pierwszy argument to cel wtyczki (`dryRun` domyślnie, `run`, `discover`, `help`), reszta trafia do Mavena.
`--version` i `--help` nie działają (Maven bierze je za nazwę celu); pomoc daje `openrewrite help`. Repozytorium Mavena to wspólne `/danaco-nexus/danaco-cache/packages/maven`, pamięć POM leży w
`/danaco-nexus/danaco-cache/accounts/<konto>/rewrite-cache`. Sieć działa bezpośrednio. Przepisy dołączone: analiza statyczna, migracje Javy, Spring, testowanie, GitHub Actions.

## Wybór przepisu

```bash
openrewrite discover > przepisy.txt
grep -E 'migrate\.UpgradeToJava|boot3\.UpgradeSpringBoot|junit5\.JUnit4to5' przepisy.txt
```

`discover` wypisuje nazwy przepisów (w instalacji około 2000). Najczęstsze:

| Cel | Przepis |
|---|---|
| Java 8 do 11, do 17, do 21 | `org.openrewrite.java.migrate.Java8toJava11`, `…UpgradeToJava17`, `…UpgradeToJava21` |
| Spring Boot po jednej wersji | `org.openrewrite.java.spring.boot3.UpgradeSpringBoot_3_0` … `_3_5` |
| JUnit 4 do 5 | `org.openrewrite.java.testing.junit5.JUnit4to5Migration` |
| porządki analizy statycznej (zestaw) | `org.openrewrite.staticanalysis.CommonStaticAnalysis` |
| pojedyncze porządki | `…staticanalysis.SimplifyBooleanExpression`, `…UseDiamondOperator`, `…SimplifyBooleanReturn`, `…PrimitiveWrapperClassConstructorToValueOf` |
| importy i format | `org.openrewrite.java.RemoveUnusedImports`, `org.openrewrite.java.format.AutoFormat` |

Stary pakiet `org.openrewrite.java.cleanup.*` nie istnieje (`Recipe(s) not found … Did you mean: …`); używaj `org.openrewrite.staticanalysis.*`. Przepisy `org.openrewrite.java.security.*` nie są zainstalowane;
dla GitHub Actions są `org.openrewrite.github.security.*`.

## Etapy dużych migracji

Duża migracja idzie etapami, z kompilacją, testami i osobnym commitem po każdym: Java 8 do 11, potem 11 do 17, dopiero potem 21. Jeden przepis „od razu do 21” daje łatkę, której nikt nie przejrzy.
Frameworki po jednej wersji pobocznej (`UpgradeSpringBoot_3_0`, potem `_3_1`, …). `AutoFormat` w osobnym commicie, bo zmienia setki plików.

## Własny zestaw w rewrite.yml

Plik `rewrite.yml` w katalogu projektu jest czytany domyślnie. Wzór: `assets/rewrite-porzadki.yml` (trzy przepisy analizy statycznej pod nazwą `pl.danaco.Porzadki`):

```bash
cp $SKILL_DIR/assets/rewrite-porzadki.yml rewrite.yml
openrewrite dryRun -Drewrite.activeRecipes=pl.danaco.Porzadki
```

Taki plik to właściwy sposób na standardowy zestaw sprzątania stosowany powtarzalnie w wielu projektach, bez pisania kodu Javy.

## Gradle i inne języki

Nakładka obsługuje tylko Maven: projekty Gradle wymagają wtyczki `org.openrewrite.rewrite` w `build.gradle`. Kotlin nie ma automatu (`detekt` wskazuje, zmiany ręcznie), Python naprawia `ruff --fix`,
JS i TS migruje `jscodeshift`, proste wzorce w dowolnym języku `ast-grep`, rename jednego symbolu serwer języka (`gopls rename`, `jdtls`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openrewrite` · danaco-id-0809 · plik `references/przepisy-java.md`
