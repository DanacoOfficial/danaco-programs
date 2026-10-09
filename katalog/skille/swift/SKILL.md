---
name: swift
description: "Swift 6.1 na Linuksie — kompilator i Swift Package Manager (swift build/run/test), wbudowany formater/linter swift-format, serwer języka sourcekit-lsp. Sięgaj po ten skill przy pisaniu, budowaniu i testowaniu bibliotek oraz programów wiersza poleceń w Swift na serwerze (bez budowy aplikacji iOS/macOS — to wymaga Xcode, którego tu nie ma). Krytyczna, potwierdzona testem pułapka tej instalacji: kod używający funkcji matematycznych zmiennoprzecinkowych (np. `.rounded()`) nie linkuje się bez jawnego `-Xlinker -lm` (sekcja 6) — sprawdź to przed zgłoszeniem \"błędu kompilatora\"."
---

# swift — kompilator, Swift Package Manager, swift-format, sourcekit-lsp

## 1. Do czego to służy i kiedy sięgać

**Miejsce w rejestrze Nexusa**: to jedyny skill tej partii poświęcony w całości jednemu językowi
programowania traktowanemu jako pełne środowisko (analogicznie do skilla `elixir` w tej samej
partii) — w odróżnieniu od paczek łączących kilka wąskich narzędzi jednej rodziny.

Swift na tym serwerze to pełne środowisko do pracy **poza** ekosystemem Apple (bez Xcode, bez
budowania aplikacji iOS/macOS) — biblioteki, narzędzia wiersza poleceń, serwery, skrypty:

- **`swift`** (kompilator/interpreter) — `swift plik.swift` kompiluje i uruchamia jeden plik w locie
  (bez tworzenia pakietu), dobre do szybkich prób.
- **`swift package`/`swift build`/`swift run`/`swift test`** — **Swift Package Manager (SwiftPM)**,
  natywny system budowy/zależności Swift (odpowiednik `cargo` dla Rusta, `mix` dla Elixira) — projekt
  opisany deklaratywnie w `Package.swift`, zależności pobierane z gita (nie z centralnego rejestru
  jak npm/hex), testy przez nowoczesny framework **Swift Testing** (`@Test`, `#expect` — następca
  starszego XCTest, wciąż wspieranego równolegle).
- **`swift format`** — formater i linter **wbudowany** w toolchain (nie osobny pakiet jak
  `prettier`/`ruff`) — `lint` (tylko zgłoszenia) i formatowanie właściwe (domyślnie na stdout, `-i`
  do zapisu w miejscu).
- **`sourcekit-lsp`** — oficjalny serwer języka (LSP) Apple dla Swift — definicje, referencje,
  formatowanie w edytorze, funkcje eksperymentalne jak `workspace/tests` (odkrywanie testów bez
  pełnej kompilacji).

**Cechy języka istotne przy pracy serwerowej** (nie wymagają osobnych narzędzi, warto znać przy
czytaniu/pisaniu kodu Swift na tym serwerze): **współbieżność strukturalna** przez `async`/`await` i
`Task { }` (odpowiednik `async`/`await` z Pythona/JS, natywny w języku od Swift 5.5+, w pełni
dostępny w wersji 6.1 tu zainstalowanej) — dobre do serwerów HTTP/narzędzi równolegle przetwarzających
wiele plików; **obsługa błędów przez `throws`/`try`/`catch`** (funkcje jawnie oznaczone `throws` w
sygnaturze, wywołanie wymaga `try` — błąd widoczny w typie funkcji, nie tylko w dokumentacji, w
odróżnieniu od wyjątków w Pythonie/JS); **opcjonalność (`Optional`/`?`/`!`)** wbudowana w system typów
— brak wartości to jawny typ `T?`, nie osobna wartość `null`/`None` pasująca do każdego typu, co
eliminuje całą klasę błędów "null reference" już na etapie kompilacji.

## 2. Kiedy NIE używać i czym zastąpić

