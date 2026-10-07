# detekt — kategorie reguł domyślnych i pełna struktura config.yml

## Kategorie reguł wbudowanego zestawu (`--build-upon-default-config`)

Detekt grupuje reguły w kategorie (nazwy sekcji w `config.yml`) — znajomość tych kategorii ułatwia
pisanie własnej konfiguracji bez przeszukiwania pełnej dokumentacji za każdym razem:

| Kategoria | Czego dotyczy | Przykładowe reguły |
|---|---|---|
| `complexity` | Rozmiar/zagnieżdżenie/złożoność funkcji i klas | `NestedBlockDepth` (potwierdzona testem, SKILL.md 4.7), `LongMethod`, `LongParameterList`, `TooManyFunctions`, `CyclomaticComplexMethod` |
| `style` | Konwencje stylistyczne niepokrywane przez formater | `MagicNumber` (potwierdzona testem, SKILL.md 4.2), `WildcardImport`, `UnusedPrivateMember`, `ForbiddenComment` |
| `potential-bugs` | Podejrzane wzorce mogące ukrywać błąd | `EmptyFunctionBlock` (potwierdzona testem), `UnsafeCallOnNullableType`, `Deprecation` |
| `exceptions` | Obsługa wyjątków | `TooGenericExceptionCaught`, `SwallowedException`, `PrintStackTrace` |
| `naming` | Konwencje nazewnicze | `FunctionNaming`, `VariableNaming`, `ClassNaming` |
| `performance` | Wzorce kosztowne wydajnościowo | `SpreadOperator`, `ArrayPrimitive` |
| `coroutines` | Specyficzne dla kodu z korutynami Kotlina | `GlobalCoroutineUsage`, `SuspendFunWithFlowReturnType` |
| `comments` | Jakość/kompletność dokumentacji KDoc | `UndocumentedPublicClass`, `UndocumentedPublicFunction` |

`InvalidPackageDeclaration` (potwierdzona testem, SKILL.md 4.2) należy do kategorii `empty-blocks`/
struktury pliku, nie do żadnej z powyższych głównych grup tematycznych — sprawdzaj `--generate-config`
(pełny domyślny plik) dla dokładnej przynależności każdej reguły, zamiast zgadywać po nazwie.

## Pełna struktura `config.yml` (format potwierdzony testem — sekcja `complexity`/`NestedBlockDepth`)

```yaml
build:
  maxIssues: 0                      # odpowiednik --max-issues w pliku config zamiast flagi

complexity:
  active: true                      # wlacza/wylacza cala kategorie naraz
  NestedBlockDepth:
    active: true
    threshold: 4                    # domyslny prog - w tescie SKILL.md obnizony do 2
  LongMethod:
    active: true
    threshold: 60

style:
  MagicNumber:
    active: true
    ignoreNumbers: ['-1', '0', '1', '2']   # liczby wyjete spod reguly (indeksy, stale oczywiste)

naming:
  FunctionNaming:
    active: true
    functionPattern: '[a-z][a-zA-Z0-9]*'
```

Każda reguła ma niezależny `active: true/false` — można wyłączyć POJEDYNCZĄ regułę zamiast całej
kategorii, zachowując resztę zestawu domyślnego (przez `--build-upon-default-config` + własny plik z
tylko jedną nadpisaną regułą, zamiast wypisywać cały config od zera).

## `--build-upon-default-config` — kiedy jest kluczowe

Bez tej flagi własny `--config` **CAŁKOWICIE ZASTĘPUJE** domyślny zestaw reguł detekt — jeśli Twój
plik wymienia tylko jedną regułę (jak w przepisie 4.7 głównego pliku), a NIE dodasz
`--build-upon-default-config`, wszystkie POZOSTAŁE reguły domyślne (w tym te, które wykryły
`MagicNumber`/`EmptyFunctionBlock` w przepisie 4.2) przestają działać — dostaniesz WYŁĄCZNIE wynik
Twojej jednej niestandardowej reguły. Zawsze dodawaj tę flagę, gdy chcesz DOPISAĆ/nadpisać punktowo
regułę, a nie zbudować kompletnie nowy, wąski zestaw od zera.

```bash
# BEZ tej flagi - zwraca TYLKO problemy z NestedBlockDepth, gubi MagicNumber/EmptyFunctionBlock/InvalidPackageDeclaration
detekt --input src --config config.yml --report txt:wynik.txt

# Z ta flaga - zwraca WSZYSTKIE problemy domyslne PLUS obnizony prog NestedBlockDepth
detekt --input src --config config.yml --build-upon-default-config --report txt:wynik-pelny.txt
```

## Generowanie pełnej konfiguracji jako punkt startowy

