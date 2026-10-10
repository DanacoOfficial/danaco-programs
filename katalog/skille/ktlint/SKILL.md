---
name: ktlint
description: "Sprawdza i automatycznie poprawia styl kodu Kotlin (.kt, .kts) — ktlint 1.8 z regułami standard (styl ktlint_official) bez konfiguracji: odstępy, wcięcia, sygnatury, importy, zapis wyrażeniowy funkcji; -F formatuje w miejscu, raporty plain, json, sarif, checkstyle, html, plik bazowy dla starego kodu, wyłączanie reguł w .editorconfig. Używaj zawsze, gdy pada „ktlint”, „styl Kotlina”, „sformatuj kod Kotlin”, „lint Kotlin przed commitem”, „raport SARIF dla Kotlina”, „hak pre-commit dla Kotlina”, także w projektach Android i Gradle Kotlin DSL."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/ktlint); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0769
  program: ktlint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.8.0"
---

# ktlint — lint i formater Kotlina

ktlint sprawdza styl plików `.kt` i `.kts` według zestawu reguł `standard` i większość naruszeń
poprawia sam (`-F`). Nie analizuje logiki ani złożoności — to robi `detekt`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ktlint` → nakładka `bin/ktlint` (ustawia `JAVA_HOME` na JDK 21) → `kod/ktlint/program/ktlint-1.8.0/bin/ktlint` |
| wersja | ktlint 1.8.0, domyślny styl `ktlint_official` |
| czas | ok. 3 s na mały projekt (start JVM) |
| kod wyjścia | 0 bez naruszeń, 1 gdy zostały naruszenia (także po `-F`, jeśli czegoś nie dało się poprawić) |

Bez argumentów sprawdza `**/*.kt` i `**/*.kts` od bieżącego katalogu, pomijając katalogi ukryte.
Wzorce mają składnię `.gitignore`, `!` wyklucza; zawsze w apostrofach, żeby nie rozwinęła ich powłoka.

## Przepisy

### Lint i autoformat

```bash przepis
mkdir src
printf 'data class Faktura(val numer:Int,val klient:String) {\n    fun opisz():String{\n        return "F "+numer\n    }\n}\n' > src/Faktura.kt
ktlint --relative 'src/**/*.kt' > raport.txt 2>/dev/null || echo "lint kod=$?"
grep -o 'standard:[a-z-]*' raport.txt | sort -u | head -3
ktlint -F 'src/**/*.kt' 2>/dev/null && echo "format kod=0"
cat src/Faktura.kt
# oczekiwane: lint kod=1
# oczekiwane: standard:class-signature
# oczekiwane: format kod=0
# oczekiwane: fun opisz(): String = "F " + numer
```

Styl `ktlint_official` rozbija sygnaturę z kilkoma parametrami na wiersze z przecinkiem końcowym i
zamienia funkcję z jednym `return` na zapis wyrażeniowy. `-F` zmienia pliki w miejscu — pracuj na
repozytorium git i oglądaj `git diff`.

### Raport JSON do zliczenia naruszeń

```bash przepis
printf 'fun  main( ) {println(1)}\n' > Zle.kt
ktlint --reporter=json,output=raport.json 'Zle.kt' 2>/dev/null || true
python3 -c "import json; d=json.load(open('raport.json')); print('naruszen', len(d[0]['errors']), d[0]['errors'][0]['rule'])"
# oczekiwane: naruszen
# oczekiwane: standard:
```

`,output=PLIK` po nazwie reportera zapisuje raport do pliku; kilka `--reporter` naraz daje kilka
raportów (np. `plain` na ekran i `sarif,output=ktlint.sarif` do CI).

### Wyłączenie reguł w .editorconfig

```bash przepis
mkdir src
printf 'data class Faktura(val numer:Int,val klient:String)\n' > src/Faktura.kt
ktlint --relative 'src/**/*.kt' > przed.txt 2>/dev/null || true
printf '[*.{kt,kts}]\nktlint_standard_class-signature = disabled\n' > .editorconfig
ktlint --relative 'src/**/*.kt' > po.txt 2>/dev/null || true
echo "przed=$(grep -c class-signature przed.txt) po=$(grep -c class-signature po.txt)"
# oczekiwane: po=0
```

Klucz ma postać `ktlint_<zestaw>_<reguła> = disabled`. Pełną sekcję stylu do wklejenia wypisze
`ktlint generateEditorConfig`. Opcja `--code-style` jest przestarzała — styl ustawiaj w `.editorconfig`
(`ktlint_code_style = intellij_idea` albo `android_studio`).

### Plik bazowy: wdrożenie w starym kodzie

```bash przepis
printf 'fun  stary( ) {println(1)}\n' > Stary.kt
ktlint --baseline=baseline.xml 'Stary.kt' > /dev/null 2>&1 || echo "pierwsze kod=$?"
ktlint --baseline=baseline.xml 'Stary.kt' 2>/dev/null && echo "drugie kod=0"
printf 'fun  nowy( ) {println(2)}\n' > Nowy.kt
ktlint --baseline=baseline.xml 'Stary.kt' 'Nowy.kt' > /dev/null 2>&1 || echo "nowy kod=$?"
# oczekiwane: pierwsze kod=1
# oczekiwane: drugie kod=0
# oczekiwane: nowy kod=1
```

Pierwsze uruchomienie z nieistniejącym plikiem bazowym zapisuje do niego obecne naruszenia; kolejne
zgłaszają tylko nowe. Plik bazowy commituj razem z projektem.

## Opcje warte znania

| Opcja | Działanie |
|---|---|
| `-F` | poprawia, co się da; reszta zostaje w raporcie |
| `--reporter=plain|plain-summary|json|sarif|checkstyle|html[,output=PLIK]` | format raportu (`checkstyle` to tylko format XML) |
| `--relative` | ścieżki względne w raporcie |
| `--limit=N` | najwyżej N zgłoszeń |
| `--stdin`, `--stdin-path=` | kod ze strumienia (np. z edytora) |
| `--baseline=PLIK` | ignoruj naruszenia zapisane w pliku bazowym |
| `--editorconfig=PLIK` | domyślne właściwości, gdy projekt nie ma własnych |
| `installGitPreCommitHook` | hak git sprawdzający pliki przy commicie |

## Pułapki

- **Kod 0 po `-F`** oznacza, że wszystko poprawiono; kod 1 — że zostały naruszenia bez autokorekty
  (np. `standard:filename`, za długie wiersze). Sprawdź raport.
- **`standard:filename`**: plik z jedną klasą musi nosić jej nazwę — w próbach daje fałszywe alarmy.
- **Wzorzec bez apostrofów** rozwija powłoka i ktlint dostaje listę plików zamiast wzorca.
- **Logi** (`WARN … Lint has found errors`) idą na stderr — `-l none` je wycisza.
- **Projekt Gradle** z wtyczką ktlint używa wersji z `build.gradle`, nie tej z serwera; wyniki mogą
  się różnić.

## Kiedy nie ktlint

- złożoność, zapachy kodu, potencjalne błędy w Kotlinie — `detekt`;
- styl kodu Java w tym samym repozytorium — `checkstyle`;
- kompilacja i uruchomienie — `kotlinc`, `kotlin`, `gradle`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ktlint` · danaco-id-0769 · plik `SKILL.md`
