---
skill: maszyna-windows
danaco-id: danaco-id-1038
program: maszyna-windows
plik: references/dotnet-and-maui.md
temat: "Budowa, testy i publikacja aplikacji .NET na Windows: konsola, WPF, WinForms, WinUI 3, MAUI-Windows"
---

# .NET na Windows

Kiedy czytać ten plik: budujesz albo testujesz aplikację .NET w maszynie Windows, w szczególności interfejs graficzny albo MAUI.

## Wybór zestawu SDK

Wzorzec ma .NET SDK 8.0.425 i 10.0.401. Wersję wymusza `global.json` w projekcie; bez niego `dotnet` bierze najnowszą (10). Sprawdź `dotnet --list-sdks` w sesji, zanim założysz wersję.

## Konsola, testy, publikacja

```bash
maszyna-windows ssh 'dotnet test -c Release --logger trx --results-directory TestResults'
maszyna-windows ssh 'dotnet publish -c Release -r win-x64 --self-contained false -o publish'
maszyna-windows pobierz publish TestResults --do ./wyniki-windows
```

- `--self-contained false` daje mały katalog zależny od środowiska .NET we wzorcu; `--self-contained true` daje komplet do uruchomienia na czystym Windows bez .NET (kilkadziesiąt MB).
- Pierwszy `restore` w czystej sesji pobiera pakiety z sieci (ok. 7 s dla konsoli). Kolejna sesja zaczyna od zera, bo warstwa znika po `stop`.
- Testy zapisują wynik `.trx`; pobierz je przed `stop` i czytaj kod wyjścia `dotnet test` (1 = porażka testu).

## WPF i WinForms

Budowa działa bez pulpitu, uruchomienie okna wymaga `--pulpit` (`references/dashboard-and-control.md`). Test interfejsu: zrzut przed, `vnc move X Y click 1`, zrzut po. Sprawdzono kliknięcie przycisku WPF widoczne na zrzucie.

## MAUI-Windows (WinUI 3)

Szablon `dotnet new maui` celuje także w Android i iOS, a we wzorcu jest tylko obciążenie `maui-windows`. Zostaw w pliku projektu jedną platformę:

```xml
<TargetFrameworks>net10.0-windows10.0.19041.0</TargetFrameworks>
```

```bash
maszyna-windows ssh 'dotnet build -f net10.0-windows10.0.19041.0 -p:WindowsPackageType=None'
```

Budowa trwa ok. 35 s z odtworzeniem pakietów. Uruchamiaj `bin\<konfiguracja>\net10.0-windows10.0.19041.0\win-x64\<Aplikacja>.exe` z `--pulpit`.

Pułapka: samo `dotnet publish -o` bez pakietu MSIX kończy się wyjątkiem `0xC000027B` w `Microsoft.UI.Xaml.dll`, bo brakuje `resources.pri`. Do wydania zbuduj pakiet MSIX (`references/installers.md`) albo skopiuj cały katalog wyjścia budowy, a nie sam plik `.exe`.

## Kiedy ten tryb nie wystarcza

Aplikacje Android i iOS z tego samego projektu MAUI nie zbudują się w tej maszynie. Android buduj na serwerze (dziedzina `mobilne`), iOS wymaga osobnego urządzenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-windows` · danaco-id-1038 · plik `references/dotnet-and-maui.md`
