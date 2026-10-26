#!/bin/sh
# skill: gradle
# danaco-id: danaco-id-0726
# program: gradle
# plik: scripts/projekt-przykladowy.sh
# Tworzy w bieżącym katalogu projekt Gradle (Kotlin DSL) faktury z wtyczką application i klasą
# pl.danaco.Main, bez zależności zewnętrznych — buduje się z --offline.
set -eu
mkdir -p src/main/java/pl/danaco
echo 'rootProject.name = "faktury"' > settings.gradle.kts
cat > build.gradle.kts <<'KTS'
plugins { application }
java { toolchain { languageVersion = JavaLanguageVersion.of(21) } }
application {
    mainClass = "pl.danaco.Main"
    applicationDefaultJvmArgs = listOf("-Xmx64m")
}
KTS
cat > src/main/java/pl/danaco/Main.java <<'JAVA'
package pl.danaco;
public class Main {
    public static void main(String[] a) { System.out.println("faktury: " + (6 * 7)); }
}
JAVA
echo "utworzono projekt faktury"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gradle` · danaco-id-0726 · plik `scripts/projekt-przykladowy.sh`