- **Budowa aplikacji iOS/macOS/aplikacji z UIKit/SwiftUI dla urządzeń Apple** → **niemożliwe na tym
  serwerze** — wymaga Xcode i SDK Apple, których tu nie ma (Linux ma tylko toolchain
  kompilatora/SwiftPM, bez frameworków UI platform Apple). Ogranicz się do logiki niezależnej od
  platformy (biblioteki, algorytmy, serwery HTTP przez Vapor/inne pakiety SwiftPM), nie interfejsu.
- **Android** → Swift na Androida to osobny, znacznie mniej dojrzały temat — nie zakładaj wsparcia bez
  weryfikacji, poza zakresem tego skilla.
- **Szybki skrypt bez potrzeby typowania statycznego/kompilacji** → jeśli zadanie nie wymaga
  konkretnie Swift, `python`/`elixir -e` (skill `elixir`) dają wynik bez oczekiwania na kompilację —
  Swift ma realny, choć krótki, czas kompilacji nawet dla trywialnych programów (sekcja 6).
- **Formatowanie innych języków** → `swift format` obsługuje **wyłącznie** Swift.

**Dlaczego Swift na serwerze Linux w ogóle ma sens**: mimo skojarzenia głównie z Apple, Swift od
wersji 5.x jest pełnoprawnym, otwartym językiem ogólnego przeznaczenia z oficjalnym wsparciem Linuksa
— wydajność zbliżona do C++/Rusta (kompilacja do natywnego kodu maszynowego przez LLVM, nie do
maszyny wirtualnej jak Elixir/Erlang czy JVM), silne typowanie statyczne wykrywające całe klasy
błędów już na etapie kompilacji, a jednocześnie składnia znacznie bardziej zwięzła niż C++. Typowe
zastosowania na serwerze: narzędzia wiersza poleceń wymagające wydajności (przetwarzanie dużych
plików, obliczenia), biblioteki współdzielone między backendem serwerowym a aplikacją mobilną klienta
(ten sam kod logiki biznesowej po obu stronach — częsty powód, dla którego klient decyduje się na
Swift po stronie serwera), oraz serwery HTTP przez frameworki jak Vapor (niepowiązane bezpośrednio z
tym skillem, ale budowane na tym samym SwiftPM).

## 3. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `swift` | `/danaco-nexus/danaco-programs/bin/swift` | Swift 6.1.3 (swift-6.1.3-RELEASE), target `x86_64-pc-linux-gnu` |
| `swift format` | podkomenda `swift` | 601.0.0 |
| `sourcekit-lsp` | `/danaco-nexus/danaco-programs/bin/sourcekit-lsp` | brak `--version` z CLI (sekcja 6), odpowiada poprawnie na protokół LSP |

**Krytyczna pułapka potwierdzona testem — dotyczy KAŻDEGO kodu z matematyką zmiennoprzecinkową**:
linker na tym serwerze **nie dołącza automatycznie `libm`** przy transytywnym użyciu funkcji takich
jak `Double.rounded()` — kompilacja kończy się `undefined reference to symbol 'round@@GLIBC_2.2.5'`.
**Naprawa potwierdzona**: dodaj `-Xlinker -lm` do `swift build`/`swift run`/`swift test`:
```bash
swift build -Xlinker -lm
```
Dotyczy prawdopodobnie każdej funkcji z `libm` używanej przez Swift stdlib/Foundation (`sqrt`, `pow`,
`sin`, `cos`, `floor`, `ceil`...) — profilaktycznie dodawaj tę flagę do każdego projektu z
matematyką poza podstawowymi `+ - * /`.

**Druga pułapka potwierdzona (dotyczy skryptów wsadowych)**: podobnie jak BEAM (skill `elixir`),
toolchain Swift/LLVM sprawdza stdin przy starcie — w skrypcie zasilanym potokiem/heredoc (`ssh host
'bash -s' < skrypt.sh`) zawsze dodawaj `< /dev/null` do wywołań `swift`/`sourcekit-lsp` bez tego,
inaczej reszta skryptu może zniknąć bez komunikatu błędu.

