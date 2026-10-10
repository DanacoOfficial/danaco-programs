---
name: jimage
description: "Czyta obraz modułów JDK w formacie jimage (plik lib/modules pełnego JDK 21 albo runtime zbudowanego przez jlink): lista modułów i klas z filtrem glob lub regex, rozmiary i przesunięcia wpisów (--verbose), wypakowanie wybranych klas do katalogu, nagłówek obrazu i weryfikacja klas. Używaj, gdy pada „jimage”, „lib/modules”, „jakie moduły ma ten runtime”, „czy obraz jlink zawiera klasę”, „wyciągnij klasę z JDK”, „sprawdź, czy instalacja JDK nie jest uszkodzona”, także przy kontroli okrojonego runtime przed wydaniem aplikacji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jimage, JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0748
  program: jimage
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jimage — obraz modułów JDK

Od Javy 9 klasy JDK nie leżą w `rt.jar`, tylko w jednym pliku `lib/modules` w formacie jimage. Ten sam
format ma runtime zbudowany przez `jlink`. jimage pozwala go przejrzeć bez uruchamiania JVM.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jimage` → `kod/java/jdk-21/bin/jimage` (Temurin 21.0.12.1) |
| obraz JDK | `/danaco-nexus/danaco-programs/kod/java/jdk-21/lib/modules` — 30 743 wpisy |
| polecenia | `list`, `info`, `extract`, `verify` |

## Przepisy

### Klasa w obrazie JDK i jej wypakowanie

```bash przepis
M=/danaco-nexus/danaco-programs/kod/java/jdk-21/lib/modules
jimage list --include 'regex:.*java/util/List\.class' "$M"
jimage extract --dir wypakowane --include 'glob:/java.base/java/lang/Integer.class' "$M"
find wypakowane -type f
javap -cp wypakowane/java.base java.lang.Integer | head -2
# oczekiwane: Module: java.base
# oczekiwane: java/util/List.class
# oczekiwane: wypakowane/java.base/java/lang/Integer.class
# oczekiwane: public final class java.lang.Integer extends java.lang.Number
```

Wzorzec `--include` dopasowuje ścieżkę z nazwą modułu (`/java.base/java/lang/…`) i wymaga przedrostka
`glob:` albo `regex:`. `extract` bez `--include` wypakowuje cały JDK (30 tys. plików) — zawsze podawaj
filtr i `--dir`.

### Zawartość runtime zbudowanego przez jlink

```bash przepis
jlink --add-modules java.base,java.sql --strip-debug --no-header-files --no-man-pages --output rt
jimage list rt/lib/modules | grep '^Module:'
jimage list --verbose --include 'glob:/java.sql/java/sql/Date.class' rt/lib/modules | tail -1
# oczekiwane: Module: java.base
# oczekiwane: Module: java.sql
# oczekiwane: Module: java.xml
# oczekiwane: java/sql/Date.class
```

`jlink` dołącza zależności przechodnie (`java.sql` ciągnie `java.logging`, `java.xml`,
`java.transaction.xa`). Lista modułów z obrazu odpowiada na pytanie „czemu aplikacja w tym runtime
dostaje `ClassNotFoundException`” bez uruchamiania jej. `--verbose` dokłada przesunięcie, rozmiar
i rozmiar po kompresji (0 = bez kompresji).

### Nagłówek i weryfikacja obrazu

```bash przepis
M=/danaco-nexus/danaco-programs/kod/java/jdk-21/lib/modules
jimage info "$M" | grep 'Resource Count'
jimage verify "$M" && echo "obraz poprawny"
# oczekiwane: Resource Count: 30743
# oczekiwane: obraz poprawny
```

`verify` sprawdza wszystkie klasy (ok. 2 s) i nic nie wypisuje, gdy są poprawne — szybki test, czy
instalacja JDK albo skopiowany runtime nie zostały uszkodzone.

## Pułapki

- **Filtr bez przedrostka** traktowany jest jako glob, a ścieżka zaczyna się od `/moduł/` — wzorzec
  `java/lang/Integer.class` niczego nie znajdzie.
- **`extract` bez `--dir`** zapisuje do bieżącego katalogu; trzymaj wynik w `$TMPDIR`.
- **Format zależy od wersji JDK** — obraz JDK 21 czytaj `jimage` z JDK 21 (systemowe `/usr/bin` ma
  OpenJDK 25).

## Kiedy nie jimage

- zawartość zwykłego JAR — `jar --list`; pliku `.jmod` — `jmod list`;
- moduły potrzebne aplikacji — `jdeps --print-module-deps`; budowa runtime — `jlink`;
- lista modułów uruchomionej JVM — `java --list-modules`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jimage` · danaco-id-0748 · plik `SKILL.md`
