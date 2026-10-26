---
skill: dotnet-maui
danaco-id: danaco-id-0937
program: dotnet-maui
plik: references/projekt-i-csproj.md
temat: "Struktura szablonu MAUI, pola csproj, wersje, ikona, ekran startowy i zależności"
---
# Projekt MAUI i csproj

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dostosowujesz szablon do aplikacji klienta: identyfikator pakietu, nazwa,
wersje, ikona, ekran startowy, zależności.

## Struktura szablonu `dotnet-maui new maui -n App`

| Element | Rola |
|---|---|
| `App.csproj` | konfiguracja projektu: cele, identyfikator, wersje, zasoby |
| `MauiProgram.cs` | punkt wejścia: rejestracja czcionek, usług, wtyczek |
| `App.xaml`, `AppShell.xaml` | zasoby globalne i powłoka nawigacji |
| `MainPage.xaml(.cs)` | strona startowa (widok i kod) |
| `Platforms/Android/` | `MainActivity.cs`, `AndroidManifest.xml`, `MainApplication.cs` |
| `Resources/` | `AppIcon`, `Splash`, `Images`, `Fonts`, `Styles` |

Na Linuksie szablon ma w `TargetFrameworks` tylko `net10.0-android` (cele iOS i Windows są
warunkowe). Katalogi `Platforms/iOS`, `MacCatalyst` i `Windows` pozostają w projekcie i nie są budowane.

## Pola csproj decydujące o aplikacji

| Pole | Znaczenie |
|---|---|
| `ApplicationId` | identyfikator pakietu (`pl.firma.aplikacja`), po publikacji niezmienny |
| `ApplicationTitle` | nazwa pod ikoną |
| `ApplicationDisplayVersion` | nazwa wersji widoczna dla użytkownika (`1.2.3`) |
| `ApplicationVersion` | kod wersji, liczba całkowita rosnąca z każdym wysłaniem do sklepu |
| `SupportedOSPlatformVersion` (android) | minimalny poziom systemu; szablon ma 21.0 |
| `MauiIcon` | ikona z `Resources/AppIcon` (tło i pierwszy plan) |
| `MauiSplashScreen` | ekran startowy z `Resources/Splash` i kolor tła |

Wartości można podać także w wierszu poleceń jako `-p:ApplicationId=…`, `-p:ApplicationDisplayVersion=…`,
`-p:ApplicationVersion=…`; wynik przejmuje APK (`aapt2 dump badging` pokazuje pakiet, `versionName`, `versionCode`).

## Zasady zmian w szablonie

Zmieniaj najpierw identyfikator i nazwę aplikacji, bo kolejne kroki (podpis, ikony, rejestracja w sklepie) zależą od tych
wartości, a późniejsza zmiana identyfikatora tworzy w sklepie nową, odrębną aplikację. Kolory, czcionki i style
konfiguruj w katalogu `Resources`, żeby strony XAML pozostały czytelne i niezależne od platformy.

## Zależności

Pakiety dodajesz `dotnet-maui add App package NAZWA` (restore wymaga sieci przy pierwszym użyciu).
Kod wspólny z innymi projektami .NET trzymaj w bibliotece `net10.0` i odwołuj się przez `ProjectReference`; dla
logiki bez interfejsu napisz testy xUnit zwykłym `dotnet test`, bo uruchomienie interfejsu wymaga emulatora.

## Uruchamianie na urządzeniu

Zbudowany `*-Signed.apk` instalujesz `adb install -r plik.apk` na emulatorze lub telefonie. Emulator na tym
serwerze wymaga KVM; bez urządzenia kończysz na budowie i kontroli pakietu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotnet-maui` · danaco-id-0937 · plik `references/projekt-i-csproj.md`