Praca w pełni na CPU, bez okna. Kompilacja trywialnego pakietu — 2–3 sekundy (sekcja 6, czasy z prób).

## 4. Przegląd opcji istotnych w praktyce

### 4.1 SwiftPM — struktura projektu

`swift package init --type executable|library --name NAZWA` — szkielet. **Ważna, potwierdzona
testem różnica konwencji**: dla pakietu z **jednym** celem, SwiftPM 6.1 tworzy płaską strukturę
(`Sources/main.swift`, bez podkatalogu per-cel) — ale gdy dodasz **drugi** cel (np. `testTarget`),
oba cele **wymagają już** osobnych podkatalogów (`Sources/NazwaCelu/`, `Tests/NazwaCeluTests/`).
Dodanie testu do świeżo zainicjowanego projektu-jednocelowego wymaga więc **najpierw** przeniesienia
istniejących źródeł do właściwego podkatalogu, dopiero potem dopisania `.testTarget(...)` do
`Package.swift` (przepis 3, pułapka potwierdzona bezpośrednim błędem).

### 4.2 swift build / run / test

`swift build` (domyślnie `debug`), `-c release` (optymalizacja, do dystrybucji/pomiaru wydajności).
`swift run [NAZWA-CELU]` — buduje (jeśli trzeba) i uruchamia executable. `swift test` — uruchamia
**oba** wspierane frameworki testowe naraz w nowszych wersjach (widoczne w logu: `debug.xctest` —
pusty XCTest legacy runner — **i** nowoczesny `Swift Testing` z symbolami `◇`/`✔`/`✘` — **zwracany
kod wyjścia i treść diagnostyki pochodzą z Swift Testing**, nie z pustego XCTest). `swift package
describe --type json` — pełny opis pakietu (cele, zależności) maszynowo czytelny, bez parsowania
`Package.swift` jako kodu Swift. `-Xlinker FLAGA`/`-Xswiftc FLAGA`/`-Xcc FLAGA` — przekazanie flag
bezpośrednio do linkera/kompilatora Swift/kompilatora C (klucz do obejścia pułapki `-lm`).

### 4.3 swift format

`swift format lint PLIK...` — tylko zgłoszenia (kategorie takie jak `[Spacing]`/`[Indentation]`),
**nie modyfikuje** plików. `swift format PLIK...` (bez `lint`) — wypisuje **sformatowaną** wersję na
**stdout** (plik źródłowy pozostaje nietknięty, potwierdzone testem) — potrzebna osobna flaga
`-i`/`--in-place` do zapisania zmian bezpośrednio w pliku (udokumentowana w `--help`, nietestowana
osobno w tej partii). `--configuration PLIK` — własne reguły stylu zamiast domyślnych.

### 4.4 sourcekit-lsp

Bez podkomend/flag informacyjnych praktycznych z linii poleceń (`--version` nieobsługiwane) —
uruchamiany bezpośrednio jako proces LSP po stdio przez klienta (edytor, biblioteka kliencka).
Zgłasza bogaty zestaw możliwości eksperymentalnych (`workspace/tests`, `textDocument/tests`,
`workspace/triggerReindex`) charakterystycznych dla integracji z Xcode/VS Code, przydatnych też przy
budowie własnego klienta LSP.

## 5. Przepisy krok po kroku (przetestowane na ns341156, 2026-09-28)

Katalog `~/tmp/skille-proby/swift/`. Pakiet `Sklep` z celami `Sklep` (executable) i `SklepTests`,
źródła w `proby/` (`Package.swift`, `Kalkulator.swift`, `KalkulatorTests.swift`), prober LSP w
`proby/lsp_probe.py`. Pełny log w `proby/log-przebieg.txt`.

**1. Wersja i skrypt jednoplikowy**
```bash
swift --version < /dev/null
swift skrypt.swift < /dev/null   # plik z funkcją dodaj() i print()
```
Wynik: `Swift version 6.1.3 (swift-6.1.3-RELEASE)`; skrypt: `Suma: 5` — kompilacja i uruchomienie w
jednym kroku, bez tworzenia pakietu.

