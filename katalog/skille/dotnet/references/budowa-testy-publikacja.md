---
skill: dotnet
danaco-id: danaco-id-0695
program: dotnet
plik: references/budowa-testy-publikacja.md
temat: "Opcje dotnet build, test, publish, format i czytanie błędów kompilatora"
---

# Budowa, testy i publikacja

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz opcje budowy, testów lub publikacji albo gdy `dotnet build` zgłasza błąd, którego nie rozumiesz.

## Spis treści

1. Budowa
2. Testy
3. Publikacja
4. Formatowanie i analiza
5. Czytanie błędów

## 1. Budowa

| Cel | Polecenie |
|---|---|
| Debug (domyślnie) | `dotnet build` |
| Release | `dotnet build -c Release` |
| cichy wynik | `dotnet build -nologo -v q` |
| rozwiązanie lub jeden projekt | `dotnet build rozw.sln`, `dotnet build app/app.csproj` |
| ostrzeżenia jako błędy | `dotnet build -warnaserror` lub `TreatWarningsAsErrors` w `Directory.Build.props` |
| wymuszone ponowne wykonanie | `dotnet build --no-incremental` |
| bez restore (po udanym restore) | `dotnet build --no-restore` |

Wynik leży w `bin/<konfiguracja>/net10.0/`. Pierwsze budowanie w sesji uruchamia serwer kompilacji
w tle, kolejne są szybsze (poniżej sekundy dla małej konsoli).

## 2. Testy

`dotnet test` buduje i uruchamia projekt testowy (szablony `xunit`, `nunit`, `mstest`). Wynik kończy
się wierszem `Passed!  - Failed: 0, Passed: N, …`. Opcje: `--no-build` (po budowie), `--filter
"FullyQualifiedName~Nazwa"`, `--logger "trx"` (plik wyników), `--collect:"XPlat Code Coverage"`
(pokrycie, pakiet `coverlet.collector` jest w szablonie xunit). Kod wyjścia 1 oznacza nieudany test.

## 3. Publikacja

| Cel | Polecenie |
|---|---|
| katalog z wynikiem | `dotnet publish -c Release -o wyjscie` |
| zależna od środowiska | domyślnie; uruchomienie `dotnet wyjscie/app.dll` |
| samodzielna | `dotnet publish -c Release -r linux-x64 --self-contained true` |
| jeden plik | `-p:PublishSingleFile=true` (z `--self-contained`) |
| przycięta | `-p:PublishTrimmed=true` (z `--self-contained`; może uciąć refleksję) |

Pakiety środowiska uruchomieniowego dla opcji samodzielnych (`runtime pack`) są pobierane z NuGet przy
pierwszym użyciu — wymaga to sieci.

## 4. Formatowanie i analiza

`dotnet format --verify-no-changes` sprawdza styl z `.editorconfig` bez zmian w plikach (kod 2 przy
różnicach), a `dotnet format` naprawia. Analizatory Roslyn (`AnalysisLevel`, reguły `CA*`, `IDE*`)
działają w budowie; ich poziom ustawia `Directory.Build.props`.

## 5. Czytanie błędów

| Kod | Znaczenie | Typowa naprawa |
|---|---|---|
| `CS0029` | niezgodność typów | rzutowanie lub typ zmiennej |
| `CS0103` | nazwa nie istnieje w kontekście | brak `using` albo literówka |
| `CS8618` | niezainicjowane pole non-nullable | konstruktor, `required` lub `?` |
| `CS0219` | zmienna przypisana, ale nieużyta | usuń zmienną |
| `CA1822` | metodę można oznaczyć `static` | dodaj `static` |
| `NU1101` | brak pakietu w źródłach | nazwa pakietu, źródła, sieć |
| `NU1605` | obniżenie wersji pakietu | ujednolić wersje |
| `MSB1003` | brak pliku projektu w katalogu | podaj `.csproj` lub `.sln` |

Format wiersza: `plik(wiersz,kolumna): error KOD: opis [projekt]`; stały i parsowalny przy
`DOTNET_CLI_UI_LANGUAGE=en`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotnet` · danaco-id-0695 · plik `references/budowa-testy-publikacja.md`
