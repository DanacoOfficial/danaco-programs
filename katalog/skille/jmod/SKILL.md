---
name: jmod
description: "Tworzy i czyta pliki JMOD (JDK 21): moduł JPMS spakowany razem z bibliotekami natywnymi, poleceniami, plikami konfiguracji, nagłówkami i informacjami prawnymi, które jlink rozmieszcza w budowanym runtime; polecenia create, list, describe, extract, hash. Używaj, gdy pada „jmod”, „plik .jmod”, „moduł z biblioteką natywną do jlink”, „opis modułu JDK”, „jakie pakiety eksportuje moduł”, „własny runtime z konfiguracją”, także przy błędach „in the unnamed package” i „module-info.class not found”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jmod, JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0752
  program: jmod
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jmod — moduły JMOD dla jlink

JMOD to format **budowy**, nie uruchamiania: `java` nie wczyta pliku `.jmod`, czyta go tylko `jlink`.
Ma sens, gdy moduł niesie coś poza klasami — biblioteki natywne (`--libs`), polecenia (`--cmds`),
konfigurację (`--config`), nagłówki, strony man, informacje prawne. Sam kod modułu `jlink` przyjmie też
z katalogu klas albo modularnego JAR.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jmod` → `kod/java/jdk-21/bin/jmod` (Temurin 21.0.12.1) |
| moduły JDK | `/danaco-nexus/danaco-programs/kod/java/jdk-21/jmods` — 69 plików `.jmod` |
| kody wyjścia | 0 sukces, 4 błąd tworzenia (np. pakiet domyślny), 1 i 2 błędy użycia |

## Przepisy

### Moduł z konfiguracją → JMOD → runtime z jlink

```bash przepis
sh "$SKILL_DIR/scripts/modul-raport.sh" > /dev/null
jmod create --class-path mod --main-class pl.danaco.raport.Main --module-version 1.2 --config conf raport.jmod
jmod list raport.jmod
jlink --module-path raport.jmod --add-modules pl.danaco.raport --launcher raport=pl.danaco.raport \
  --strip-debug --no-header-files --no-man-pages --output rt
rt/bin/raport
ls rt/conf | grep raport
# oczekiwane: classes/module-info.class
# oczekiwane: conf/raport.properties
# oczekiwane: raport OK
# oczekiwane: raport.properties
```

Plik z `--config` trafia do `rt/conf/` — tam, gdzie administrator szuka ustawień runtime. `--launcher`
tworzy skrypt `rt/bin/raport`; JDK w runtime nie jest potrzebne na maszynie docelowej.

### Opis modułu: własnego i z JDK

```bash przepis
sh "$SKILL_DIR/scripts/modul-raport.sh" > /dev/null
jmod create --class-path mod --main-class pl.danaco.raport.Main --module-version 1.2 raport.jmod
jmod describe raport.jmod
jmod describe /danaco-nexus/danaco-programs/kod/java/jdk-21/jmods/java.sql.jmod | head -5
# oczekiwane: pl.danaco.raport@1.2
# oczekiwane: main-class pl.danaco.raport.Main
# oczekiwane: java.sql@21.0.12.1
# oczekiwane: requires java.logging transitive
```

`describe` pokazuje eksporty, zależności (`requires … transitive` oznacza, że użytkownik `java.sql` widzi
też `java.logging`), klasę główną i wersję.

### Typowe błędy tworzenia

```bash przepis
mkdir -p bez/k
printf 'public class A {}\n' > bez/A.java && javac -d bez/k bez/A.java
jmod create --class-path bez/k a.jmod 2>&1 | head -1 || true
sh "$SKILL_DIR/scripts/modul-raport.sh" > /dev/null
jmod create --class-path mod raport.jmod
jmod create --class-path mod raport.jmod 2>&1 | head -1 || true
# oczekiwane: A.class in the unnamed package
# oczekiwane: Error: file already exists: raport.jmod
```

`create` wymaga `module-info.class` i klas w nazwanych pakietach, a pliku docelowego nie nadpisuje —
przed ponownym utworzeniem usuń go (`rm raport.jmod`).

## Polecenia i opcje

| Polecenie / opcja | Kiedy |
|---|---|
| `create --class-path KLASY PLIK.jmod` | nowy moduł; dodatkowo `--libs`, `--cmds`, `--config`, `--header-files`, `--legal-notices`, `--man-pages` |
| `--main-class`, `--module-version`, `--target-platform` | metadane zapisywane w `module-info` |
| `list`, `describe`, `extract --dir KAT` | zawartość, opis, wypakowanie |
| `hash --module-path … --hash-modules REGEX` | zapis skrótów modułów zależnych (wiązanie wersji) |
| `--date`, `--compress` | powtarzalne znaczniki czasu, kompresja |

## Pułapki

- **`java -p raport.jmod` nie działa** („JMOD format not supported at execution time”) — JMOD jest tylko dla `jlink`; do uruchamiania używaj modularnego JAR.
- **Pakiet domyślny i brak `module-info`** — kod 4, komunikat „in the unnamed package” albo
  „module-info.class not found”.
- **Biblioteki natywne** w `--libs` muszą pasować do platformy runtime (`--target-platform linux-amd64`).
- **Wyniki budowy** (`*.jmod`, `rt/`) trzymaj w katalogu projektu albo `$TMPDIR`; runtime zajmuje kilkadziesiąt MB.

## Kiedy nie jmod

- moduł bez plików natywnych i konfiguracji — modularny JAR (`jar --create … --main-class`);
- budowa runtime — `jlink`; zawartość gotowego runtime — `jimage`;
- moduły potrzebne aplikacji niemodularnej — `jdeps --print-module-deps`; instalator — `jpackage`.

## Pliki paczki

- `scripts/modul-raport.sh` — zakłada i kompiluje moduł `pl.danaco.raport` z plikiem konfiguracji;
  używaj do prób `create`, `describe` i `jlink`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jmod` · danaco-id-0752 · plik `SKILL.md`