**2. Szkielet pakietu wykonywalnego**
```bash
swift package init --type executable --name Sklep < /dev/null
```
Wynik: `Creating Sources/`, `Sources/main.swift` (**płaska** struktura — patrz sekcja 4.1),
`Package.swift`, `.gitignore`.

**3. Dodanie celu testowego — pułapka struktury katalogów**
Próba dopisania pliku bezpośrednio do `Sources/Sklep/Kalkulator.swift` na świeżym
projekcie-jednocelowym: **`Nie ma takiego pliku ani katalogu`** — katalog `Sources/Sklep/` nie
istnieje (źródła leżą płasko w `Sources/`). Naprawa: `mkdir -p Sources/Sklep && mv Sources/main.swift
Sources/Sklep/main.swift`, potem `Package.swift` z jawnymi dwoma celami:
```swift
.executableTarget(name: "Sklep"),
.testTarget(name: "SklepTests", dependencies: ["Sklep"]),
```
(pełna treść w `proby/Package.swift`).

**4. Pułapka linkowania — brak `-lm` — i jej naprawa**
```bash
swift build < /dev/null      # kod uzywajacy Kalkulator.cenaZRabatem (Double.rounded())
```
Wynik: `error: link command failed`, `undefined reference to symbol 'round@@GLIBC_2.2.5'`,
`DSO missing from command line`. **Naprawa potwierdzona**:
```bash
swift build -Xlinker -lm < /dev/null
```
Wynik: `Build complete! (2.87s)`.

**5. Uruchomienie**
```bash
swift run -Xlinker -lm < /dev/null
```
Wynik: `Hello, world!` (domyślna treść `main.swift` z szablonu, przed edycją logiki).

**6. Testy (Swift Testing) — jeden przechodzi, jeden celowo pada**
```bash
swift test -Xlinker -lm < /dev/null
```
(`proby/KalkulatorTests.swift`: `rabat10Procent` poprawny, `rabatZly` celowo oczekuje złej wartości.)
Wynik: `✔ Test rabat10Procent() passed`, `✘ Test rabatZly() recorded an issue at
KalkulatorTests.swift:9:5: Expectation failed: (... → 90.0) == 999.0`, `Test run with 2 tests failed
... with 1 issue`, **prawdziwy kod wyjścia `1`**. Format diagnostyki `#expect` pokazuje **obie**
strony porównania (rzeczywistą i oczekiwaną) wprost w komunikacie, bez dodatkowego `print`.

**7. Opis pakietu maszynowo czytelny**
```bash
swift package describe --type json < /dev/null
```
Wynik: `{"name": "Sklep", "targets": [{"name": "SklepTests"}, {"name": "Sklep"}]}` (skrócone) —
gotowe do przetworzenia bez parsowania `Package.swift` jako kodu Swift.

**8. Budowa produkcyjna**
```bash
swift build -c release -Xlinker -lm < /dev/null
```
Wynik: `Building for production...`, `Build complete! (0.78s)`, plik `.build/release/Sklep`
potwierdzony `file` jako `ELF 64-bit LSB pie executable ... with debug_info, not stripped`.

**9. Formater — tylko zgłoszenia**
```bash
swift format lint brzydki.swift < /dev/null
```
(Plik z podwójnymi spacjami, brakiem spacji wokół `:`/`->`, złym wcięciem.) Wynik: 10 ostrzeżeń
skategoryzowanych (`[Spacing]`, `[Indentation]`) z dokładną pozycją `wiersz:kolumna`. Kod wyjścia `0`
w tym wywołaniu mimo ostrzeżeń — do bramki CI sprawdzaj **obecność** linii `warning:`/`error:` w
wyjściu, nie tylko kod wyjścia.

**10. Formater — podgląd sformatowanej wersji**
```bash
swift format brzydki.swift < /dev/null
```
Wynik: poprawnie sformatowany kod **na stdout** — plik źródłowy **pozostaje nietknięty**
(potwierdzone porównaniem przed/po). Do zapisu w miejscu potrzebna osobna flaga `-i`.

