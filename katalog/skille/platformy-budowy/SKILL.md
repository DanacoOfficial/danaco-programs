---
name: platformy-budowy
description: "Mapa platforma -> polecenie budowy na danaco-nexus i zasada: nie twierdz, ze brak srodowiska, bez uruchomienia danaco-platformy --sprawdz (realne proby w TMPDIR: budowy krzyzowe Go, wykrycie dotnet/cargo-xwin/flutter/NDK/maszyna-windows). Windows x64: Go, .NET, Rust (cargo xwin), C/C++ (clang-cl+MSVC, mingw, zig), instalatory (makensis, wixl, osslsigncode) buduja sie z Linuksa; WinUI/MAUI/Flutter Windows/MSIX przez strefe maszyna-windows. Android AAB/APK: .NET/MAUI, Flutter (NDK 28.2.13676358 jest), Gradle, bubblewrap (TWA) - podpis kluczem przesylania, nie debug. iOS: interfejs wymaga Xcode = tylko macOS (Codemagic, EAS, dzierzawiony Mac), z Linuksa legalnie tylko podpis rcodesign i wysylka przez App Store Connect API. Buduj tylko platformy z polecenia albo z .danaco/platformy.toml; nie dodawaj Linuksa samowolnie. Siegaj przy: na jakie platformy to zbudujemy, brak srodowiska Windows/Android, AAB, APK, build iOS z Linuksa, kompilacja krzyzowa, publikacja w sklepie."
---

# platformy-budowy — co i czym budujesz na tym serwerze

Cel: usunac odruch „nie ma srodowiska, zbuduje Linuksa”. Wiedza o Windows, Androidzie i iOS lezy rozsypana
po skillach (`msvc-pakiet-chromium`, `cargo-kompilacja-krzyzowa`, `dotnet`, `flutter`, `android-sdk`,
`maszyna-windows`, `fastlane`, `publikacja-google-play`); ten skill scala ja w jedna mape i jedna zasade.

## Zasady (obowiazkowe)

1. **Buduj tylko platformy wskazane w poleceniu** albo zapisane w `.danaco/platformy.toml` projektu. Nie
   dodawaj Linuksa „przy okazji”, gdy proszono o Windows czy Androida.
2. **Nie wolno twierdzic, ze brak srodowiska**, zanim nie uruchomisz `danaco-platformy --sprawdz`. Program
   robi realne proby w `$TMPDIR` i zapisuje date oraz wynik — decydujesz na faktach z dnia, nie z pamieci.
3. **Uczciwe granice iOS** (nizej): interfejs iOS wymaga macOS. Z Linuksa — tylko podpis i wysylka.

## Polecenie `danaco-platformy`

- `danaco-platformy` — mapa z poleceniami i ostatnim znanym stanem.
- `danaco-platformy --sprawdz` — realne budowy krzyzowe Go (5 celow) + wykrycie dotnet, cargo-xwin, flutter,
  NDK, maszyna-windows, rcodesign, bundletool; zapis `stan-<konto>.json` (data + wynik), potem mapa na zywo.
- `danaco-platformy --pelny` — dodatkowo ciezsze realne budowy (.NET win-x64) — moze pobrac pakiety.
- `danaco-platformy --json` — stan maszynowy.

## Mapa (uruchom `--sprawdz`, zeby poznac stan z dnia)

