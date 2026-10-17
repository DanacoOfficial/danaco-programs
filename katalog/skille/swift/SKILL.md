---
name: swift
description: "Swift 6.1.3 na Linuksie: kompilacja i uruchamianie skryptów (swift plik.swift), pakiety Swift Package Manager (swift package init, build, run, test, describe), testy Swift Testing z raportem JUnit, formater i linter swift format, serwer języka sourcekit-lsp, sanitizer adresów. Używaj zawsze, gdy zadanie dotyczy kodu Swift na serwerze: biblioteka logiki wspólna z aplikacją iOS, narzędzie wiersza poleceń, serwer HTTP (Vapor), testy, styl kodu, błąd linkera „DSO missing from command line”. Aplikacji iOS i macOS (UIKit, SwiftUI, Xcode) tu nie zbudujesz."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0894
  program: swift
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.1.3"
---

# swift

Toolchain Swift dla Linuksa: kompilator, Swift Package Manager (SwiftPM), `swift format` i
`sourcekit-lsp`. Język znasz; ten plik podaje to, co na tym serwerze działa inaczej niż w przykładach
z sieci: brak automatycznego `libm`, zamknięty katalog domowy, sanitizer wątków, który się nie linkuje.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `swift` → `/danaco-nexus/danaco-programs/kod/swift/program/bin/swift` (pakiet `swiftlang` 6.1.3) |
| wersja | `Swift version 6.1.3 (swift-6.1.3-RELEASE)`, cel `x86_64-pc-linux-gnu` |
| `swift format` | 601.0.0 (podkomenda toolchainu) |
| aliasy | `swiftc`, `swift-build`, `swift-run`, `swift-test`, `swift-package`, `sourcekit-lsp` |
| czasy | skrypt jednoplikowy 0,5 s; pierwsza budowa małego pakietu 8–12 s, `swift test` 15 s |

Kiedy co innego: aplikacja iOS, macOS, SwiftUI — tylko na macOS z Xcode, nie na tym serwerze;
logika mobilna współdzielona w Kotlinie — `kotlinc`, `gradle`; debugowanie binarki Swift — `lldb`;
porównanie wydajności dwóch wersji — `hyperfine` na budowach `-c release`.

## Zasady pracy

1. W skryptach i potokach dodawaj `< /dev/null` do `swift` i `sourcekit-lsp`: toolchain czyta
   standardowe wejście przy starcie i w skrypcie podawanym przez `bash -s` zjada jego resztę.
2. Ogranicz wątki budowy: `swift build -j 4` (serwer jest współdzielony).
3. Program wykonywalny, który używa matematyki zmiennoprzecinkowej bez `import Foundation`
   (`Double.rounded()`, `sqrt` z Glibc), nie linkuje się: `libm.so.6: error adding symbols: DSO missing
   from command line`. Dodaj `-Xlinker -lm` do `build`, `run` i `test`. Biblioteka i program
   z `import Foundation` budują się bez tej flagi.
4. Ostrzeżenia `~/.swiftpm/configuration is not accessible` są skutkiem zamkniętego katalogu domowego
   i nie psują budowy; pamięć pobranych zależności leży w `~/.cache/org.swift.swiftpm` (dowiązanie
   do pamięci konta).
5. `swift test` uruchamia XCTest i Swift Testing naraz. Log XCTest „All tests passed” przy zerze testów
   XCTest nic nie znaczy — decyduje kod wyjścia i wiersz `Test run with N tests passed|failed`.
6. Kontrola stylu wymaga `swift format lint --strict` (kod 1 przy ostrzeżeniach); bez `--strict`
   kod wyjścia jest 0.

## Przepisy

### Wersja i skrypt jednoplikowy

```bash przepis
swift --version < /dev/null
printf 'func dodaj(_ a: Int, _ b: Int) -> Int { a + b }\nprint("Suma: \\(dodaj(2, 3))")\n' > s.swift
swift s.swift < /dev/null
# oczekiwane: swift-6.1.3-RELEASE
# oczekiwane: Suma: 5
```

`swift plik.swift` kompiluje i uruchamia jeden plik bez pakietu — do szybkich prób.

### Program wykonywalny i błąd linkera `libm`

```bash przepis
# limit: 300
swift package init --type executable --name App < /dev/null > /dev/null
printf 'let x = Double(CommandLine.arguments.count) * 2.6\nprint("zaokr:", x.rounded())\n' > Sources/main.swift
(swift build -j 4 < /dev/null 2>&1 || true) | grep -m1 -o 'DSO missing from command line'
swift build -c release -j 4 -Xlinker -lm < /dev/null > /dev/null
.build/release/App
# oczekiwane: DSO missing from command line
# oczekiwane: zaokr: 3.0
```

Pakiet z jednym celem ma płaską strukturę `Sources/main.swift`. Drugi cel (np. `testTarget`) wymaga
podkatalogów `Sources/<Cel>/` i `Tests/<Cel>Tests/` — przenieś źródła przed dopisaniem celu.

### Biblioteka z testami Swift Testing i raportem JUnit

