---
name: jar
description: "Tworzy, listuje, rozpakowuje, aktualizuje i sprawdza archiwa JAR narzędziem jar z JDK 21 (Temurin 21.0.12.1): wykonywalny JAR z Main-Class, zasoby, własny manifest z Class-Path, JAR wielowydaniowy (--release) z kontrolą zgodności API, powtarzalne archiwa (--date), opis modułu. Używaj zawsze, gdy trzeba spakować skompilowane klasy, zrobić „uruchamialny jar”, dodać plik do istniejącego archiwum, zajrzeć do JAR-a albo jego manifestu, zbudować jeden JAR dla Javy 11 i 21; także gdy pada „no main manifest attribute”, „spakuj klasy”, „co jest w tym jarze”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jar, JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0734
  program: jar
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jar — archiwa JAR (JDK 21)

`jar` 21.0.12.1 z `/danaco-nexus/danaco-programs/kod/java/jdk-21`. JAR to ZIP z katalogiem
`META-INF/` (manifest, podpisy, warianty dla wersji Javy). Polecenie ma dwa zapisy opcji: długi
(`--create --file`) i krótki w stylu tar (`cf`, `tf`, `xf`); w skryptach używaj długiego — jest
czytelny i ma pełną kontrolę błędów.

## Tryby

| Zadanie | Polecenie |
|---|---|
| nowy wykonywalny JAR | `jar --create --file app.jar --main-class pl.danaco.Main -C klasy .` |
| dodanie lub podmiana pliku | `jar --update --file app.jar komunikat.txt` |
| zawartość | `jar --list --file app.jar` (`--verbose` z rozmiarami i datami) |
| rozpakowanie (całość albo wybrane wpisy) | `jar --extract --file app.jar META-INF/MANIFEST.MF` (`--dir` wskazuje cel) |
| własne wpisy manifestu | `jar --create --file app.jar --manifest dodatki.mf …` |
| JAR wielowydaniowy | `jar --create --file mr.jar -C k11 . --release 21 -C k21 .` |
| kontrola spójności | `jar --validate --file mr.jar` |
| opis modułu (także automatycznego) | `jar --describe-module --file app.jar` |

`-C katalog .` zmienia katalog przed dodaniem plików. Bez niego ścieżki w archiwum zaczynają się
od nazwy katalogu klas (`klasy/pl/danaco/Main.class`) i JVM nie znajdzie klas.

## Przepisy

Skrypt `scripts/zrodla-przykladowe.sh` tworzy w bieżącym katalogu źródła używane w przepisach.

Wykonywalny JAR, dodanie zasobu do gotowego archiwum, lista wpisów i manifest:

```bash przepis
bash "$SKILL_DIR/scripts/zrodla-przykladowe.sh"
javac -d klasy src/pl/danaco/Main.java
jar --create --file app.jar --main-class pl.danaco.Main -C klasy .
java -Xmx64m -jar app.jar
echo 'Witaj z zasobu' > komunikat.txt && jar --update --file app.jar komunikat.txt
java -Xmx64m -jar app.jar && jar --list --file app.jar
jar --extract --file app.jar META-INF/MANIFEST.MF && cat META-INF/MANIFEST.MF
# oczekiwane: brak zasobu
# oczekiwane: Witaj z zasobu
# oczekiwane: komunikat.txt
# oczekiwane: Main-Class: pl.danaco.Main
```

JAR wielowydaniowy: klasy bazowe dla Javy 11, wariant w `META-INF/versions/21/` dla Javy 21.
`jar` odrzuca wariant o innym publicznym API niż bazowy i usuwa wtedy archiwum:

```bash przepis
bash "$SKILL_DIR/scripts/zrodla-przykladowe.sh"
javac --release 11 -d k11 mr/baza/pl/danaco/Wersja.java
javac --release 21 -d k21 mr/v21/pl/danaco/Wersja.java
jar --create --file mr.jar --main-class pl.danaco.Wersja -C k11 . --release 21 -C k21 .
java -Xmx64m -jar mr.jar
java -Xmx64m -Djdk.util.jar.version=17 -jar mr.jar
jar --validate --file mr.jar && echo "mr.jar spójny"
javac --release 21 -d k21b mr/v21-zmiana/pl/danaco/Wersja.java
jar --create --file zly.jar -C k11 . --release 21 -C k21b . || echo "odrzucony: kod $?"
# oczekiwane: wariant dla Java 21
# oczekiwane: wariant bazowy (Java 11)
# oczekiwane: mr.jar spójny
# oczekiwane: contains a class with different api from earlier version
# oczekiwane: odrzucony: kod 1
```