| Platforma | Technologia | Polecenie |
|---|---|---|
| Windows x64/arm64 | Go | `GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build` |
| Windows x64 | .NET (konsola, ASP.NET, Avalonia) | `dotnet publish -r win-x64 --self-contained -p:PublishSingleFile=true` |
| Windows x64 | Rust | `cargo xwin build --release --target x86_64-pc-windows-msvc` (swiezy XWIN_CACHE_DIR przy bledzie symlinku clang-cl) |
| Windows x64 | C/C++ ABI MSVC | clang-cl + MSVC/SDK (skill `msvc-pakiet-chromium`) |
| Windows x64 | C/C++ bez MSVC | `x86_64-w64-mingw32-gcc`, `zig cc -target x86_64-windows` |
| Windows | instalator / podpis | `makensis`, `wixl`, `osslsigncode sign` |
| Windows | WinUI, MAUI, Flutter Windows, MSIX, jpackage MSI | `maszyna-windows ssh '...'` (strefa VM) |
| Windows | test uruchomienia | `wine` (szybko), `maszyna-windows` (jak u klienta) |
| Android | .NET / MAUI | `dotnet publish -f net10.0-android -p:AndroidPackageFormat=aab` |
| Android | Flutter | `flutter build appbundle --release --build-number=N` |
| Android | Kotlin / Java (Gradle) | `gradle bundleRelease` |
| Android | Tauri / React Native | `tauri android build --aab`; `npx expo prebuild && gradle bundleRelease` (cele Rust `*-linux-android` przez sudo) |
| Android | PWA jako TWA | `bubblewrap build` |
| Android | test | `android-emulator` + `maestro`, `adb` (konto admin, grupa kvm) |
| iOS | kazda z interfejsem | zdalny macOS; z Linuksa tylko podpis i wysylka |
| macOS | Go CLI | `GOOS=darwin GOARCH=arm64 go build` + `rcodesign sign` |
| macOS | aplikacje z interfejsem | zdalny macOS |
| Linux | wszystko | natywnie; deb/rpm/AppImage: `nfpm`, `cargo-deb`, `appimagetool`, `linuxdeploy` |
| Web | Flutter, Vite, Next | `flutter build web`, `vite build` |

## Android: AAB/APK gotowy do sklepu

- **Podpis:** szablony (Flutter, .NET) podpisuja wydanie kluczem debug (`CN=Android Debug`) — Google Play go
  odrzuci. Podpisuj w Gradle `signingConfigs` kluczem przesylania; nie podpisuj gotowego AAB `jarsigner`em
  (blad weryfikacji). Pelny przepis: skill `publikacja-google-play`.
- **Wersjonowanie:** `--build-number=N` (versionCode), `--build-name=X.Y.Z` (versionName).
- **Walidacja:** `bundletool validate`, `build-apks --mode=universal` do testu na emulatorze.

## Windows przez strefe maszyna-windows

Co buduje sie z Linuksa jest w mapie. WinUI 3, MAUI Windows, WPF, MSIX (MakeAppx), Flutter Windows i
jpackage MSI wymagaja Windows — uzyj `maszyna-windows` (start/ssh/przeslij/pobierz; skill `maszyna-windows`).
Strefa startuje z czystego wzorca i znika po `stop` — pobierz artefakt wczesniej.

## iOS: uczciwe granice i obejscia

- Kompilacja aplikacji iOS z interfejsem (UIKit/SwiftUI, Flutter iOS, RN iOS, KMP iOS, MAUI iOS) wymaga Xcode
  = tylko macOS. Symulator iOS tez tylko na macOS.
- Z Linuksa legalnie: podpis (`rcodesign sign`), notaryzacja, **wysylka buildu** przez App Store Connect
  Build Upload API albo Apple Transporter, metadane i zrzuty przez App Store Connect API.
- Budowa iOS, od najszybszego: Expo EAS Build (RN/Expo), Codemagic (Flutter, natywne, KMP), Xcode Cloud,
  runner macOS w GitHub Actions, dzierzawiony Mac mini jako `maszyna-macos` (licencja Apple: dzierzawa min.
  24 h). xtool (SwiftPM na Linuksie) wymaga SDK z Xcode — licencja Xcode dopuszcza tylko sprzet Apple, wiec
  nie do pracy dla klientow.

## .danaco/platformy.toml (opcjonalny, w projekcie)

```toml
platformy = ["windows-x64", "android-aab", "linux"]   # co budujemy; brak Linuksa, jesli go tu nie ma
```
