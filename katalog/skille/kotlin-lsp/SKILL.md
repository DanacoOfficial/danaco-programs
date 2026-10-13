---
name: kotlin-lsp
description: "Oficjalny serwer języka Kotlin od JetBrains (kotlin-lsp 263.6379, silnik IntelliJ z własnym JBR, LSP po stdio): symbole pliku, przejście do definicji, opis typów, a w projektach Gradle i Maven także odwołania i diagnostyka kompilatora Kotlin (push i pull), z indeksem w pamięci konta osobno dla każdego katalogu projektu. Używaj zawsze, gdy pada „kotlin-lsp”, „LSP dla Kotlina”, „gdzie jest zdefiniowana funkcja Kotlin”, „diagnostyka projektu Kotlin w edytorze”, „podłącz agenta albo edytor do kodu Kotlin”, „nawigacja po projekcie Android w Kotlinie”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/kotlin-lsp); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0767
  program: kotlin-lsp
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "263.6379.0-EAP"
---

# kotlin-lsp — serwer języka Kotlin

kotlin-lsp to serwer LSP z silnikiem IntelliJ (`intellij-server`). Symbole, definicja i opis działają na
samych plikach `.kt`; odwołania wymagają plików projektu Gradle, a diagnostyka kompilatora pojawia się dopiero, gdy serwer zaimportuje projekt
Gradle albo Maven (zna wtedy JDK i bibliotekę standardową Kotlina). Do pracy agenta służy
`scripts/lsp-sesja.py`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kotlin-lsp` → nakładka `bin/kotlin-lsp` → `kod/kotlin-lsp/program/bin/intellij-server` (własny JBR) |
| wersja | `263.6379.0-EAP` (`serverInfo`: IntelliJ Language Server by JetBrains ILS-263.6379.0) |
| indeks | nakładka dodaje `--system-path=$DANACO_KONTO/kotlin-lsp/<skrót bieżącego katalogu>`; własny: `KOTLIN_LSP_SYSTEM_PATH` |
| transport | `--stdio` (agent); bez niego serwer TCP na `127.0.0.1:9999`, który się nie kończy |
| czas | pierwsza odpowiedź ok. 60 s; diagnostyka projektu Gradle ok. 90 s od startu |

## Przepisy

### Wersja i opcje

```bash przepis
kotlin-lsp --version
kotlin-lsp --help | grep -o -- '--stdio\|--system-path=<path>\|--idle-timeout=<value>' | sort -u
# oczekiwane: 263.6379.0-EAP
# oczekiwane: --stdio
# oczekiwane: --system-path=<path>
```

### Symbole, definicja i opis na samych plikach

```bash przepis
# limit: 600
mkdir -p src/main/kotlin
printf 'package app\n\nfun dodaj(a: Int, b: Int): Int = a + b\n\nfun main() {\n    println(dodaj(1, 2))\n}\n' > src/main/kotlin/Main.kt
python3 "$SKILL_DIR/scripts/lsp-sesja.py" src/main/kotlin/Main.kt --symbole --definicja 6:13 --hover 6:13 \
  --czekaj 20 --limit 300 -- kotlin-lsp --stdio
# oczekiwane: serwer: IntelliJ Language Server by JetBrains
# oczekiwane: symbol: dodaj (rodzaj 12, wiersz 3)
# oczekiwane: definicja: Main.kt:3:5
# oczekiwane: fun dodaj(a: Int, b: Int): Int
```

Pozycje `wiersz:kolumna` liczone od 1. Bez projektu Gradle albo Maven serwer nie zgłasza błędów
typów — lista diagnostyki zostaje pusta.

### Odwołania do funkcji

```bash przepis
# limit: 600
mkdir -p src/main/kotlin
printf 'rootProject.name = "app"\n' > settings.gradle.kts
printf 'plugins { kotlin("jvm") version "2.2.20" }\nrepositories { mavenCentral() }\n' > build.gradle.kts
printf 'package app\n\nfun suma(a: Int, b: Int) = a + b\nfun dwa() = suma(1, 1)\nfun cztery() = suma(2, 2)\n' > src/main/kotlin/Liczby.kt
python3 "$SKILL_DIR/scripts/lsp-sesja.py" src/main/kotlin/Liczby.kt --odwolania 3:5 --czekaj 60 --limit 300 -- kotlin-lsp --stdio
# oczekiwane: odwołanie: Liczby.kt:4:13
# oczekiwane: odwołanie: Liczby.kt:5:16
```

Wyszukiwanie odwołań wymaga plików projektu (`settings.gradle.kts`, `build.gradle.kts`; samo ich
istnienie, bez kompilacji). Na luźnych plikach `.kt` serwer zwraca tylko deklarację — sprawdzone
13.10.2026, także przy 90 s oczekiwania na indeks.

## Diagnostyka w projekcie Gradle

```bash
printf 'rootProject.name = "app"\n' > settings.gradle.kts
printf 'plugins { kotlin("jvm") version "2.2.20" }\nrepositories { mavenCentral() }\n' > build.gradle.kts
gradle --no-daemon -q compileKotlin          # raz, z siecią: zależności do GRADLE_USER_HOME
python3 lsp-sesja.py src/main/kotlin/Main.kt --diagnostyka --czekaj 120 --limit 300 -- kotlin-lsp --stdio
# diagnostyka: 6: Kotlin INITIALIZER_TYPE_MISMATCH Initializer type mismatch: expected 'Int', actual 'String'.
```

Sprawdzone 10.10.2026: serwer importuje projekt przez Gradle i po ok. 90 s publikuje diagnostykę
(`publishDiagnostics`) oraz odpowiada na `textDocument/diagnostic`. Zależności projektu muszą być
w pamięci Gradle konta albo dostępne z sieci — import offline nieznanych zależności się nie uda.

## Pułapki

- **Bez `--stdio`** startuje serwer TCP i nie kończy się — agent zawsze `--stdio`.
- **Pierwsza sesja indeksuje** — krótkie czekanie daje puste wyniki; `--czekaj` co najmniej 20 s,
  dla diagnostyki 90–120 s.
- **Indeks per katalog** — nakładka liczy skrót z bieżącego katalogu; uruchamiaj serwer zawsze
  z katalogu głównego projektu, inaczej indeks buduje się od nowa.
- **Pamięć** — JVM IntelliJ zajmuje do 2 GB; jedna instancja naraz, sesje zamykaj.
- **`--show-eula`** w tej dystrybucji kończy się `Bundle is malformed: EULA.txt is missing.`; nie
  wpływa na `--stdio`.

## Kiedy nie kotlin-lsp

- kompilacja i błędy w CI — `gradle`, `kotlinc`; styl — `ktlint`; zapachy kodu — `detekt`;
- Java w projekcie mieszanym — `jdtls`; skrypty `.main.kts` — `kotlin`.

## Pliki paczki

- `scripts/lsp-sesja.py` — klient LSP po stdio: `PLIK [--symbole] [--definicja W:K] [--odwolania W:K]
  [--hover W:K] [--diagnostyka] [--jezyk ID] [--czekaj S] [--limit S] -- POLECENIE`; uruchamiaj w
  katalogu głównym projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kotlin-lsp` · danaco-id-0767 · plik `SKILL.md`