**11. sourcekit-lsp — pełny, udany handshake**
```bash
python3 lsp_probe.py sourcekit-lsp
```
Wynik: kompletna odpowiedź na `initialize` z realnymi `capabilities`
(`documentFormattingProvider`, `workspaceSymbolProvider`, pola `experimental` z
`workspace/tests`/`textDocument/tests`/`workspace/triggerReindex`) — podobnie udany wynik jak
`expert` w skillu `elixir`, w przeciwieństwie do trudniej testowalnych serwerów w skillu
`serwery-jezykowe-dodatkowe`.

**12. Brak trybu informacyjnego CLI sourcekit-lsp**
```bash
sourcekit-lsp --version < /dev/null
```
Wynik: `Error: Unknown option '--version'`, `Usage: sourcekit-lsp <options> <subcommand>` —
potwierdza, że wersję narzędzia trzeba ustalać inaczej niż flagą CLI (np. z wersji samego toolchaina
Swift, którego jest częścią — `swift --version`).

**13. Zależność zewnętrzna z gita**
```swift
dependencies: [
    .package(url: "https://github.com/apple/swift-argument-parser", from: "1.3.0")
],
targets: [
    .executableTarget(name: "ZaleznoscDemo", dependencies: [
        .product(name: "ArgumentParser", package: "swift-argument-parser")
    ]),
]
```
```bash
swift package resolve -Xlinker -lm < /dev/null
swift build -Xlinker -lm < /dev/null
swift run -Xlinker -lm ZaleznoscDemo Nexus < /dev/null
```
Wynik: SwiftPM nie ma centralnego rejestru (jak npm/hex/crates.io) — zależności to **adresy
repozytoriów gita**. `resolve` pobrał `swift-argument-parser` (`Fetched ... from cache`, 1,1 s —
repozytorium było już w lokalnej pamięci podręcznej), rozwiązał wersję `1.8.2`, zapisał
`Package.resolved` (odpowiednik `Cargo.lock`/`mix.lock`/`package-lock.json` — commituj do
repozytorium projektu dla powtarzalnych budów). `build` skompilował całą bibliotekę zależności (67
plików) w 10,78 s, `run` z argumentem `Nexus` wypisał `Czesc, Nexus!` — parser argumentów
zadziałał poprawnie od razu po zbudowaniu.

## 5a. Testy (Swift Testing), błędy jako typy i sanitizery (sprawdzone 01.10.2026, Swift 6.1.3)

**Wiedza:** `swift package init --type library` tworzy testy w nowym frameworku **Swift Testing**
(`import Testing`, `@Test`, `#expect`), nie XCTest. Błędy modeluj jako `enum …: Error, Equatable` —
wtedy test sprawdza konkretny przypadek, a nie „coś rzuciło”. Typy przekazywane między wątkami
oznaczaj `Sendable` (Swift 6 sprawdza to przy kompilacji); `@unchecked Sendable` to obietnica bez
kontroli kompilatora — miejsce do szczególnej uwagi w przeglądzie.

**Przepis 13 — testy z oczekiwanym błędem i parametrami.**
```swift
import Testing
@testable import Kasa
@Test func sumaGroszy() throws {
  #expect(try suma([Pozycja(nazwa: "a", groszy: 199), Pozycja(nazwa: "b", groszy: 1)]) == 200)
}
@Test func ujemnaKwotaRzuca() {
  #expect(throws: BladKasy.ujemnaKwota("zwrot")) { try suma([Pozycja(nazwa: "zwrot", groszy: -5)]) }
}
@Test(arguments: [0, 1, 99]) func pojedyncza(g: Int) throws {
  #expect(try suma([Pozycja(nazwa: "x", groszy: g)]) == g)
}
@Test func celowoZly() throws { #expect(try suma([]) == 1) }
```
```bash
swift test < /dev/null; echo $?                 # 6,3 s z kompilacją; kod 1
swift test --filter sumaGroszy < /dev/null      # Test run with 1 test passed
swift test --xunit-output wynik.xml < /dev/null # powstaje wynik-swift-testing.xml (JUnit dla CI)
```
Wynik: `✘ Test celowoZly() recorded an issue at KasaTests.swift:13:33: Expectation failed: try
suma([]) == 1` — `#expect` pokazuje wyrażenie i miejsce; pozostałe `✔`. Uwaga: w tym samym logu
XCTest wypisuje `Test Suite 'All tests' passed` (brak testów XCTest) — o wyniku decyduje kod wyjścia
i linia `✘ Test run with 4 tests failed`, nie pierwsza linia „passed”.