```bash
detekt --generate-config --config moj-pelny-config.yml
```
Eksportuje CAŁY domyślny zestaw reguł z wszystkimi progami jako edytowalny plik YAML — najbezpieczniejszy
punkt startowy do dostosowania konfiguracji projektu klienta (kopiuj, edytuj tylko potrzebne progi,
zamiast pisać wybiórczy plik i ryzykować przypadkowe wyłączenie reguł przez pominięcie
`--build-upon-default-config`).

## Reguły dodatkowe spoza zestawu domyślnego (`--plugins`)

Zestaw `formatting` (osobny artefakt, ładowany przez `--plugins ścieżka/do/detekt-formatting.jar`)
dodaje reguły stylu zbliżone do ktlint (spacje, wcięcia, końcowe białe znaki) — jako JEDYNY zestaw w
detekt wspierający `--auto-correct` (automatyczną naprawę, nie tylko wykrywanie). Nie testowane
bezpośrednio w tej sesji (wymaga dodatkowego artefaktu JAR spoza podstawowej instalacji CLI) —
wspomniane w `--help` jako udokumentowana możliwość rozszerzenia narzędzia o automatyczne poprawki
stylu, warta sprawdzenia przy zadaniu konkretnie proszącym o auto-formatowanie Kotlina zamiast tylko
wykrywania problemów.

## Interpretacja statystyk projektu (z przepisu 4.7 głównego pliku)

- **`mcc` (złożoność cyklomatyczna)** — liczba niezależnych ścieżek wykonania w kodzie; wysoka
  wartość na małą liczbę linii sugeruje funkcje robiące zbyt wiele na raz.
- **Złożoność kognitywna** — miara "jak trudno CZŁOWIEKOWI zrozumieć" kod (kara za zagnieżdżenie,
  przerwania przepływu) — może różnić się od cyklomatycznej dla tego samego kodu; wysoka kognitywna
  przy niskiej cyklomatycznej sugeruje kod technicznie prosty, ale nieczytelny w strukturze.
- **`code smells per 1000 lloc`** — znormalizowana gęstość problemów, dobra do PORÓWNANIA między
  różnymi modułami/plikami projektu klienta niezależnie od ich rozmiaru (moduł dwa razy większy z
  dwa razy większą liczbą problemów ma tę samą gęstość — nie jest "gorszy", tylko większy).
- **`Overall debt`** — suma szacowanego czasu naprawy wszystkich znalezionych problemów, w minutach —
  orientacyjny wskaźnik nakładu pracy, nie precyzyjna wycena.

## Integracja z pre-commit / hookiem `lefthook` na serwerze

Serwer Nexusa ma `lefthook` (patrz jego skill) do uruchamiania kontroli przy operacjach git. Wzorzec
wpięcia detekt jako krok pre-commit dla repozytorium klienta z kodem Kotlin:

```yaml
# lefthook.yml (fragment)
pre-commit:
  commands:
    detekt:
      glob: "*.kt"
      run: detekt --input {staged_files} --build-upon-default-config
```

Uruchamianie TYLKO na zmienionych plikach (`{staged_files}`) zamiast całego projektu przy każdym
commicie ogranicza czas oczekiwania na hook do rozsądnego poziomu nawet w dużym repozytorium — pełny
przegląd całego projektu zostaw dla osobnego, rzadziej uruchamianego zadania CI (np. raz dziennie
albo przy PR do gałęzi głównej).

## Różnica między analizą pliku pojedynczego a całego katalogu

```bash
detekt --input src/Zly.kt                 # tylko jeden plik
detekt --input src                        # caly katalog rekurencyjnie
detekt --input src/Zly.kt,src/Dobry.kt    # kilka konkretnych plikow, przecinek jako separator
```
Statystyki projektu (liczba plików, złożoność zbiorcza) w raporcie zmieniają się odpowiednio do
zakresu — przy analizie pojedynczego pliku "Project Statistics" faktycznie opisuje tylko ten plik,
nie cały projekt, co bywa mylące przy pobieżnym czytaniu raportu bez zwrócenia uwagi na to, co
faktycznie zostało przekazane w `--input`.

## Format Markdown raportu — trzecia opcja obok txt/HTML

```bash
detekt --input src --report md:raport.md
```
Nie testowane bezpośrednio osobno w tej sesji (te same dane co `txt`/`html`, inny układ), ale
udokumentowane w `--help` jako pełnoprawny format — przydatny, gdy wynik ma trafić bezpośrednio do
repozytorium klienta jako plik `.md` czytelny na GitHub/GitLab bez dodatkowego renderowania HTML.
Wszystkie pięć formatów (`txt`, `xml`, `html`, `md`, `sarif`) można wygenerować w JEDNYM przebiegu
analizy przez powtórzenie flagi `-r`/`--report`, co jest istotne dla wydajności — analiza kodu
wykonuje się raz, a wyniki są tylko serializowane do różnych formatów naraz, zamiast uruchamiać
detekt osobno dla każdego pożądanego formatu wyjścia i płacić za narzut startu JVM wielokrotnie.
