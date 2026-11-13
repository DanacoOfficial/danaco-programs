---
name: danaco-platforms
description: "danaco-platforms wypisuje mapę platforma → technologia → polecenie budowy na danaco-nexus (Windows, Android, iOS, macOS, Linux, Web), a z --sprawdz robi realne próby: pięć budów krzyżowych Go, wykrycie dotnet, cargo-xwin, MSVC, mingw i zig, instalatorów Windows, wine, Flutter z NDK, strefy maszyna-windows, rcodesign; zapisuje datę i wynik (--json). Używaj zawsze, zanim powiesz „brak środowiska”, gdy pada „na jakie platformy to zbudujemy”, „czy da się zbudować na Windows, Androida albo iOS z Linuksa”, „AAB”, „exe”, „build iOS”, i przed wyborem narzędzia budowy na obcą platformę. Samą budowę robią go, dotnet, cargo-xwin, flutter, maszyna-windows."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0680
  program: danaco-platforms
  dziedzina: kod
  plik: SKILL.md
---

# danaco-platforms

Program usuwa odruch „nie ma środowiska, zbuduję Linuksa”. Mapa mówi, czym zbudować aplikację
na każdą platformę z tego serwera, a `--sprawdz` potwierdza to na żywo. Dwie zasady obowiązują
zawsze: buduj tylko platformy wskazane w poleceniu (albo w `.danaco/platformy.toml` projektu)
i nie twierdź, że czegoś nie da się zbudować, zanim nie uruchomisz `danaco-platforms --sprawdz`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `danaco-platforms` → `kod/platformy-budowy/danaco-platformy` (bash) |
| wywołania | bez opcji: mapa (kolumna STAN = `?`); `--sprawdz`: próby + mapa ze stanem (~27 s); `--pelny`: także `.NET win-x64` (pobiera pakiety); `--json`: ostatni zapis |
| zapis stanu | `/danaco-nexus/danaco-cache/build/platforms/stan-<konto>.json` (data, konto, host, platformy) |
| kody wyjścia | 0; `--json` bez zapisu — 1; nieznana opcja — 2 |
| wynik 10.10.2026 | wszystko „tak” poza: Rust Windows i Tauri/RN Android „warunkowo”, iOS i aplikacje macOS „zdalnie” |

## Przepisy

### Mapa poleceń

```bash przepis
danaco-platforms > mapa.txt
grep -E '^(Windows x64 +Rust|Android +Flutter|iOS +kazda)' mapa.txt | tr -s ' ' | cut -c1-90
# oczekiwane: Windows x64 Rust ? cargo xwin build --release --target x86_64-pc-windows-msvc
# oczekiwane: Android Flutter ? flutter build appbundle --release --build-number=N
# oczekiwane: iOS kazda z interfejsem ? zdalny macOS
```

Bez `--sprawdz` kolumna STAN zawiera `?` — to nie jest fakt z dnia. Pierwszy wiersz wyjścia
podaje datę ostatniego samosprawdzenia.

### Samosprawdzenie na żywo

```bash przepis
# limit: 300
nice -n 10 danaco-platforms --sprawdz > stan.txt 2>&1
grep -E 'Go windows/amd64: OK|Go darwin/arm64: OK|Stan zapisany' stan.txt
# oczekiwane: Go windows/amd64: OK
# oczekiwane: Go darwin/arm64: OK
# oczekiwane: Stan zapisany: /danaco-nexus/danaco-cache/build/platforms/stan-
```

Próby idą w `$TMPDIR`: budowy krzyżowe Go dla windows/amd64, windows/arm64, darwin/arm64,
android/arm64 i linux/arm64, potem wykrycie narzędzi. Zapis zastępuje poprzedni stan konta.

### Stan w JSON do decyzji w skrypcie

```bash przepis
danaco-platforms --json > s.json || nice -n 10 danaco-platforms --sprawdz > /dev/null 2>&1
danaco-platforms --json > s.json
python3 -c "import json; d=json.load(open('s.json')); w=[p for p in d['platformy'] if p['platforma']=='Windows x64' and p['technologia'].startswith('.NET')][0]; print('dotnet windows:', w['stan']); print('wierszy:', len(d['platformy']))"
# oczekiwane: dotnet windows: tak
# oczekiwane: wierszy: 20
```

Pola wiersza: `platforma`, `technologia`, `stan` (`tak`, `warunkowo`, `czesciowo`, `zdalnie`,
`brak`), `uwaga`, `polecenie`. Pole `zweryfikowano` mówi, jak stary jest zapis.

### Budowa krzyżowa Go z mapy

