---
name: jdtls
description: "Serwer języka Java (Eclipse JDT Language Server 1.61, LSP po stdio): diagnostyka kompilacji bez Mavena i Gradle'a, symbole pliku, przejście do definicji, odwołania, opis typów, import projektów Maven i Gradle, refaktoryzacje dla edytora albo agenta. Wymaga katalogu obszaru roboczego -data; zimny start z indeksowaniem JDK trwa około półtorej minuty, ciepły kilkanaście sekund. Używaj zawsze, gdy pada „jdtls”, „LSP dla Javy”, „gdzie jest zdefiniowana metoda Javy”, „błędy kompilacji Javy bez IDE”, „podłącz agenta albo edytor do projektu Java”, „Eclipse JDT LS”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jdtls); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0745
  program: jdtls
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.61.0"
---

# jdtls — serwer języka Java

jdtls to Eclipse JDT uruchomione jako serwer LSP. Rozumie typy Javy, zgłasza błędy kompilacji
w otwartych plikach, nawiguje po symbolach i importuje projekty Maven i Gradle. Nie ma trybu
„sprawdź i zakończ” — rozmawia się z nim protokołem LSP; do pracy agenta służy
`scripts/lsp-sesja.py`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jdtls` → nakładka `bin/jdtls` (JDK 21) → skrypt Pythona `kod/jdtls/program/bin/jdtls` |
| wersja | `serverInfo`: JDT Language Server (Standard) 1.61.0-SNAPSHOT |
| konfiguracja OSGi | nakładka dopisuje `-configuration $DANACO_KONTO/jdtls/config` (dom zamknięty do zapisu) |
| obszar roboczy | `-data KATALOG` — indeks i stan projektu; osobny katalog na projekt |
| pamięć | uruchamia JVM z `-Xms1G`; dodatkowe opcje `--jvm-arg=-Xmx2g` |
| czas | zimny start z indeksowaniem JDK ok. 90 s, ponowny start na tym samym `-data` ok. 15 s |

Opcje skryptu: `-data`, `--jvm-arg=…`, `--java-executable`, `--[no-]validate-java-version`, `-h`.

## Przepisy

### Diagnostyka, symbole i definicja w pliku Java

```bash przepis
# limit: 600
mkdir -p projekt/src && cd projekt
printf 'public class Faktura {\n    int netto = 100;\n    String opis = netto * 1.23;\n    int brutto() { return pomoc(netto); }\n    static int pomoc(int x) { return x; }\n}\n' > src/Faktura.java
python3 "$SKILL_DIR/scripts/lsp-sesja.py" src/Faktura.java --symbole --definicja 4:27 --diagnostyka \
  --czekaj 40 --limit 300 -- jdtls -data "$PWD/../obszar"
# oczekiwane: serwer: JDT Language Server
# oczekiwane: symbol:   pomoc(int) (rodzaj 6, wiersz 5)
# oczekiwane: definicja: Faktura.java:5:16
# oczekiwane: diagnostyka: 3: Java 16777233 Type mismatch: cannot convert from double to String
```

Pozycje `wiersz:kolumna` liczone od 1. Kod `16777233` to identyfikator problemu JDT (niezgodność
typów). Pliki spoza projektu Maven i Gradle trafiają do „projektu domyślnego” — diagnostyka działa,
ale biblioteki spoza JDK nie są widoczne.

### Ponowny start na tym samym obszarze roboczym

```bash przepis
# limit: 600
mkdir -p projekt/src && cd projekt
printf 'public class A {\n    int x() { return y(); }\n    int y() { return 1; }\n}\n' > src/A.java
python3 "$SKILL_DIR/scripts/lsp-sesja.py" src/A.java --definicja 2:23 --czekaj 5 --limit 300 -- jdtls -data "$PWD/../obszar" > pierwszy.txt
python3 "$SKILL_DIR/scripts/lsp-sesja.py" src/A.java --odwolania 3:9 --czekaj 5 --limit 300 -- jdtls -data "$PWD/../obszar"
grep definicja pierwszy.txt
# oczekiwane: odwołanie: A.java:2:22
# oczekiwane: definicja: A.java:3:9
```

Katalog `-data` musi leżeć poza katalogiem projektu — wewnątrz projektu jdtls traktuje plik jako
„non-project file, only syntax errors are reported” i nie zgłasza błędów typów (sprawdzone 10.10.2026).
Indeks zostaje w katalogu `-data`; dla stałego projektu trzymaj go w pamięci konta
(`$DANACO_KONTO/jdtls/<projekt>`) albo w `$TMPDIR`. Dwie instancje na jednym `-data` blokują się
nawzajem.

### Pomoc i pułapka nieznanej opcji

```bash przepis
# limit: 120
jdtls --help | grep -o '\-data DATA' | head -1
# opcja-spoza-pomocy: --version — celowo nieistniejąca opcja, pokazuje zawieszenie serwera
timeout 20 jdtls --version < /dev/null > log.txt 2>&1 || echo "kod=$?"
# oczekiwane: -data DATA
# oczekiwane: kod=124
```

`jdtls` nie ma `--version`: nieznana opcja nie daje błędu, tylko startuje pełny serwer, który czeka
na wejście bez końca. Każde eksperymentalne wywołanie owijaj w `timeout`.

## Projekty Maven i Gradle

Otwierając plik w katalogu z `pom.xml` albo `build.gradle(.kts)`, jdtls importuje projekt: uruchamia
Maven albo Gradle i pobiera zależności — pierwsza odpowiedź może trwać minuty i wymaga sieci (albo
zależności w pamięci `/danaco-nexus/danaco-cache/packages/maven`, `GRADLE_USER_HOME`). Ustawienia importu
przekazuje klient w `initializationOptions.settings.java` (np. `import.gradle.offline.enabled`).

## Pułapki

- **Brak `-data`** — skrypt wybiera katalog w `~/.cache/jdtls`; podawaj go zawsze jawnie.
- **Zimny start** — klient musi czekać 30–60 s na diagnostykę; krótkie `--czekaj` daje pustą listę.
- **Pamięć** — każda instancja to JVM z `-Xms1G`; nie uruchamiaj kilku naraz i zamykaj sesje.
- **Kotlin** — jdtls go nie rozumie; projekt mieszany obsługują jdtls (Java) i `kotlin-lsp` (Kotlin).

## Kiedy nie jdtls

- sama kompilacja i błędy kompilatora — `javac`, `gradle`, `mvn`;
- reguły jakości i błędy logiczne — `pmd`, `spotbugs`, `infer`; styl — `checkstyle`;
- indeks kodu do wielokrotnych zapytań bez żywego serwera — `scip-java`.

## Pliki paczki

- `scripts/lsp-sesja.py` — klient LSP po stdio: `PLIK [--symbole] [--definicja W:K] [--odwolania W:K]
  [--hover W:K] [--diagnostyka] [--jezyk ID] [--czekaj S] [--limit S] -- POLECENIE`; uruchamiaj w
  katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jdtls` · danaco-id-0745 · plik `SKILL.md`
