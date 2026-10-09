---
name: dotnet-sdk
description: "Polecenie `dotnet` (.NET SDK 10) — tworzenie, budowanie, testowanie i publikowanie zwykłych (niemobilnych) projektów C#/.NET — konsola, biblioteka klas, ASP.NET Core, testy xUnit, wieloprojektowe rozwiązania. Sięgaj po ten skill przy „stwórz/zbuduj projekt .NET/C#”, „napisz i uruchom testy jednostkowe w .NET”, „opublikuj samodzielną (self-contained) aplikację .NET dla Linuksa”, „dodaj pakiet NuGet”, „sformatuj kod C#”, „prosta aplikacja WWW ASP.NET Core (minimal API)”. Do MAUI/Android, serwera języka C# (csharp-ls) i debugera .NET (netcoredbg) osobny skill `dotnet` — ten dotyczy zwykłego polecenia `dotnet`."
---

# dotnet-sdk — .NET SDK 10 (konsola, biblioteki, testy, ASP.NET Core)

## 1. Do czego służy i kiedy sięgać

`dotnet` (`/danaco-nexus/danaco-programs/bin/dotnet`, .NET SDK 10.0.401 z `kod/dotnet-maui/program`) — pełny cykl życia **zwykłego** projektu
C#/.NET: szkielet z szablonu, kompilacja, testy, publikacja, zarządzanie pakietami NuGet i
rozwiązaniami wieloprojektowymi. Obejmuje też lekkie ASP.NET Core (minimalne API) bez pełnego MVC.

**Rozgraniczenie względem innego skilla o podobnej nazwie (ważne, potwierdzone czytając jego
opis):** skill `dotnet` w tym samym rejestrze dotyczy **wyłącznie** trzech specjalistycznych
narzędzi — `dotnet-maui` (osobny SDK z obciążeniem MAUI/Android), `csharp-ls` (serwer języka C#/LSP)
i `netcoredbg` (debuger) — a jego własny opis jawnie odsyła zwykłe projekty (konsola, ASP.NET Core,
biblioteki klas) do **zwykłego `dotnet`**, czyli właśnie do tego skilla. Nazwa `dotnet-sdk`
(zamiast naturalnego `dotnet`) wynika z tego, że identyfikator `dotnet` był już zajęty w
katalogu roboczym przez tamten skill w chwili pisania tego — nie jest to duplikat ani pomyłka.

**Mocne strony potwierdzone testem:**
- Pełny cykl **od zera do działającej, samodzielnej aplikacji Linux** jednym zestawem poleceń:
  `new` → `build`/`test` → `publish --self-contained` → gotowy plik ELF **bez wymogu zainstalowanego
  środowiska .NET** na maszynie docelowej (przepis 10).
- **`dotnet new sln` w .NET 10 tworzy nowy format `.slnx`** (XML, czytelny dla człowieka), nie
  klasyczny `.sln` — potwierdzone bezpośrednim testem; krótszy, prostszy do ręcznej edycji/przeglądu
  w code review niż stary format (przepis 6).
- Dostęp do **prawdziwego NuGet.org** potwierdzony bezpośrednim testem (`dotnet add package`
  pobrało i zainstalowało rzeczywisty pakiet) — w przeciwieństwie do wielu innych środowisk
  dziedzinowych tego serwera (offline), praca z zależnościami zewnętrznymi w C#/.NET działa od ręki.
- `dotnet format` (wbudowany od SDK 6+, nie osobny pakiet) porządkuje styl kodu bez konfiguracji.

**Kiedy NIE używać i czym zastąpić:**
- Aplikacje MAUI/Android, nawigacja LSP po kodzie C#, debugowanie z pułapkami → skill `dotnet`
  (`dotnet-maui`/`csharp-ls`/`netcoredbg`) — ten skill **nie** obejmuje tych trzech narzędzi.
- Pełne ASP.NET Core MVC/Razor Pages/Blazor z widokami → szablony `mvc`/`webapp`/`blazor` istnieją
  (przepis 5 pokazuje pełną listę), ale nie były testowane w tej partii poza minimalnym `web`
  (przepis 12) — traktuj jako obecne, nietestowane rozszerzenie tego samego mechanizmu `dotnet new`.
- Kompilacja natywna AOT/trimming zaawansowany, publikacja wieloplatformowa jednym poleceniem →
  poza zakresem tej partii testów; `dotnet publish` z `-r <RID>` (przepis 10) pokrywa jeden,
  konkretny cel na raz.

## 2. Uruchamianie na serwerze Nexusa

```
$ dotnet --version
10.0.401
$ dotnet --list-sdks
10.0.401 [/danaco-nexus/danaco-programs/kod/dotnet-maui/program/sdk]
$ dotnet --list-runtimes
Microsoft.AspNetCore.App 10.0.12 [/danaco-nexus/danaco-programs/kod/dotnet-maui/program/shared/Microsoft.AspNetCore.App]
Microsoft.NETCore.App 10.0.12 [/danaco-nexus/danaco-programs/kod/dotnet-maui/program/shared/Microsoft.NETCore.App]
```

Praca lokalna, bezokienna; **dostęp do sieci potwierdzony** (NuGet.org osiągalny — inaczej niż
większość środowisk dziedzinowych tego serwera). SDK jest wspólny z `dotnet-maui` (ma obciążenie maui-android; budowa MAUI —
skill `dotnet`); zwykłe projekty go nie używają. Pakiet apt `dotnet-sdk-10.0` usunięto 01.10.2026.

## 3. Przegląd komend

| Komenda | Zastosowanie |
|---|---|
| `new <szablon> -o <katalog> -n <nazwa>` | szkielet nowego projektu (przepisy 2, 3, 6, 7, 12) |
| `new list` | pełna lista dostępnych szablonów (przepis 5) |
| `build` | kompilacja jawna, bez uruchamiania (przepis 4) |
| `run` | kompilacja + uruchomienie w jednym kroku (przepis 2) |
| `test` | uruchomienie testów jednostkowych (VSTest, przepis 8) |
| `publish -c Release -r <RID> --self-contained true -o <katalog>` | publikacja samodzielnej aplikacji (przepis 10) |
| `add package <nazwa>` | dodanie zależności NuGet (przepis 9) |
| `add reference <plik.csproj>` | referencja między projektami (przepis 7) |
| `sln <plik> add/list` | zarządzanie rozwiązaniem wieloprojektowym (przepis 6) |
| `format` | automatyczne formatowanie kodu C# (przepis 11) |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `dotnet-sdk/proby/`.

### Przepis 1 — wersje i zainstalowane SDK/runtime

```
$ dotnet --version
10.0.112
$ dotnet --list-runtimes
Microsoft.AspNetCore.App 10.0.12 [...]
Microsoft.NETCore.App 10.0.12 [...]
```
**Wynik potwierdzony testem:** jedno SDK (10.0.112), dwa runtime'y współdzielone (ASP.NET Core i
podstawowy .NETCoreApp) — wystarczające do wszystkich przepisów poniżej bez doinstalowywania
niczego.

