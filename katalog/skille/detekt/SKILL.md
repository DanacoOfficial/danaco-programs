---
name: detekt
description: "Analizuje statycznie kod Kotlin (detekt 1.23.8): zapachy kodu, złożoność, zagnieżdżenie, magiczne liczby, połykane wyjątki, puste bloki, nazwy; raporty txt, md, html, xml i SARIF w jednym przebiegu, plik bazowy dla starego długu, kontrola --max-issues, własny detekt.yml. Używaj zawsze, gdy pada „detekt”, „przegląd kodu Kotlin”, „audyt jakości Kotlina albo Androida”, „złożoność funkcji Kotlin”, „raport SARIF dla Kotlina”, „code smells w Kotlinie”, „kontrola jakości dla projektu Kotlin”, także bez projektu Gradle — wystarczą same pliki .kt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/detekt); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0688
  program: detekt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.23.8"
---

# detekt — analiza statyczna Kotlina

detekt czyta pliki `.kt` i `.kts` bez kompilacji projektu i zgłasza zapachy kodu według reguł z
kategorii `complexity`, `style`, `potential-bugs`, `exceptions`, `empty-blocks`, `naming`,
`performance`, `coroutines`, `comments`. Wykrywa — nie poprawia; styl formatuje `ktlint`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `detekt` → nakładka `bin/detekt` → `java -jar kod/detekt/program/detekt-cli-1.23.8-all.jar` (JDK 21) |
| wersja | detekt 1.23.8 |
| wtyczka stylu | `kod/detekt/program/detekt-formatting-1.23.8.jar` (`--plugins`) — tylko raport, autokorekta pada |
| czas | ok. 3 s na mały katalog (start JVM) |

Kody wyjścia: **0** — brak zgłoszeń ponad próg, **2** — analiza udana, są zgłoszenia
(„Analysis failed with N weighted issues”), **1** — błąd wywołania albo wyjątek.

## Przepisy

### Analiza z raportami txt i Markdown

```bash przepis
mkdir src
cat > src/Zamowienie.kt <<'E'
import java.io.File
fun zapisz(sciezka: String) {
    val f = File(sciezka)
    try { f.readText() } catch (e: Exception) { }
}
fun magiczna(x: Int): Int = x * 42
E
detekt --input src --report txt:raport.txt --report md:raport.md > /dev/null 2>&1 || echo "kod=$?"
cut -d' ' -f1 raport.txt
# oczekiwane: kod=2
# oczekiwane: EmptyCatchBlock
# oczekiwane: SwallowedException
# oczekiwane: MagicNumber
```

Kilka `--report format:plik` w jednym wywołaniu analizuje kod raz. Formaty: `txt`, `md`, `html`,
`xml`, `sarif`. Raport `md` nadaje się wprost do opisu PR.

### Plik bazowy: stary dług przyjęty, nowe problemy zgłaszane

```bash przepis
mkdir src
printf 'fun stara(x: Int) = x * 42\n' > src/Stara.kt
detekt --input src --create-baseline --baseline baseline.xml > /dev/null 2>&1 && echo "baseline kod=0"
detekt --input src --baseline baseline.xml > /dev/null 2>&1 && echo "stare kod=0"
printf 'fun nowa(x: Int) = x * 77\n' > src/Nowa.kt
detekt --input src --baseline baseline.xml --report txt:nowe.txt > /dev/null 2>&1 || echo "nowe kod=$?"
cat nowe.txt
# oczekiwane: baseline kod=0
# oczekiwane: stare kod=0
# oczekiwane: nowe kod=2
# oczekiwane: Signature=Nowa.kt$77
```

Plik bazowy rozpoznaje zgłoszenia po sygnaturze (plik, element, wartość), nie po numerze wiersza —
przesunięcie kodu nie „odblokowuje” starych zgłoszeń. Commituj go razem z projektem.

### Własny próg złożoności na zestawie domyślnym