```bash przepis
# limit: 400
swift package init --type library --name Kasa < /dev/null > /dev/null
cp "$SKILL_DIR/assets/Kasa.swift" Sources/Kasa/
cp "$SKILL_DIR/assets/KasaTests.swift" Tests/KasaTests/
swift test -j 4 --xunit-output wynik.xml < /dev/null > log.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'Test run with 4 tests failed' log.txt
grep -m1 -o 'Expectation failed: try suma(\[\]) == 1' log.txt
ls wynik-swift-testing.xml
swift test -j 4 --filter sumaGroszy < /dev/null 2>&1 | grep -o 'Test run with 1 test passed'
# oczekiwane: kod=1
# oczekiwane: Test run with 4 tests failed
# oczekiwane: Expectation failed: try suma([]) == 1
# oczekiwane: wynik-swift-testing.xml
# oczekiwane: Test run with 1 test passed
```

Błędy modeluj jako `enum …: Error, Equatable`, wtedy `#expect(throws:)` sprawdza konkretny przypadek.
`--xunit-output wynik.xml` zapisuje raport Swift Testing do `wynik-swift-testing.xml` (JUnit dla CI).

### Formater i kontrola stylu

```bash przepis
printf 'struct  A{ var x:Int=1\n  func f()->Int{return x}\n}\n' > brzydki.swift
swift format lint brzydki.swift < /dev/null 2>&1 | grep -c 'warning: \[Spacing\]'
swift format lint --strict brzydki.swift < /dev/null > /dev/null 2>&1 || echo "strict=$?"
swift format -i brzydki.swift < /dev/null
head -2 brzydki.swift
# oczekiwane: 10
# oczekiwane: strict=1
# oczekiwane: var x: Int = 1
```

`swift format plik` bez `-i` wypisuje wynik na standardowe wyjście i nie zmienia pliku.
Własne reguły: `swift format dump-configuration > .swift-format`, potem `--configuration .swift-format`.

### Serwer języka sourcekit-lsp

```bash przepis
swift package init --type library --name Lsp < /dev/null > /dev/null
python3 "$SKILL_DIR/scripts/lsp-inicjalizacja.py" --katalog . sourcekit-lsp
# oczekiwane: definitionProvider
# oczekiwane: documentFormattingProvider
```

`sourcekit-lsp --version` nie istnieje (błąd „Unknown option”); wersję podaje `swift --version`.

### Opis pakietu dla skryptów

```bash przepis
swift package init --type library --name Opis < /dev/null > /dev/null
swift package describe --type json < /dev/null 2>/dev/null | jq -c '[.name, [.targets[].name]]'
# oczekiwane: ["Opis",["OpisTests","Opis"]]
```

`Package.swift` jest kodem Swift, więc strukturę pakietu odczytuj z `describe --type json`, nie z pliku.

### Zależność z repozytorium git

```bash przepis-bez-uruchomienia
# powód: pobiera repozytorium z sieci; po pierwszym pobraniu działa z ~/.cache/org.swift.swiftpm
swift package add-dependency https://github.com/apple/swift-argument-parser --from 1.3.0
swift package resolve < /dev/null
swift build -j 4 < /dev/null
```

SwiftPM nie ma centralnego rejestru: zależność to adres repozytorium i zakres wersji, a dokładne
wersje trafiają do `Package.resolved` — dołącz go do repozytorium projektu.

## Sanitizery

| Wywołanie | Wynik na serwerze (10.10.2026) |
|---|---|
| `swift build --sanitize=address` | działa — używaj przy `UnsafePointer` i współpracy z C |
| `swift test --sanitize=thread` | nie linkuje się: `undefined reference to __sanitizer::struct_termio_sz` (runtime clang toolchainu kontra glibc systemu) |

Wyścigi wykrywaj ścisłą kontrolą współbieżności Swift 6 (`Sendable`, aktory) i przeglądem miejsc
`@unchecked Sendable`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `DSO missing from command line`, `libm.so.6` | linker nie dołącza `libm` | `-Xlinker -lm` |
| `Sources/<Cel>: No such file` po dodaniu testów | płaska struktura pakietu jednocelowego | przenieś źródła do `Sources/<Cel>/` |
| CI zielone mimo ostrzeżeń stylu | `swift format lint` bez `--strict` | `--strict` |
| reszta skryptu `bash -s` nie wykonała się | toolchain zjadł standardowe wejście | `< /dev/null` |
| „All tests passed”, a test padł | wiersz XCTest przy zerze testów XCTest | czytaj kod wyjścia i wiersz Swift Testing |
| testy wydajności dają dziwne liczby | budowa debug | `-c release` |
| `--sanitize=thread` nie linkuje | niezgodny runtime TSan | aktory, `Sendable`, przegląd kodu |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/Kasa.swift`, `assets/KasaTests.swift` | gdy potrzebujesz małej biblioteki z błędem jako typem i testami Swift Testing (parametry, oczekiwany wyjątek, celowo zły test) |
| `scripts/lsp-inicjalizacja.py` | gdy trzeba sprawdzić, czy `sourcekit-lsp` (albo inny serwer LSP po stdio) startuje w katalogu projektu i jakie ma możliwości |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `swift` · danaco-id-0894 · plik `SKILL.md`