### Przepis 2 — nowy projekt konsolowy i uruchomienie

```
$ dotnet new console -o konsola -n Konsola --no-restore
Pomyślnie utworzono szablon "Aplikacja konsoli".
$ cat konsola/Program.cs
// See https://aka.ms/new-console-template for more information
Console.WriteLine("Hello, World!");
$ cd konsola && dotnet run
Hello, World!
```
**Wynik potwierdzony testem:** `dotnet run` samodzielnie wykonuje **przywrócenie pakietów +
kompilację + uruchomienie** w jednym poleceniu (mimo `--no-restore` przy `new`, które dotyczyło
tylko etapu tworzenia szablonu, nie późniejszego `run`) — właściwe polecenie do szybkiej pętli
programista-edytuje-uruchamia, bez ręcznego `build` pośredniego.

### Przepis 3 — biblioteka klas

```
$ dotnet new classlib -o biblioteka -n Biblioteka --no-restore
Pomyślnie utworzono szablon "Biblioteka klas".
$ cat biblioteka/Class1.cs
namespace Biblioteka;
public class Class1 { }
```
**Wynik potwierdzony testem:** szablon domyślny .NET 10 używa **file-scoped namespace**
(`namespace Biblioteka;` bez nawiasów klamrowych) — nowoczesna, zwięzła składnia C# 10+ jako
domyślna dla nowych plików, nie starszy blokowy styl `namespace X { ... }`.

### Przepis 4 — jawny `build` i struktura katalogu wyjściowego

```
$ cd konsola && dotnet build
Konsola -> .../konsola/bin/Debug/net10.0/Konsola.dll
Kompilacja powiodła się. Ostrzeżenia: 0  Liczba błędów: 0
```
**Wynik potwierdzony testem:** ścieżka wyjściowa `bin/<Konfiguracja>/<TargetFramework>/` —
`bin/Debug/net10.0/Konsola.dll` — przewidywalna, budowana z trzech składników (typ konfiguracji,
framework docelowy), przydatna przy pisaniu skryptów CI, które muszą znaleźć artefakt bez
parsowania logu builda.

