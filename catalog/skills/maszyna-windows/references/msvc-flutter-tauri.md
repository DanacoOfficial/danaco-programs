---
skill: maszyna-windows
danaco-id: danaco-id-1038
program: maszyna-windows
plik: references/msvc-flutter-tauri.md
temat: "Środowisko MSVC, C i C++, Flutter-Windows, Tauri, Electron, Rust i moduły natywne Node"
---

# Budowa natywna: MSVC, Flutter, Tauri, Electron, Rust

Kiedy czytać ten plik: budujesz C lub C++, aplikację Flutter na pulpit Windows, Tauri, Electron, moduł natywny Node albo Rusta pod MSVC.

## Środowisko MSVC

Visual Studio Build Tools 2022 17.14 (MSVC v143, Windows 11 SDK 10.0.26100.0) jest we wzorcu, ale `cl`, `link`, `signtool` i `makeappx` nie są w PATH sesji `ssh`. Środowisko ustawia `VsDevCmd.bat` i musi działać w tym samym `cmd /c` co polecenie:

```bash
maszyna-windows ssh '$vs = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -products * -latest -property installationPath; cmd /c "`"$vs\Common7\Tools\VsDevCmd.bat`" -arch=x64 -no_logo && cl /nologo hello.c && hello.exe"'
```

Dwa osobne wywołania `ssh` nie współdzielą środowiska. Dla `msbuild` na rozwiązaniu `.sln` wystarczy to samo opakowanie.

## C i C++

- Konsolowy program zbudowany z `/MD` na czystym Windows pada kodem 0xC0000135 (brak bibliotek VC++). Używaj `/MT` albo skopiuj biblioteki obok programu.
- 32-bitowe i 64-bitowe moduły nie mieszają się (0xC000007B). Podawaj `-arch=x64` zgodnie z całym projektem.
- CMake z generatorem Ninja albo Visual Studio działa w środowisku `VsDevCmd.bat`.

## Flutter-Windows

```bash
maszyna-windows ssh 'flutter doctor; flutter build windows --release'
maszyna-windows pobierz build/windows/x64/runner/Release --do ./wyniki-windows
```

Flutter znajduje MSVC sam przez `vswhere`. `flutter doctor` pokazuje `[√] Visual Studio - develop Windows apps`. Pobieraj cały katalog `Release` (plik `.exe` bez `data\` i bibliotek DLL nie uruchomi się).

## Tauri 2

```bash
maszyna-windows ssh 'cargo tauri build --target x86_64-pc-windows-msvc'
```

Tauri CLI 2.12.1 jest we wzorcu, WebView2 Runtime także. Target MSVC jest obowiązkowy, bo domyślny host Rusta to GNU. Instalatory (`msi` przez WiX, `nsis`) powstają w `src-tauri\target\x86_64-pc-windows-msvc\release\bundle`. Interfejs webowy buduje się wcześniej przez npm (Node 24 LTS).

## Electron i moduły natywne Node

`npm install` pakietów z kompilacją natywną (`node-gyp`) uruchamiaj w środowisku `VsDevCmd.bat` jak C++. Pakowanie Electrona do instalatora NSIS działa po `npm run make` albo `electron-builder`; wynik pobierz z katalogu `out` lub `dist`.

## Rust: GNU kontra MSVC

Host to `x86_64-pc-windows-gnu` (MinGW), dodatkowy target `x86_64-pc-windows-msvc`. Błąd `linker link.exe not found` oznacza budowę zestawem MSVC bez środowiska: dopisz `--target x86_64-pc-windows-msvc` (Rust sam znajdzie MSVC) albo zbuduj zestawem GNU. Biblioteki zależne od MSVC (np. te z `-sys` używające `cl`) wymagają targetu MSVC.

## Go

Go 1.27.1 w `C:\tools\go`: `go build ./...` bez dodatkowej konfiguracji. Przed użyciem cgo sprawdź w sesji `where gcc`; gdy kompilatora C nie ma w PATH, zbuduj bez cgo (`CGO_ENABLED=0`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-windows` · danaco-id-1038 · plik `references/msvc-flutter-tauri.md`