Biblioteka obok aplikacji: wpis `Class-Path` w manifeście (ścieżki względne wobec położenia JAR-a,
rozdzielane spacją) pozwala uruchomić `java -jar` bez `-cp`:

```bash przepis
bash "$SKILL_DIR/scripts/zrodla-przykladowe.sh"
javac -d klib lib/pl/danaco/util/Tekst.java && mkdir -p dist/lib
jar --create --file dist/lib/tekst.jar -C klib .
javac -cp dist/lib/tekst.jar -d kapp app/pl/danaco/App.java
printf 'Class-Path: lib/tekst.jar\n' > dodatki.mf
jar --create --file dist/app.jar --manifest dodatki.mf --main-class pl.danaco.App -C kapp .
java -Xmx64m -jar dist/app.jar
# oczekiwane: ZALEŻNOŚĆ Z CLASS-PATH
```

Powtarzalne archiwum: `--date` ustala czas wszystkich wpisów, więc dwie budowy z tych samych klas
dają identyczny plik (porównanie sum kontrolnych w CI, pamięć podręczna budowy):

```bash przepis
bash "$SKILL_DIR/scripts/zrodla-przykladowe.sh"
javac -d klasy src/pl/danaco/Main.java
jar --create --file a.jar --date 2026-01-01T00:00:00Z -C klasy .
sleep 2 && touch klasy/pl/danaco/Main.class
jar --create --file b.jar --date 2026-01-01T00:00:00Z -C klasy .
cmp a.jar b.jar && echo "archiwa identyczne bajt w bajt"
jar --describe-module --file a.jar
# oczekiwane: archiwa identyczne bajt w bajt
# oczekiwane: Derived automatic module
```

## Pułapki

- **`no main manifest attribute`** przy `java -jar` — archiwum bez `Main-Class`; dodaj
  `--main-class` przy `--create` albo `--update`.
- **Ręczny plik manifestu** musi kończyć się znakiem nowego wiersza, inaczej ostatni wpis ginie
  bez komunikatu (dlatego `printf '…\n'`).
- **Brak zależności w środku**: `jar` nie dołącza bibliotek. „Gruby” JAR z zależnościami buduje
  `gradle` (wtyczka shadow) albo `mvn` (assembly, shade); alternatywa to `Class-Path` jak wyżej.
- **`--update` podpisanego JAR-a** unieważnia podpis zmienionych wpisów — podpisuj na końcu
  (`jarsigner`).
- **`--extract` bez `--dir`** rozpakowuje do bieżącego katalogu i nadpisuje pliki o tych samych
  nazwach; rozpakowuj do pustego katalogu w `$TMPDIR`.
- Pamięć: przy archiwach z tysiącami wpisów dodaj `-J-Xmx512m` (domyślna sterta JVM to 30 GB).

## Powiązane programy

- `javac` — klasy do spakowania; `java -jar` — uruchomienie wyniku.
- `jarsigner` — podpis i weryfikacja archiwum; `jdeps` — moduły JDK potrzebne zawartości JAR-a.
- `jpackage` — instalator lub katalog aplikacji z JAR-a i własnym runtime; `jmod` — format
  modułu do `jlink` (z bibliotekami natywnymi i konfiguracją).
- `gradle`, `mvn` — budowa JAR-ów w projektach z zależnościami.

## Pliki paczki

- `scripts/zrodla-przykladowe.sh` — tworzy w bieżącym katalogu źródła do przepisów (aplikacja
  z zasobem, warianty klasy do JAR wielowydaniowego, biblioteka z aplikacją); używaj do prób.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jar` · danaco-id-0734 · plik `SKILL.md`