### Przepis 5 — `dotnet new list`: pełna lista szablonów

```
$ dotnet new list
Aplikacja internetowa ASP.NET Core (Model-View-Controller)   mvc         Web/MVC
Aplikacja internetowa Blazor                                  blazor      Web/Blazor/WebAssembly
Aplikacja konsoli                                              console    Common/Console
ASP.NET Core — puste                                           web        Web/Empty
Biblioteka klas                                                classlib   Common/Library
Element testowy NUnit                                          nunit-test Test/NUnit
...
```
**Wynik potwierdzony testem:** interfejs w pełni **spolszczony** (nazwy szablonów, kategorie —
komunikaty SDK respektują lokalizację systemu), kolumna „Skrócona nazwa" to dokładnie to, czego
używa się po `dotnet new <tu>` (`mvc`, `blazor`, `console`, `web`, `classlib`, `nunit-test`...) —
najszybszy sposób odkrycia dostępnych punktów startowych bez szukania w dokumentacji online.

### Przepis 6 — rozwiązanie wieloprojektowe: potwierdzona zmiana formatu na `.slnx` w .NET 10

```
$ dotnet new sln -o . -n Moje --no-restore
Błąd: nieprawidłowe opcje: --no-restore
$ dotnet new sln -o . -n Moje
Pomyślnie utworzono szablon "Plik rozwiązania".
$ ls *.sln*
Moje.slnx
$ dotnet sln Moje.slnx add konsola/Konsola.csproj biblioteka/Biblioteka.csproj
Dodano projekt „konsola/Konsola.csproj” do rozwiązania.
Dodano projekt „biblioteka/Biblioteka.csproj” do rozwiązania.
$ cat Moje.slnx
<Solution>
  <Folder Name="/biblioteka/"><Project Path="biblioteka/Biblioteka.csproj" /></Folder>
  <Folder Name="/konsola/"><Project Path="konsola/Konsola.csproj" /></Folder>
</Solution>
$ dotnet build Moje.slnx
Kompilacja powiodła się.
```
**Dwie potwierdzone testem pułapki naraz:** (1) `--no-restore` **nie jest prawidłową opcją** dla
szablonu `sln` (kod wyjścia 127, jasny komunikat błędu) — w przeciwieństwie do `console`/`classlib`/
`xunit`, plik rozwiązania nie ma niczego do przywrócenia, więc ta flaga tam po prostu nie istnieje;
(2) **`dotnet new sln` w .NET 10 tworzy plik `Moje.slnx`, NIE `Moje.sln`** — próba
`dotnet sln Moje.sln add ...` kończy się „Nie można odnaleźć rozwiązania ani katalogu «Moje.sln»",
bo taki plik nigdy nie powstał. Nowy format `.slnx` (czysty XML, brak GUID-ów, brak sekcji
`GlobalSection`) jest znacznie czytelniejszy w code review niż klasyczny `.sln` — `dotnet sln`/
`dotnet build` obsługują go identycznie jak stary format, wystarczy podać właściwe rozszerzenie.

### Przepis 7 — projekt testowy xUnit z referencją do biblioteki

```
$ dotnet new xunit -o testy -n Testy --no-restore
Pomyślnie utworzono szablon "xUnit — projekt testowy".
$ cd testy && dotnet add reference ../biblioteka/Biblioteka.csproj
Do projektu zostało dodane odwołanie „..\biblioteka\Biblioteka.csproj".
```
**Wynik potwierdzony testem:** `add reference` działa międzyprojektowo niezależnie od tego, czy
oba projekty należą do wspólnego `.slnx` — sama referencja w pliku `.csproj` wystarcza do kompilacji
krzyżowej; komunikat potwierdzenia używa zapisu ze ukośnikiem wstecznym (`..\biblioteka\...`) mimo
pracy na Linuksie — kosmetyczna niespójność narzędzia, nie błąd funkcjonalny.

### Przepis 8 — `dotnet test`: rzeczywiste uruchomienie testów