**Przepis 14 — sanitizery.**
- `swift build --sanitize=address` — działa (0,9 s dla małej biblioteki); używaj w testach kodu z
  `UnsafePointer`/C-interop.
- `swift test --sanitize=thread` — **nie linkuje się** na tym serwerze: `undefined reference to
  __sanitizer::struct_termio_sz` z `libclang_rt.tsan-x86_64.a` (runtime clang 17 z toolchainu Swift
  vs glibc 2.43 systemu). Wyścigi wykrywaj inaczej: ścisła kontrola współbieżności Swift 6
  (`Sendable`, aktory) i przegląd miejsc `@unchecked Sendable`.
- `swift build -c release` — 1,7 s; testy wydajności zawsze na `-c release` (debug bywa
  wielokrotnie wolniejszy).

## 6. Jakość, wydajność, limity, typowe pułapki

- **PUŁAPKA GŁÓWNA POTWIERDZONA TESTEM — brak `-lm`** (przepis 4): każdy projekt Swift na tym
  serwerze używający funkcji matematycznych zmiennoprzecinkowych **wymaga** `-Xlinker -lm` przy
  `build`/`run`/`test`, inaczej kompilacja kończy się błędem linkera, który **wygląda** jak problem z
  samym kodem, a jest specyfiką konfiguracji linkera tego serwera.
- **Pułapka struktury katalogów przy przejściu z 1 na 2+ celów** (przepis 3): SwiftPM 6.1 toleruje
  płaską strukturę `Sources/` tylko dla pojedynczego celu — dodanie drugiego wymaga ręcznej migracji
  do podkatalogów per-cel.
- **Pułapka konsumowania stdin w skryptach potokowych** (sekcja 3, jak w skillu `elixir`): zawsze
  `< /dev/null` dla `swift`/`sourcekit-lsp` w takich skryptach.
- **Pułapka `swift format lint` z kodem wyjścia `0` mimo ostrzeżeń** (przepis 9): nie polegaj na
  samym kodzie wyjścia jako bramce jakości bez sprawdzenia treści wyjścia.
- **Wydajność potwierdzona**: kompilacja trywialnego pakietu dwucelowego — 2,6–2,9 s (debug), budowa
  release tego samego pakietu — poniżej 1 s (mniej plików do przebudowania, cache). Nie jest to
  czas porównywalny z `elixir -e`/skryptami interpretowanymi (Swift zawsze kompiluje do kodu
  natywnego) — dla zadań wymagających wielu szybkich iteracji rozważ, czy Swift jest właściwym
  wyborem, czy zadanie lepiej pasuje do języka skryptowego.
- **Jakość na poziomie studia**: przed oddaniem kodu Swift klientowi/do repozytorium —
  `swift format lint` (styl, sprawdzenie treści wyjścia, nie tylko kodu) → `swift build -Xlinker -lm`
  (kompilacja bez cichych obejść) → `swift test -Xlinker -lm` (zachowanie, framework Swift Testing z
  czytelną diagnostyką `#expect`).
- **Pułapka pamięci podręcznej zależności między zadaniami**: `swift package resolve`/`swift build`
  z zależnościami zewnętrznymi zapisuje pobrane repozytoria w globalnej pamięci podręcznej SwiftPM
  (`~/.cache/org.swift.swiftpm` w typowej konfiguracji Linux) — potwierdzone w przepisie 13
  (`Fetched ... from cache`, 1,1 s zamiast pełnego klonowania) — kolejne zadania agenta używające tej
  samej zależności skorzystają z już pobranej kopii bez ponownego sięgania po sieć, o ile katalog
  domowy między zadaniami jest zachowany (zależy od konfiguracji piaskownicy zadania).
