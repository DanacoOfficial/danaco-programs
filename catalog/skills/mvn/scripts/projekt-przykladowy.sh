#!/bin/sh
# skill: mvn
# danaco-id: danaco-id-0790
# program: mvn
# plik: scripts/projekt-przykladowy.sh
# Tworzy w bieżącym katalogu projekt Maven kalkulator: pom.xml (Java 21, JUnit 5.11.0, surefire 3.3.0),
# klasę pl.danaco.Kalkulator i test KalkulatorTest. Zależności i wtyczki są we wspólnym repozytorium
# /danaco-nexus/danaco-cache/packages/maven, więc projekt buduje się offline (mvn -o).
set -eu
mkdir -p src/main/java/pl/danaco src/test/java/pl/danaco
cat > pom.xml <<'XML'
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>pl.danaco</groupId>
  <artifactId>kalkulator</artifactId>
  <version>1.0</version>
  <properties>
    <maven.compiler.release>21</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
  <dependencies>
    <dependency>
      <groupId>org.junit.jupiter</groupId>
      <artifactId>junit-jupiter-api</artifactId>
      <version>5.11.0</version>
      <scope>test</scope>
    </dependency>
    <dependency>
      <groupId>org.junit.jupiter</groupId>
      <artifactId>junit-jupiter-engine</artifactId>
      <version>5.11.0</version>
      <scope>test</scope>
    </dependency>
  </dependencies>
  <build>
    <plugins>
      <plugin>
        <artifactId>maven-surefire-plugin</artifactId>
        <version>3.3.0</version>
      </plugin>
    </plugins>
  </build>
</project>
XML
cat > src/main/java/pl/danaco/Kalkulator.java <<'JAVA'
package pl.danaco;
public class Kalkulator {
    public static int dodaj(int a, int b) { return a + b; }
    public static void main(String[] a) { System.out.println("suma " + dodaj(2, 3)); }
}
JAVA
cat > src/test/java/pl/danaco/KalkulatorTest.java <<'JAVA'
package pl.danaco;
import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;
class KalkulatorTest {
    @Test void dodaje() { assertEquals(5, Kalkulator.dodaj(2, 3)); }
}
JAVA
echo "utworzono projekt kalkulator"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mvn` · danaco-id-0790 · plik `scripts/projekt-przykladowy.sh`