```
$ cd testy && dotnet test
Przebieg testu dla: .../testy/bin/Debug/net10.0/Testy.dll (.NETCoreApp,Version=v10.0)
Wersja 18.0.2 (x64) VSTest
Powodzenie!  — niepowodzenie: 0, powodzenie: 1, pominięto: 0, łącznie: 1, czas trwania: 4 ms
```
**Wynik potwierdzony testem:** `dotnet test` samodzielnie przywraca **wszystkie** zależne pakiety
(silnik xUnit, VSTest) z NuGet.org, buduje zarówno projekt testowy, jak i referencjonowaną
bibliotekę, i uruchamia je silnikiem VSTest 18.0.2 — pojedynczy, w pełni automatyczny krok od
świeżo wygenerowanego szablonu do zielonego wyniku testu.

### Przepis 9 — `dotnet add package`: rzeczywisty pakiet z NuGet.org

```
$ cd biblioteka && dotnet add package Newtonsoft.Json
info :   GET https://api.nuget.org/v3/registration5-gz-semver2/newtonsoft.json/index.json
info :   OK ... 173 ms
info : Zainstalowano Newtonsoft.Json 13.0.4 ...
$ cat Biblioteka.csproj
<ItemGroup>
  <PackageReference Include="Newtonsoft.Json" Version="13.0.4" />
</ItemGroup>
```
**Wynik potwierdzony testem:** realne zapytanie sieciowe do `api.nuget.org`, pobranie i
zainstalowanie **najnowszej** wersji (13.0.4, rozstrzygnięte automatycznie bez podania numeru) do
pamięci podręcznej konta `$NUGET_PACKAGES` (`/danaco-nexus/danaco-cache/konta/<konto>/nuget/packages`, ustawia nakładka) — dostęp do sieci na tym serwerze dla
`dotnet` jest w pełni otwarty (weryfikowane też bezpośrednio: `curl https://api.nuget.org/v3/
index.json` → kod 200), inaczej niż w wielu izolowanych środowiskach Pythona tego rejestru.

### Przepis 10 — `dotnet publish`: samodzielna aplikacja natywna (self-contained)

```
$ cd konsola && dotnet publish -c Release -r linux-x64 --self-contained true -o publikacja
Konsola -> .../konsola/bin/Release/net10.0/linux-x64/Konsola.dll
Konsola -> .../konsola/publikacja/
$ file publikacja/Konsola
publikacja/Konsola: ELF 64-bit LSB pie executable, x86-64, ..., dynamically linked, stripped
```
**Wynik potwierdzony testem:** wynikowy katalog zawiera prawdziwy, samodzielny plik wykonywalny
`Konsola` (ELF, 78 256 B) **razem z całym potrzebnym runtime'em .NET** (`Microsoft.CSharp.dll`,
`Microsoft.VisualBasic.Core.dll` i inne biblioteki bazowe, łącznie ~80 MB) — gotowy do uruchomienia
na dowolnej maszynie Linux x86-64 **bez** zainstalowanego .NET, tylko `./Konsola`. `-r linux-x64`
(Runtime Identifier) jest obowiązkowe przy `--self-contained true`.

### Przepis 11 — `dotnet format`: automatyczne formatowanie kodu C#

```
$ echo 'class   Zle   {   int x=1;}' >> Program.cs
$ dotnet format
$ tail -1 Program.cs
class Zle { int x = 1; }
```
**Wynik potwierdzony testem:** wielokrotne spacje wokół nazw/nawiasów i brak spacji wokół `=`
naprawione automatycznie do stylu zgodnego z domyślnym `.editorconfig` (wbudowanym w SDK, bez
własnej konfiguracji) — wbudowane w SDK od wersji 6, nie wymaga osobnej instalacji narzędzia
(w przeciwieństwie do np. `black`/`ruff` w Pythonie na tym serwerze, które są osobnymi pakietami).

### Przepis 12 — ASP.NET Core minimal API: serwer WWW w pięciu liniach

