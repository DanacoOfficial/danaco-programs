---
name: detekt
description: Statyczna analiza kodu Kotlin — złożoność, martwy/podejrzany kod, styl, magiczne liczby, zagnieżdżenie — z raportami tekst/HTML/XML/Markdown/SARIF i baseline do stopniowego wprowadzania w istniejącym projekcie. Sięgaj po ten skill przy każdym przeglądzie/audycie kodu Kotlin (Android, backend, multiplatform) — to odpowiednik ESLint/ruff dla Kotlina, uruchamiany samodzielnie z wiersza poleceń bez potrzeby pełnego projektu Gradle.
license: Apache License 2.0 — bez ograniczeń użycia komercyjnego.
---

# detekt — statyczna analiza kodu Kotlin

## 1. Do czego służy i kiedy sięgać

`detekt` analizuje pliki `.kt`/`.kts` pod kątem code smells (złożoność cyklomatyczna/kognitywna,
zagnieżdżenie bloków, magiczne liczby, puste bloki, niespójności stylu, potencjalne błędy) wg
konfigurowalnych zestawów reguł, bez potrzeby kompilowania pełnego projektu Gradle/Maven (choć umie
z niego korzystać do dokładniejszej analizy typów przez `--classpath`). Generuje "dług" w minutach
(szacowany czas potrzebny na naprawę) i pełny raport statystyk projektu (linie kodu, złożoność,
liczba smelli na 1000 linii) obok samej listy problemów.

**Mocne strony:**
- Działa na SAMYCH plikach `.kt` bez konieczności kompilacji/pełnego projektu Gradle — szybki
  pierwszy przegląd kodu klienta bez stawiania całego środowiska budowania Android/Kotlin.
- **Baseline** — akceptuje istniejące problemy jako punkt odniesienia, żeby wprowadzić narzędzie do
  dużego, istniejącego projektu bez zalewu tysięcy historycznych ostrzeżeń naraz.
- Wiele formatów raportu naraz w jednym przebiegu (`-r txt:... -r html:... -r sarif:...`).
- Raport SARIF — bezpośrednia integracja z GitHub code scanning / innymi narzędziami zgodnymi z SARIF
  2.1.0.
- Metryki złożoności (cyklomatyczna, kognitywna, dług w minutach) obok samej listy problemów —
  gotowy materiał do raportu jakości kodu dla klienta.

**Kiedy NIE używać i czym zastąpić:**
- Analiza wymagająca PEŁNEGO rozwiązywania typów (cross-module, generyki złożone) — `--classpath` z
  detekt jest oznaczone jako EXPERIMENTAL; dla pełnej precyzji typu warto połączyć z realną kompilacją
  projektu (poza zakresem samego detekt).
- Formatowanie kodu (nie tylko wykrywanie problemów, ale automatyczna korekta stylu) — dodatkowy
  zestaw reguł `formatting` (wymaga `--plugins` i `--auto-correct`) robi to częściowo, ale nie jest
  pełnoprawnym formaterem jak `ktlint`.