- **Limit**: brak SDK platform Apple (iOS/macOS/watchOS/tvOS) na tym serwerze — ograniczenie
  fundamentalne, nie do obejścia konfiguracją; Swift tutaj to wyłącznie logika niezależna od
  platformy i narzędzia serwerowe/CLI.

- **`swift build`/`swift test` → `hyperfine`**: dla porównania wydajności dwóch implementacji tego
  samego algorytmu (np. wersja przed/po optymalizacji) zbuduj obie w trybie `-c release` i zmierz
  `hyperfine ./wersja-a ./wersja-b` zamiast polegać na subiektywnym "wydaje się szybsze".

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`swift format` → `lefthook`**: krok `pre-commit` sprawdzający styl (`swift format lint`,
  parsując obecność `warning:`/`error:` w wyjściu — pamiętaj o pułapce kodu wyjścia powyżej) —
  ten sam wzorzec co `reuse lint`/`taplo lint`/`mix format --check-formatted` w innych skillach tej
  partii.
- **`swift package describe --type json` → własne narzędzia**: struktura celów/zależności bez
  parsowania `Package.swift` (który jest **kodem Swift**, nie zwykłym plikiem konfiguracyjnym jak
  `Cargo.toml`/`mix.exs`) — jedyny niezawodny sposób odczytania struktury projektu programowo bez
  uruchamiania interpretera Swift na samym pliku manifestu.
- **`sourcekit-lsp` → konfiguracja edytora/agenta**: analogicznie do `expert` (skill `elixir`) —
  główna wartość to potwierdzenie poprawnego startu i znajomość dostępnych `capabilities` do wpięcia
  w klienta LSP używanego przez agenta.
- **Weryfikacja wyniku dla agenta**: `swift build`/`swift test` — kod wyjścia `0`/`1` (uważaj na
  pułapkę potoku do `tail` znaną z innych skilli tej partii — zawsze weryfikuj bez pośredniczącego
  `| tail`); `.build/release/BINARKA` + `file` jako potwierdzenie, że artefakt końcowy faktycznie
  powstał i jest plikiem wykonywalnym ELF dla Linuksa; `swift format lint` — obecność `warning:` w
  tekście, nie sam kod wyjścia.

- **Programy wiersza poleceń z argumentami**: wzorzec z przepisu 13 (`swift-argument-parser`,
  biblioteka oficjalna Apple) to standardowy sposób budowy CLI w Swift — deklaratywne `@Argument`/
  `@Option`/`@Flag` zamiast ręcznego parsowania `CommandLine.arguments`, z automatycznym `--help`
  wygenerowanym z adnotacji. Dobry pierwszy wybór, gdy zadanie to "napisz narzędzie wiersza poleceń w
  Swift", zamiast pisania własnego parsera argumentów od zera.

Brak modeli AI. Jedyny ruch sieciowy — pobranie zależności gita przy pierwszym `swift package
resolve`/`swift build` z zależnościami (przepis 13), przez port 443, jak każdy inny ruch HTTPS w
piaskownicy; praca lokalna (przepisy 1–12) w pełni offline.

## 8. Licencja

Swift (kompilator, SwiftPM, `swift-format`, `sourcekit-lsp`) — Apache License 2.0 z wyjątkiem środowiska
uruchomieniowego (Swift Runtime Exception, dotyczy statycznego linkowania runtime'u) — bez ograniczeń
użycia komercyjnego w praktyce, bez opłat licencyjnych. Brak modeli AI, brak
zależności od sieci przy zwykłej pracy lokalnej (poza ewentualnym pobraniem zależności pakietu z gita,
nietestowanym osobno w tej partii, ale mechanicznie analogicznym do `mix deps.get`/`cargo build`
pobierających zależności ze zdalnych repozytoriów).