```
$ dotnet new web -o aplikacja-web -n AplikacjaWeb
$ cat aplikacja-web/Program.cs
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();
app.MapGet("/", () => "Hello World!");
app.Run();
$ cd aplikacja-web && dotnet run --urls http://127.0.0.1:5299 &
Now listening on: http://127.0.0.1:5299
$ curl -s http://127.0.0.1:5299/
Hello World!
```
**Wynik potwierdzony testem:** szablon `web` (ASP.NET Core „puste") generuje kompletną,
uruchamialną aplikację WWW w **pięciu liniach kodu** — `--urls` nadpisuje domyślny port/adres bez
edycji `launchSettings.json`, żądanie HTTP realnie potwierdzone (`curl` → `200`, treść „Hello
World!") na serwerze bezokiennym, bez żadnej dodatkowej konfiguracji headless (ASP.NET Core Kestrel
nie wymaga trybu bezokiennego — działa natywnie jako proces serwerowy).

## 4a. Jakość kodu i wyniku — bramki i decyzje (sprawdzone 01.10.2026)

### Ostrzeżenia kompilatora jako bramka

Szablony .NET 10 mają w `.csproj` `<Nullable>enable</Nullable>` i `<ImplicitUsings>enable</ImplicitUsings>`.
Kod `string? s = null; Console.WriteLine(s.Length);` z nieużywaną zmienną daje przy `dotnet build`
tylko ostrzeżenia `CS8602` (wyłuskanie możliwego null) i `CS0168` — build przechodzi, kod 0.

```bash
dotnet build --no-incremental -warnaserror     # te same ostrzeżenia jako 4 × error CS…, kod 1
```

**Pułapka:** bez `--no-incremental` ponowny build niezmienionego projektu nie kompiluje plików
i `-warnaserror` niczego nie zgłasza (sprawdzone: „Liczba błędów: 0”). W CI i przed oddaniem kodu:
czysty build z `-warnaserror` albo na stałe w `.csproj`:
`<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` i `<AnalysisLevel>latest-recommended</AnalysisLevel>`
(włącza analizatory jakości CA…). Ostrzeżenia nullable (`CS86xx`) poprawiaj, nie wyciszaj `!`.

### Pokrycie testami — czytaj gałęzie, nie tylko linie

```bash
dotnet test --collect:"XPlat Code Coverage"     # szablon xunit ma już coverlet.collector
# → TestResults/<guid>/coverage.cobertura.xml
grep -oE '<method name="[^"]*"[^>]*line-rate="[^"]*" branch-rate="[^"]*"' TestResults/*/coverage.cobertura.xml
```

Sprawdzone (4 s z budową): metoda `Abs(int x) => x < 0 ? -x : x` testowana tylko dla `-3` dała
`line-rate="1"` i `branch-rate="0.5"` — linia „pokryta”, a gałąź `x >= 0` nigdy nie wykonana.
Druga metoda zapisana w tej samej linii nie pojawiła się w raporcie osobno — pokrycie liniowe jest
ślepe na kod jednoliniowy. Kryterium: `branch-rate` dla logiki biznesowej, raport Cobertura czytaj jak w skillu
`pokrycie-testami-c-cpp` (`reportgenerator` nie jest zainstalowany na serwerze).

### Publikacja — który wariant (pomiar na „Hello World”, linux-x64)

| Wariant | Polecenie (`dotnet publish -c Release -r linux-x64 …`) | Rozmiar | Plików | Czas | Uruchomienie |
|---|---|---|---|---|---|
| zależny od frameworka | `--self-contained false` | 108 KB | 5 | <1 s | wymaga runtime .NET (patrz niżej) |
| samodzielny | `--self-contained true` | 80 MB | 192 | 2 s | `./K` wszędzie na Linux x64 |
| jeden plik | `… -p:PublishSingleFile=true` | 71 MB | 2 | 1 s | start 0,06 s |
| jeden plik + przycięcie | `… -p:PublishTrimmed=true` | 15 MB | 2 | 4 s | działa; refleksja może się zepsuć |
| Native AOT | `-p:PublishAot=true` | 1,2 MB (+ 2,9 MB `.dbg`) | 2 | 5 s | start ~0 s, bez JIT |

Decyzje: na serwer, gdzie .NET jest — zależny od frameworka; dla klienta bez .NET — jeden plik;
narzędzie CLI uruchamiane często i krótko — Native AOT (wymaga `clang`, jest w PATH); biblioteki z
refleksją/serializacją bez generatorów źródeł (Newtonsoft.Json, stare ORM) — bez przycinania i AOT
albo z testem całej aplikacji po publikacji (ostrzeżenia `IL2026`/`IL3050` przy publikacji to
sygnał, że coś zostanie wycięte).

**Pułapka na tym serwerze:** systemowego .NET nie ma (pakiet apt usunięty 01.10.2026), więc
aplikacja zależna od frameworka uruchomiona wprost (`./out/K`) kończy się `You must install .NET to
run this application … .NET location: Not found`. Uruchamiaj ją `dotnet K.dll` (nakładka ustawia
`DOTNET_ROOT`) albo `DOTNET_ROOT=/danaco-nexus/danaco-programs/kod/dotnet-maui/program ./K`.

## 5. Jakość, wydajność, limity, typowe błędy

- **Potwierdzona testem pułapka: `.NET 10` `dotnet new sln` tworzy `.slnx`, nie klasyczny `.sln`**
  (przepis 6) — skrypty/dokumentacja pisane pod starsze .NET, które zakładają nazwę pliku
  `NazwaRozwiazania.sln`, **muszą** zostać zaktualizowane pod `.slnx`, inaczej kolejne polecenia
  `dotnet sln NazwaRozwiazania.sln ...` zawiodą z mylącym komunikatem „nie można odnaleźć
  rozwiązania" (plik faktycznie nie istnieje pod tą nazwą, nie jest to problem uprawnień/ścieżki).
- **`--no-restore` nie jest uniwersalną flagą wszystkich szablonów `dotnet new`** (przepis 6) —
  działa dla szablonów z zależnościami NuGet (`console`, `classlib`, `xunit`), ale **nie istnieje**
  dla `sln` (który niczego nie przywraca) — sprawdź `dotnet new <szablon> -h` przy niepewności,
  zamiast zakładać identyczny zestaw flag dla każdego szablonu.
- **Dostęp do sieci jest otwarty i aktywnie używany przez `dotnet`** (przepisy 8, 9) — w
  przeciwieństwie do wielu środowisk Pythona tego serwera (offline by design), `dotnet
  restore`/`test`/`add package` **będą** próbowały sięgnąć do `api.nuget.org` przy pierwszym użyciu
  pakietu; przy pracy bez sieci (odcięty segment) trzeba wcześniej zasilić lokalny cache `$NUGET_PACKAGES` albo skonfigurować offline feed, inaczej te polecenia zawiodą przez timeout, nie przez
  błąd składni.
- **Publikacja self-contained jest znacznie większa niż framework-dependent** (przepis 10) — ~80 MB
  na sam trywialny „Hello World" (cały runtime dołączony) kontra pojedyncze KB przy zwykłym
  `dotnet build`; przy wielu wdrożeniach tej samej maszyny docelowej z zainstalowanym .NET,
  framework-dependent (`--self-contained false`, domyślne) jest znacznie oszczędniejsze.
- **Wydajność potwierdzona testem:** pojedynczy `build` trywialnego projektu — ułamek sekundy
  (0,43 s z zimnym cache przywracania); `dotnet test` z przywróceniem pakietów xUnit od zera — kilka
  sekund; `publish --self-contained` — rząd kilkunastu sekund (dominuje kopiowanie ~80 MB runtime'u,
  nie kompilacja).

## 6. Łączenie z innymi programami

- **CI dla biblioteki .NET**: `dotnet format --verify-no-changes` (tryb kontrolny, nie naprawczy —
  potwierdzone testem: kod wyjścia `2` przy niesformatowanym pliku, `0` gdy czysto, szczegóły w
  `references/format-ci-i-cache-nuget.md`) → `dotnet build` → `dotnet test` → `dotnet publish` —
  cztery bramki jednym narzędziem, bez dodatkowych zależności.
- **Kontener aplikacji .NET**: `dotnet publish --self-contained` (przepis 10) daje gotowy plik
  wykonywalny do skopiowania do minimalnego obrazu (`scratch`/`distroless`) bez warstwy .NET SDK w
  ogóle — mniejszy finalny obraz niż oparcie się na oficjalnym obrazie `mcr.microsoft.com/dotnet/sdk`.
- **Analiza bezpieczeństwa zależności**: `dotnet list package --vulnerable` (potwierdzone testem,
  `references/format-ci-i-cache-nuget.md` — realne zapytanie do bazy podatności NuGet, ta sama baza
  widoczna już w logu przepisu 9) jako uzupełnienie `osv-scanner`/`trivy` (rejestr Bezpieczeństwo)
  dla projektów .NET.
- **Debugowanie opublikowanej aplikacji**: skompilowany self-contained plik z przepisu 10 to
  dokładnie ten rodzaj artefaktu, który podłącza `netcoredbg` (skill `dotnet`) do ustawienia
  pułapki i sprawdzenia zmiennych bez własnego kodu diagnostycznego.

## 7. Licencja

.NET SDK: **licencja MIT** (.NET Foundation and Contributors) — w pełni wolne, otwarte
oprogramowanie, bez ograniczeń użycia komercyjnego w projektach Danaco.