- Kod Java/inny JVM niż Kotlin — detekt rozumie wyłącznie składnię Kotlina.
- Refaktoryzacja automatyczna na dużą skalę — `openrewrite` (dla Javy) nie ma odpowiednika dla
  Kotlina w tym zestawie narzędzi serwera; detekt tylko WYKRYWA, nie naprawia (poza wąskim zestawem
  `formatting` z `--auto-correct`).

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
detekt --version
# 1.23.8
```

Polecenie `detekt` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/detekt` (nakładka na JAR uruchamiany
przez JVM — Kotlin/detekt są programami JVM, więc pierwsze uruchomienie ma narzut startu maszyny
wirtualnej Java, widoczny w czasach prób poniżej ~1,5–1,7 s nawet dla dwóch małych plików). Agent
Nexusa uruchamia go przez `run_program` w piaskownicy zadania — kod źródłowy klienta (`--input`) leży
w katalogu roboczym zadania. Program pracuje **w pełni offline** na plikach lokalnych, bez sieci ani
GUI. `--parallel` (analiza równoległa) ma sens dopiero od ok. 2000 linii Kotlina wg własnej
dokumentacji narzędzia — dla mniejszych plików klienta zostaw wyłączone (wartość domyślna).

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `--input`/`-i` | ścieżki do analizy, wiele oddzielonych przecinkiem (domyślnie katalog bieżący) |
| `--report`/`-r` | `format:ścieżka`, formaty: `txt`, `xml`, `html`, `md`, `sarif` — można podać kilka flag `-r` naraz |
| `--config`/`-c` | własny plik `config.yml` z progami/regułami (można łączyć kilka plików przecinkiem) |
| `--build-upon-default-config` | Twój `--config` NADPISUJE wybrane reguły domyślnego zestawu zamiast go całkowicie zastąpić |
| `--baseline`/`-b` | plik XML z istniejącymi problemami do pominięcia w raporcie |
| `--create-baseline`/`-cb` | wygeneruj baseline z BIEŻĄCEGO stanu kodu (zamiast raportować) |
| `--all-rules` | włącza też reguły niestabilne/domyślnie wyłączone |
| `--excludes`/`--includes` | wzorce glob do zawężenia analizy |
| `--classpath`/`-cp` | (eksperymentalne) ścieżki JAR do rozwiązywania typów — dokładniejsza analiza kosztem złożoności konfiguracji |
| `--max-issues` | kod wyjścia 0 mimo znalezionych problemów, dopóki nie przekroczą podanej liczby — bramka "nie gorzej niż teraz" |
| `--generate-config`/`-gc` | eksportuje pełny domyślny plik konfiguracyjny do edycji |
| `--auto-correct`/`-ac` | pozwala regułom (głównie z dodatkowego zestawu `formatting`) naprawiać kod automatycznie |

**Kod wyjścia 2 przy znalezionych problemach jest NORMALNY** (potwierdzone w każdym teście z
problemami w kodzie) — nie oznacza awarii narzędzia, tylko "analiza się powiodła, ZNALAZŁA problemy".
Odróżniaj to od kodu 1 (błąd konfiguracji/wywołania) i 0 (analiza bez żadnych problemów).

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/detekt/src/`, `detekt 1.23.8`, dwa pliki testowe: `Zly.kt` (celowo z
kilkoma problemami) i `Dobry.kt` (czysty, ale z niepasującą deklaracją pakietu).

### 4.1 Wersja i pomoc
```
detekt --version
detekt --help
```
**Wynik próby:** `1.23.8`, 0,16–0,18 s; pełna lista ok. 20 flag potwierdzona.

### 4.2 Analiza domyślna — wykryte problemy z jasną lokalizacją
```
detekt --input src --report txt:raport.txt
```
**Wynik próby:** 1,58 s, kod **2**, cztery problemy: `EmptyFunctionBlock` (pusta funkcja `pusta()`),
`InvalidPackageDeclaration` (×2 — deklaracja pakietu w obu plikach nie zgadza się z realną lokalizacją
katalogu, bo pliki leżą płasko w `src/`, nie `src/demo/`), `MagicNumber` (liczba `42` bez nazwanej
stałej). Każdy wpis z dokładną ścieżką:linia:kolumna i podpisem (`Signature=...`) jednoznacznie
identyfikującym miejsce w kodzie — gotowe do zmapowania na konkretną linię przy automatycznym
przeglądzie.

### 4.3 Raport HTML
```
detekt --input src --report html:raport.html
```
**Wynik próby:** 1,70 s, plik **14 113 B** — czytelny, stylizowany raport do przekazania człowiekowi
(np. jako załącznik do przeglądu kodu dla klienta), z tymi samymi czterema problemami co w formacie
tekstowym.

### 4.4 Raport SARIF do integracji z code scanning
```
detekt --input src --report sarif:raport.sarif
```
**Wynik próby:** 1,61 s, plik **106 632 B** (SARIF jest znacznie bardziej rozwlekły niż txt/HTML —
pełny schemat z lokalizacjami, regułami, metadanymi), poprawny JSON zgodny ze schematem SARIF 2.1.0
(`"$schema": ".../sarif-schema-2.1.0.json"`), gotowy do wgrania jako artefakt code scanning w
systemach obsługujących ten standard (GitHub, niektóre platformy CI).

### 4.5 Generowanie baseline z bieżącego stanu kodu
```
detekt --input src --baseline baseline.xml --create-baseline
```
**Wynik próby:** 1,67 s, kod **0** (tworzenie baseline nie raportuje problemów, tylko je zapisuje),
plik `baseline.xml` 329 B z listą sygnatur czterech znalezionych wcześniej problemów.

### 4.6 Analiza z baseline — problemy historyczne pominięte
```
detekt --input src --baseline baseline.xml --report txt:raport-po-baseline.txt
```
**Wynik próby:** 1,63 s, kod **0**, pusty raport — wszystkie cztery problemy z przepisu 4.2 są w
baseline, więc nie są już zgłaszane. **Wzorzec do wprowadzenia detekt w dużym, istniejącym projekcie
klienta bez zalewu historycznych ostrzeżeń:** wygeneruj baseline RAZ z bieżącego stanu, potem
wymagaj, żeby NOWY kod (albo zmodyfikowane pliki) nie dodawał nowych problemów ponad baseline.

### 4.7 Własny próg złożoności (config.yml)
```yaml
complexity:
  NestedBlockDepth:
    active: true
    threshold: 2