```bash przepis
mkdir src
printf 'fun licz(a: Int): Int {\n    if (a > 0) {\n        if (a > 1) {\n            if (a > 2) { return 1 }\n        }\n    }\n    return 0\n}\n' > src/Licz.kt
printf 'complexity:\n  NestedBlockDepth:\n    active: true\n    threshold: 2\n' > detekt.yml
detekt -i src -c detekt.yml --build-upon-default-config -r txt:raport.txt > /dev/null 2>&1 || echo "kod=$?"
cut -d' ' -f1 raport.txt
# oczekiwane: kod=2
# oczekiwane: NestedBlockDepth
```

Bez `--build-upon-default-config` krótki `detekt.yml` zastępuje cały zestaw domyślny i znikają
pozostałe reguły — zawsze dodawaj tę opcję, gdy nadpisujesz kilka progów. Pełny plik z wszystkimi
regułami do edycji: `detekt --generate-config`.

### Kontrola „nie gorzej niż dziś” i SARIF

```bash przepis
mkdir src
printf 'fun a(x: Int) = x * 42\nfun b(x: Int) = x * 43\n' > src/A.kt
detekt -i src --max-issues 2 -r sarif:detekt.sarif > /dev/null 2>&1 && echo "limit 2 kod=0"
detekt -i src --max-issues 1 > /dev/null 2>&1 || echo "limit 1 kod=$?"
python3 -c "import json; print('sarif', json.load(open('detekt.sarif'))['version'])"
# oczekiwane: limit 2 kod=0
# oczekiwane: limit 1 kod=2
# oczekiwane: sarif 2.1.0
```

`--max-issues N` przepuszcza do N zgłoszeń; obniżaj próg w miarę spłacania długu. Tę samą wartość
można trzymać w `detekt.yml` (`build: maxIssues:`).

## Opcje warte znania

| Opcja | Działanie |
|---|---|
| `-i A,B` | pliki lub katalogi, po przecinku |
| `-ex`, `-in` | wzorce glob wykluczeń i zawężenia (np. `-ex '**/test/**'`) |
| `-c PLIK`, `--build-upon-default-config` | własna konfiguracja nakładana na domyślną |
| `-b`, `-cb` | plik bazowy: użycie i utworzenie |
| `--all-rules` | także reguły domyślnie wyłączone (więcej fałszywych alarmów) |
| `-cp JARY`, `--jvm-target 21` | rozwiązywanie typów dla reguł, które go wymagają |
| `-p JAR` | dodatkowe zestawy reguł (np. wtyczka formatowania) |
| `--parallel` | analiza równoległa — opłaca się od kilku tysięcy wierszy |

## Pułapki

- **Kod 2 to nie awaria** — to wynik „są zgłoszenia”; awarię sygnalizuje kod 1.
- **`InvalidPackageDeclaration`** pojawia się, gdy `package` nie zgadza się z katalogiem — w próbach
  na płaskim katalogu deklaruj pakiet zgodnie ze ścieżką albo go pomiń.
- **Reguły wymagające typów** milczą bez `--classpath`; w projekcie Gradle użyj zadania `detektMain`
  wtyczki, które poda klasy samo. Bibliotekę standardową Kotlina ma Gradle serwera
  (`kod/gradle/program/gradle-*/lib/kotlin-stdlib-*.jar`).
- **`--auto-correct`** bez wtyczki nic nie zmienia, a z wtyczką formatowania kończy się wyjątkiem
  „Stack should be empty” — formatowanie naprawia `ktlint -F`.
- **Nie każdą nieidiomatyczną konstrukcję wykryje** (np. `for (i in 0..lista.size - 1)` przechodzi) —
  detekt uzupełnia przegląd kodu, nie zastępuje go.

## Kiedy nie detekt

- formatowanie i styl odstępów Kotlina — `ktlint`;
- kod Javy — `checkstyle` (styl), `pmd`, `spotbugs`, `infer` (błędy);
- kompilacja i błędy typów — `kotlinc`, `gradle`; nawigacja po kodzie — `kotlin-lsp`.

## Pliki paczki

- `references/kategorie-regul-i-config.md` — kategorie reguł, przykładowy `detekt.yml`, znaczenie
  statystyk raportu, hak lefthook i wtyczka formatowania; czytaj przy dostosowaniu reguł do projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `detekt` · danaco-id-0688 · plik `SKILL.md`