```bash przepis
. /etc/profile.d/51-danaco-cache.sh
printf 'package main\nfunc main(){ println("ok") }\n' > main.go && go mod init proba > /dev/null 2>&1
CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build -o p.exe . && file p.exe | grep -o 'PE32+ executable'
CGO_ENABLED=0 GOOS=darwin GOARCH=arm64 go build -o p-mac . && file p-mac | grep -o 'Mach-O 64-bit arm64'
# oczekiwane: PE32+ executable
# oczekiwane: Mach-O 64-bit arm64
```

## Co powstaje z tego serwera (stan z 10.10.2026)

- **Windows.** Z Linuksa zbudujesz program w Go, .NET (jeden plik `.exe`), C i C++ (clang-cl
  z pakietem MSVC, mingw albo `zig cc`) oraz Rust (`cargo xwin`, pierwsza budowa pobiera
  sysroot). Instalator powstaje przez `makensis` albo `wixl`, podpis przez `osslsigncode`.
  WinUI, MAUI dla Windows, Flutter dla Windows, MSIX i MSI z `jpackage` wymagają prawdziwego
  systemu — użyj strefy `maszyna-windows`. Szybki test uruchomienia daje `wine`.
- **Android.** Pakiet AAB albo APK zbudujesz z .NET MAUI, Fluttera (NDK jest), Gradle
  (Kotlin, Java) i `bubblewrap` (PWA jako TWA). Tauri i React Native wymagają najpierw celów
  Rust dla Androida. Test: emulator z `maestro` i `adb` na koncie `danaco-official`.
- **iOS i macOS.** Program Go dla macOS zbudujesz i podpiszesz tutaj. Aplikacja z interfejsem
  wymaga zdalnego macOS; z tego serwera zostaje podpis, notaryzacja i wysyłka gotowego buildu.
- **Linux i Web.** Wszystko natywnie; pakiety systemowe przez `nfpm`, `cargo-deb`,
  `appimagetool`, `linuxdeploy`; strony przez `flutter build web` albo `vite build`.

Dokładne polecenie dla każdego wiersza wypisuje sam program — nie przepisuj go z pamięci.

Kolejność decyzji: najpierw ustal, których platform żąda właściciel; potem uruchom
`--sprawdz`; dla każdej żądanej platformy wybierz wiersz ze stanem „tak” i technologią zgodną
z projektem; przy stanie „warunkowo” wykonaj krok podany w uwadze; przy „zdalnie” powiedz
wprost, że budowa wymaga zdalnego komputera Apple, i zaproponuj konkretną usługę.

## Android do sklepu

Szablony Flutter i .NET podpisują wydanie kluczem debug (`CN=Android Debug`), który Google Play
odrzuca. Podpisuj w Gradle (`signingConfigs`) kluczem przesyłania; gotowego AAB nie podpisuj
`jarsigner`em. Wersja: `--build-number=N` (versionCode), `--build-name=X.Y.Z` (versionName).
Kontrola: `bundletool validate`, `bundletool build-apks --mode=universal` do testu na emulatorze.

## iOS z Linuksa

Aplikacja z interfejsem (UIKit, SwiftUI, Flutter iOS, React Native iOS, MAUI iOS) wymaga Xcode,
czyli macOS; symulator iOS też. Z tego serwera: podpis `rcodesign`, notaryzacja i wysyłka gotowego
buildu przez App Store Connect API, metadane i zrzuty. Budowa: Expo EAS (React Native), Codemagic
(Flutter, natywne), Xcode Cloud, runner macOS w GitHub Actions albo dzierżawiony Mac.

## `.danaco/platformy.toml`

```toml
platformy = ["windows-x64", "android-aab"]   # tylko te; Linuksa nie dokładaj sam
```

Program nie czyta tego pliku — to zapis decyzji projektu dla agenta. Gdy go nie ma, platformy
wynikają z polecenia.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolumna STAN pełna `?` | mapa bez prób | `--sprawdz` |
| `Brak zapisu` przy `--json` (kod 1) | konto nigdy nie uruchomiło `--sprawdz` | `--sprawdz`, potem `--json` |
| stan z innego dnia | zapis sprzed zmian na serwerze | sprawdź `zweryfikowano`, ponów `--sprawdz` |
| Rust na Windows „warunkowo” | sysroot Windows SDK pobierany przy pierwszej budowie | pierwsza budowa z siecią; przy błędzie symlinku clang-cl świeży `XWIN_CACHE_DIR` |
| Tauri lub React Native na Androida „warunkowo” | brak celów Rust `*-linux-android` | `rustup target add …-linux-android` przez sudo |
| `--pelny` trwa i pobiera pakiety | publikacja `.NET win-x64` | uruchamiaj tylko, gdy .NET na Windows jest w zadaniu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-platforms` · danaco-id-0680 · plik `SKILL.md`