```
```
detekt --input src --config config.yml --report txt:raport-config.txt
```
**Wynik próby:** 1,52 s, kod 2, **nowy problem wykryty**: `NestedBlockDepth` — funkcja `licz()` z
trzema zagnieżdżonymi blokami `if` przekracza obniżony próg 2 (domyślny próg jest wyższy, stąd ten
problem NIE pojawił się w przepisie 4.2 bez własnej konfiguracji). Raport tekstowy dodatkowo pokazuje
pełne statystyki projektu: **6 złożoność cyklomatyczna, 6 złożoność kognitywna, dług 20 min, 83 code
smells na 1000 logicznych linii kodu** — gotowy materiał liczbowy do raportu jakości.

### 4.8 `--all-rules` — reguły niestabilne/domyślnie wyłączone
```
detekt --input src --all-rules --report txt:raport-all.txt
```
**Wynik próby:** 1,65 s, **te same 4 problemy** co w analizie domyślnej (przepis 4.2) — dla TEGO
konkretnego małego przykładu żadna dodatkowa, niestandardowa reguła się nie uaktywniła ponad domyślny
zestaw; na większym/bardziej zróżnicowanym kodzie klienta `--all-rules` realnie poszerza pokrycie
kosztem większego ryzyka fałszywych alarmów (reguły niestabilne z założenia).

### 4.9 `--max-issues` jako bramka "nie gorzej niż dziś"

Zamiast wymagać zera problemów od razu (nierealne w dużym, istniejącym projekcie bez wcześniejszego
baseline), `--max-issues N` daje kod wyjścia 0 dopóki liczba znalezionych problemów NIE PRZEKROCZY
`N`. Wzorzec praktyczny: policz aktualną liczbę problemów (`--report txt` + zliczenie linii), ustaw
`--max-issues` na tę wartość jako próg w CI, i z czasem obniżaj próg w miarę naprawiania kodu —
łagodniejsze wejście niż twarde `--create-baseline`, gdy zespół chce jawnie widzieć malejącą liczbę
w raportach CI zamiast całkowicie ukrytych za baseline problemów historycznych.

### 4.10 `--generate-config` — szablon konfiguracji jako punkt startowy
```bash
detekt --generate-config
```
**Wynik próby:** `Successfully copied default config to .../detekt.yml` — pełny, DOMYŚLNY zestaw
progów i reguł detekt jako gotowy do edycji plik YAML (znacznie szybszy start niż ręczne pisanie
`config.yml` od zera jak w przepisie 4.7, gdzie edytowano tylko wybrany fragment) — właściwy pierwszy
krok przy wdrażaniu detekt w nowym projekcie klienta, zanim zacznie się zawężać/zaostrzać reguły.

### 4.11 `--auto-correct` — potwierdzony, uczciwy limit automatycznej naprawy
```bash
detekt --input src --auto-correct
```
**Wynik próby:** kod **0**, ale plik źródłowy pozostał **bez zmian** (`fun f(x:Int,y:Int):Int{...}`
identyczny znak w znak przed i po) mimo oczywistych braków spacji wokół `:`/przed `{` — **potwierdzony,
uczciwy limit:** `--auto-correct` naprawia TYLKO problemy zgłaszane przez reguły oznaczone jako
`autoCorrect: true` w AKTYWNYM zestawie reguł (domyślny zestaw detekt skupia się na analizie
statycznej/złożoności, nie na formatowaniu stylu kodu jak spacje) — dla automatycznego formatowania
stylu Kotlina właściwym narzędziem jest dedykowany formatter (np. `ktlint`), nie samo `--auto-correct`
domyślnego zestawu reguł detekt.

### 4.12 Wiele katalogów wejściowych naraz — `--input katalog1,katalog2`
```bash
detekt --input src,src2
```
**Wynik próby:** analiza objęła OBA katalogi w jednym wywołaniu — wykryty realny problem
`MatchingDeclarationName` w drugim katalogu (`src2/main/kotlin/B.kt` z klasą `A` w środku, niezgodną
nazwą pliku), `Analysis failed with 1 weighted issues` — potwierdza, że lista katalogów rozdzielona
przecinkiem to poprawna, wspierana składnia do analizy WIELU niezależnych modułów/źródeł projektu w
jednym przebiegu, bez potrzeby osobnego wywołania na każdy katalog.

### 4.13 Kod wyjścia 2 potwierdzony na innym, minimalnym przykładzie
```bash
detekt --input src   # Czysty.kt: pakiet "proby" zadeklarowany w pliku POZA katalogiem proby/
```
**Wynik próby:** `InvalidPackageDeclaration` — `The package declaration does not match the actual
file location`, **kod wyjścia 2** — powtórne, niezależne potwierdzenie znaczenia kodu 2 (sekcja 5) na
innym pliku i innej regule niż przepis 4.2, umacniające pewność, że to spójne, przewidywalne
zachowanie narzędzia, nie przypadek jednego konkretnego testu.

### 4.14 Ponowna próba na danaco-nexus (01.10.2026): typowe problemy, raporty TXT i Markdown

```kotlin
// src/Zamowienie.kt (fragment): pusty catch z ogólnym Exception, magiczna liczba, pakiet ≠ katalog
fun zapisz(sciezka: String) {
    val f = File(sciezka)
    f.writeText("suma=" + suma())
    try { f.readText() } catch (e: Exception) { }
}
fun magiczna(x: Int): Int = x * 42
```
```bash
detekt --input src --report txt:raport.txt --report md:raport.md      # 0,68 s, kod 2
# EmptyCatchBlock - [zapisz] at …/Zamowienie.kt:14:51
# TooGenericExceptionCaught - [e] at …/Zamowienie.kt:14:37
# SwallowedException - [e] at …/Zamowienie.kt:14:37
# InvalidPackageDeclaration - [Zamowienie.kt] at …/Zamowienie.kt:1:1   (package pl.danaco w katalogu src/)
# MagicNumber - [magiczna] at …/Zamowienie.kt:16:37
# Analysis failed with 5 weighted issues.
```
Raport `md` (3,8 kB) nadaje się wprost do opisu PR lub raportu dla klienta. Pętla
`for (i in 0..pozycje.size - 1)` **nie** została zgłoszona ani domyślnie, ani z `--all-rules`, ani z
rozwiązywaniem typów – nie każdą nieidiomatyczną konstrukcję wykryje detekt; uzupełnia go przegląd kodu.

### 4.15 Rozwiązywanie typów (type resolution)

```bash
detekt --input src --classpath /danaco-nexus/danaco-programs/kod/gradle/program/gradle-9.8.0/lib/kotlin-stdlib-2.4.10.jar \
  --jvm-target 21 --all-rules --report txt:typy.txt          # 1,26 s
```
Reguły oznaczone w dokumentacji detekt jako „requires type resolution” (dotyczą m.in. wywołań na
typach nullowalnych, zbędnych modyfikatorów `suspend`, ignorowanych wyników funkcji) działają tylko z
`--classpath`; na małym przykładzie bez takich konstrukcji wynik był ten sam – w projektach Gradle użyj zadania
`detektMain` z wtyczki, które poda klasy samo. Bibliotekę standardową Kotlina znajdziesz w
`/danaco-nexus/danaco-programs/kod/gradle/program/gradle-9.8.0/lib/kotlin-stdlib-2.4.10.jar` (także w PMD –
`kotlin-stdlib-2.2.10.jar`).

### 4.16 Formatowanie: wtyczka `detekt-formatting` wykrywa, `ktlint -F` naprawia

```bash
P=/danaco-nexus/danaco-programs/kod/detekt/program/detekt-formatting-1.23.8.jar
detekt --input src --plugins $P --report txt:fmt.txt      # SpacingAroundColon ×4, SpacingAroundParens ×2,
                                                          # SpacingAroundOperators, SpacingAroundCurly, NoMultipleSpaces …
detekt --input src --plugins $P --config fmt.yml --build-upon-default-config --auto-correct
# java.lang.IllegalStateException: Analyzing …/Brzydka.kt led to an exception.
# Caused by: java.lang.IllegalArgumentException: Stack should be empty:      ← automatyczna naprawa pada
ktlint -F 'src/**/*.kt'                                   # 0,57 s, kod 0 – ktlint 1.8.0 naprawił plik:
# fun brzydka(
#     a: Int,
#     b: Int,
# ): Int = a + b
```
Wtyczka formatowania detekt (opakowanie starszego ktlint) dobrze **raportuje** problemy stylu, ale jej
`--auto-correct` na tym serwerze kończy się wyjątkiem – do naprawy używaj `ktlint -F` (osobne polecenie,
nowsza wersja), a detekt zostaw do analizy jakości. Bez wtyczki `--auto-correct` nic nie zmienia
(przepis 4.11).

### 4.17 Baseline w praktyce: stary dług przyjęty, nowe problemy blokują (sprawdzone 01.10.2026)

```bash
detekt --input src --create-baseline --baseline baseline.xml   # 5 wpisów <ID> (wszystkie dzisiejsze problemy)
detekt --input src --baseline baseline.xml; echo $?             # 0 – znane problemy pominięte
printf 'package pl.danaco\nfun nowa(x: Int) = x * 77\n' > src/Nowa.kt
detekt --input src --baseline baseline.xml --report txt:nowe.txt; echo $?     # 2
# InvalidPackageDeclaration - [Nowa.kt] at …/Nowa.kt:1:1
# MagicNumber - [nowa] at …/Nowa.kt:2:24 - Signature=Nowa.kt$77
```
Baseline identyfikuje problemy po sygnaturze (plik, element, wartość), nie po numerze linii – przesunięcie
kodu nie „odblokowuje” starych zgłoszeń, a nowe wychodzą od razu. `baseline.xml` zatwierdzaj w
repozytorium i zmniejszaj świadomie (naprawione wpisy usuwaj ponownym `--create-baseline`).

## 5. Jakość, wydajność, limity, pułapki

- **Kod wyjścia 2 = problemy znalezione, to NIE błąd narzędzia** — zawsze odróżniaj od kodu 1 (błąd
  wywołania) w automatycznej bramce jakości.
- **`InvalidPackageDeclaration` przy płaskiej strukturze katalogów testowych** — jeśli tworzysz
  własne pliki testowe Kotlina do eksperymentów, pamiętaj że deklaracja `package` musi zgadzać się z
  rzeczywistą ścieżką katalogu względem source rootu, inaczej detekt (słusznie) to zgłosi.
- **Baseline to jednorazowy zrzut, nie żywa reguła** — nowe wystąpienia TEGO SAMEGO typu problemu w
  NOWYM miejscu kodu nadal będą zgłaszane; baseline pomija tylko dokładnie te same sygnatury co w
  momencie utworzenia.
- **`--classpath`/rozwiązywanie typów jest eksperymentalne** — dla krytycznych decyzji (np. bramka
  blokująca scalenie kodu) nie polegaj wyłącznie na regułach wymagających pełnego rozwiązania typów
  bez zweryfikowania, że classpath jest kompletny.
- **Wydajność:** JVM ma zauważalny narzut startu — nawet dwa małe pliki analizowane są ok. 1,5–1,7 s;
  na większym, prawdziwym projekcie klienta czas rośnie z rozmiarem kodu, ale narzut startu JVM
  pozostaje stałym kosztem początkowym każdego wywołania (rozważ jedno wywołanie na cały projekt
  zamiast wielu małych wywołań per plik).

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`ktlint`** (`/danaco-nexus/danaco-programs/bin/ktlint`, 1.8.0) – formatowanie i naprawa stylu (`-F`), uzupełnienie
  detekt (przepis 4.16); oba w jednym kroku `lefthook` dla plików `*.kt`/`*.kts`.
- **`kotlinc`**, **`gradle`** – kompilacja i zadanie `detektMain` z pełnym classpath projektu.
- **`pmd`** – analiza Javy w projektach mieszanych Java/Kotlin (PMD ma też podstawowe reguły Kotlina).

- **`jdtls`** (serwer języka Java, patrz skill `serwery-jezyka-lsp`) — dla projektów mieszanych Kotlin
  + Java, jdtls obsłuży część Java, detekt część Kotlin, żaden pojedynczy nie pokrywa obu języków.
- **`gradle`/pełny build projektu** (poza zakresem programów serwera w tej partii) — do dokładniejszej
  analizy z pełnym rozwiązywaniem typów przez `--classpath`, gdy sama analiza składniowa nie
  wystarcza.
- **Weryfikacja wyniku w skrypcie agenta:** kod wyjścia (0 = czysto, 2 = znalezione problemy, 1 =
  błąd wywołania), parsowanie raportu `sarif`/`xml` do zliczenia problemów wg reguły/priorytetu,
  porównanie liczby problemów przed/po zmianie kodu (uruchom przed i po, porównaj liczby w
  podsumowaniu) jako prosta metryka postępu refaktoryzacji.
- **Raport HTML** jako materiał do bezpośredniego pokazania klientowi/zespołowi — czytelny bez
  dodatkowego przetwarzania.

Kontekst poziomu studyjnego: przy przeglądzie kodu klienta pod kątem publikacji/przekazania dalej,
traktuj `Overall debt` (dług w minutach z przepisu 4.7) jako szybki, przybliżony wskaźnik nakładu
pracy porządkowej — nie jako precyzyjny szacunek czasowy, tylko orientacyjne porównanie między
wersjami tego samego kodu przed i po refaktoryzacji.

## Checklista

- [ ] Wersja 1.23.8 z JDK 21; `--input` wskazuje katalogi źródeł (wiele po przecinku), testy osobno albo wykluczone.
- [ ] Konfiguracja projektu: `--generate-config` → `detekt.yml` w repozytorium, `--build-upon-default-config`.
- [ ] Istniejący dług: `--create-baseline` raz, potem analiza z `--baseline` (tylko nowe problemy).
- [ ] Raporty: `sarif` do code scanning, `md`/`html` dla ludzi, `txt` do skryptów; kod 2 = problemy powyżej progu.
- [ ] Projekty Gradle: wtyczka `io.gitlab.arturbosch.detekt` i zadanie `detektMain` (rozwiązywanie typów).
- [ ] Formatowanie: `ktlint -F` (naprawa) + ewentualnie `detekt-formatting` (raport); nie `--auto-correct` wtyczki.

## Ścieżka nauki

1. Przepisy 4.1–4.4, 4.14 – pierwsza analiza i raporty.
2. Przepisy 4.5–4.7, 4.9–4.10, 4.17 – baseline, progi, konfiguracja.
3. Przepisy 4.8, 4.12–4.13, 4.15 – wszystkie reguły, wiele katalogów, kody wyjścia, rozwiązywanie typów.
4. Przepisy 4.11, 4.16 – formatowanie i jego granice.

Zasada: detekt wskazuje miejsca podejrzane – każde zgłoszenie oceń (napraw, wyłącz z uzasadnieniem w
konfiguracji albo przyjmij do baseline), zamiast masowo obniżać progi.

## 7. Licencja

`detekt` jest na licencji **Apache License 2.0** — bez ograniczeń użycia komercyjnego.
