---
name: jdeps
description: "Analizuje zależności skompilowanych klas i archiwów JAR: od jakich pakietów, bibliotek i modułów JDK zależą, których modułów potrzebuje okrojony runtime jlink (--print-module-deps), czy używają wewnętrznego API JDK zagrożonego przy migracji (--jdk-internals), generuje module-info.java i grafy DOT (jdeps z JDK 21.0.12.1 Temurin). Używaj zawsze, gdy pada „jakie moduły do jlink”, „migracja na nowszą Javę”, „sun.misc w kodzie”, „od czego zależy ten JAR”, „zrób module-info”, „graf zależności pakietów Java”, także gdy użytkownik nie wymienia jdeps."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jdeps, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0744
  program: jdeps
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jdeps — zależności klas Javy

`jdeps` czyta pliki `.class` (katalog albo JAR) i wypisuje, do czego się odwołują: inne pakiety
tego samego archiwum, biblioteki z `--class-path` i moduły JDK. Działa na skompilowanym kodzie,
więc analizuje też biblioteki bez źródeł.

## Tryby

| Zadanie | Polecenie |
|---|---|
| moduły JDK do `jlink --add-modules` | `jdeps --print-module-deps --ignore-missing-deps app.jar` |
| zależności JAR na poziomie archiwów i modułów | `jdeps -summary app.jar` |
| zależności między pakietami | `jdeps -verbose:package app.jar` |
| zależności klas | `jdeps -verbose:class app.jar` |
| użycie wewnętrznego API JDK z zamiennikami | `jdeps --jdk-internals app.jar` |
| szkic `module-info.java` | `jdeps --generate-module-info katalog app.jar` |
| graf do Graphviz | `jdeps --dot-output katalog app.jar` (potem `dot -Tsvg`) |
| z bibliotekami | dodaj `--class-path 'lib/*'`; JAR wielowydaniowy: `--multi-release 21` |

## Przepisy

Przepisy budują `app.jar` skryptem `scripts/aplikacja-przykladowa.sh`: pakiet `pl.danaco.app`
loguje przez `java.logging`, odwołuje się do `sun.misc.Unsafe` i zależy od `pl.danaco.dane`
(JDBC z `java.sql`).

Moduły dla okrojonego runtime i od razu budowa `jlink` z tej listy. `java.logging` nie pojawia
się na liście, bo `java.sql` wymaga go przechodnio — `jlink` i tak go dołączy:

```bash przepis
sh "$SKILL_DIR/scripts/aplikacja-przykladowa.sh"
moduly=$(jdeps --print-module-deps --ignore-missing-deps app.jar)
echo "moduły: $moduly"
jlink --add-modules "$moduly" --strip-debug --no-header-files --no-man-pages --output runtime
runtime/bin/java --list-modules | grep -c '^java.logging'
runtime/bin/java -Xmx64m -jar app.jar 2>/dev/null
# limit: 300
# oczekiwane: moduły: java.base,java.sql,jdk.unsupported
# oczekiwane: 1
# oczekiwane: sterowniki JDBC: 0
```

Przed migracją na nowszą Javę: wewnętrzne API JDK z sugerowanym zamiennikiem oraz zależności
między pakietami:

```bash przepis
sh "$SKILL_DIR/scripts/aplikacja-przykladowa.sh"
jdeps --jdk-internals app.jar
jdeps -verbose:package app.jar | grep 'pl.danaco.app ' | grep -E 'pl.danaco.dane|sun.misc'
# oczekiwane: pl.danaco.app.Main                                 -> sun.misc.Unsafe
# oczekiwane: See https://openjdk.org/jeps/260
# oczekiwane: -> pl.danaco.dane
# oczekiwane: JDK internal API (jdk.unsupported)
```

Szkic deklaracji modułu i graf DOT:

```bash przepis
sh "$SKILL_DIR/scripts/aplikacja-przykladowa.sh"
jdeps --generate-module-info mi app.jar
cat mi/app/module-info.java
jdeps --dot-output graf app.jar && ls graf
# oczekiwane: requires java.sql;
# oczekiwane: exports pl.danaco.dane;
# oczekiwane: summary.dot
```

Brakująca biblioteka przerywa analizę (kod 1). `--ignore-missing-deps` ją pomija — wtedy lista
modułów może być niepełna, jeśli to biblioteka wymaga dodatkowych modułów; lepiej podać ją
w `--class-path`:

```bash przepis
mkdir -p src/pl/uz src/pl/lib
echo 'package pl.lib; public class Lib { public static String s() { return "x"; } }' > src/pl/lib/Lib.java
echo 'package pl.uz; public class Uz { public static void main(String[] a) { System.out.println(pl.lib.Lib.s()); } }' > src/pl/uz/Uz.java
javac -d k src/pl/lib/Lib.java src/pl/uz/Uz.java
jar --create --file uz.jar -C k pl/uz && jar --create --file lib.jar -C k pl/lib
jdeps --print-module-deps uz.jar || echo "bez biblioteki: kod $?"
jdeps -summary --class-path lib.jar uz.jar
# oczekiwane: Missing dependencies
# oczekiwane: bez biblioteki: kod 1
# oczekiwane: uz.jar -> lib.jar
```

## Pułapki

- **Refleksja, `ServiceLoader` i ładowanie klas po nazwie** są niewidoczne dla jdeps. Runtime
  z `jlink` może wtedy rzucić `ClassNotFoundException` dopiero w działaniu — przetestuj aplikację
  na okrojonym runtime (typowo brakuje `jdk.crypto.ec` dla TLS, `jdk.localedata` dla polskich
  nazw miesięcy, `java.naming`).
- **`--ignore-missing-deps`** ucisza brak bibliotek; dla pełnej listy podawaj `--class-path`.
- **JAR wielowydaniowy** bez `--multi-release 21` kończy się błędem.
- **`--generate-module-info`** to szkic: `exports` obejmuje wszystkie pakiety — zawęź do API
  publicznego przed użyciem.
- Wynikowe katalogi (`mi`, `graf`) nie mogą już zawierać pliku o tej samej nazwie — generuj
  do nowego katalogu w projekcie albo `$TMPDIR`.

## Kiedy nie jdeps

- Zawartość i sygnatury klas — `javap`; przestarzałe API do usunięcia — `jdeprscan`.
- Drzewo zależności Maven/Gradle (wersje artefaktów) — `mvn dependency:tree`, `gradle dependencies`.
- Zależności modułów JavaScript/TypeScript — `madge`, `depcruise`; Pythona — `pydeps`.

## Pliki paczki

- `scripts/aplikacja-przykladowa.sh` — buduje w bieżącym katalogu `app.jar` z dwoma pakietami,
  zależnością od `java.sql`, `java.logging` i wewnętrznego `sun.misc.Unsafe`; użyj w przepisach
  i do prób opcji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jdeps` · danaco-id-0744 · plik `SKILL.md`
