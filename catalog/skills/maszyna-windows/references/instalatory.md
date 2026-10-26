---
skill: maszyna-windows
danaco-id: danaco-id-1038
program: maszyna-windows
plik: references/instalatory.md
temat: "Instalatory MSI, NSIS i MSIX: budowa, cicha instalacja, kody wyjścia i sprawdzanie skutków"
---

# Instalatory na Windows

Kiedy czytać ten plik: budujesz instalator albo sprawdzasz, czy dostarczony instalator instaluje się, uruchamia program i odinstalowuje.

## MSI przez WiX 5

```bash
maszyna-windows ssh 'wix build Produkt.wxs -o produkt.msi'
maszyna-windows ssh '$p = Start-Process msiexec -ArgumentList "/i produkt.msi /qn /l*v instalacja.log" -Wait -PassThru; "kod: $($p.ExitCode)"'
maszyna-windows pobierz produkt.msi instalacja.log --do ./wyniki-windows
```

WiX 5.0.2 jest we wzorcu. Kody `msiexec`: 0 sukces, 1603 błąd krytyczny (w dzienniku szukaj `Return value 3` i czytaj kilka wierszy wcześniej), 1618 trwa inna instalacja, 1605 produkt nie jest zainstalowany, 3010 wymagany restart.

Odinstalowanie: `msiexec /x produkt.msi /qn /l*v odinstalowanie.log`. Test pełny to instalacja, uruchomienie programu, odinstalowanie i sprawdzenie, że katalog w `C:\Program Files` oraz wpisy w rejestrze zniknęły.

## NSIS

`makensis skrypt.nsi` buduje instalator. Cicha instalacja to `.\instalator.exe /S`, a odinstalowanie `"C:\Program Files\Produkt\Uninstall.exe" /S`. Kod wyjścia 0 oznacza powodzenie; instalator `/S` kończy się, zanim usunie własny plik odinstalowujący, więc przed sprawdzeniem katalogu odczekaj kilka sekund.

## MSIX

```bash
maszyna-windows ssh '$vs = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -products * -latest -property installationPath; cmd /c "`"$vs\Common7\Tools\VsDevCmd.bat`" -arch=x64 -no_logo && makeappx pack /d pakiet /p aplikacja.msix"'
```

`makeappx` wymaga środowiska `VsDevCmd.bat`. Podpis (`signtool sign`) wymaga certyfikatu podpisu kodu, którego we wzorcu nie ma, więc pakiet jest niepodpisany i Windows odmówi jego instalacji bez trybu deweloperskiego. Do prób wystarcza uruchomienie aplikacji z katalogu budowy.

## SmartScreen i reputacja

Skan Defendera (`references/diagnoza.md`) nie zastępuje reputacji SmartScreen: niepodpisany program pobrany z sieci pokaże ostrzeżenie niezależnie od wyniku skanu. Nie wnioskuj z tego, że program jest wadliwy.

## Co sprawdzić po instalacji

Samo zakończenie instalatora kodem 0 jeszcze nie dowodzi, że program działa. Po każdej instalacji sprawdź kolejno: czy powstał katalog docelowy w `C:\Program Files`, czy skrót w menu Start istnieje, czy program uruchamia się z pulpitu i zwraca oczekiwany kod, a po odinstalowaniu czy zniknęły pliki oraz wpisy w rejestrze. Zrzut ekranu okna instalatora pomaga, gdy instalacja zatrzymuje się na pytaniu, którego tryb cichy nie pokazuje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-windows` · danaco-id-1038 · plik `references/instalatory.md`
