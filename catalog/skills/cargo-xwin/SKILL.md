---
name: cargo-xwin
description: "Kompiluje projekty Rust na Windows MSVC (x86_64-pc-windows-msvc) z Linuksa bez Visual Studio (cargo-xwin 0.23.1): pobiera CRT i Windows SDK, linkuje lld-link, uruchamia .exe i testy przez wine (cargo xwin run, cargo xwin test), statyczne CRT dla programów rozdawanych klientom. Używaj, gdy trzeba zbudować plik .exe z projektu Rust, sprawdzić go pod wine, ustalić zależności DLL, przy „zbuduj Rusta dla Windows”, „exe dla klienta”, „VCRUNTIME140.dll not found”. Binarki Linux dla starszego glibc robi cargo-zigbuild; inne języki na Windows — x86_64-w64-mingw32-gcc albo zig."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo xwin (nakładka bin/cargo-xwin); pierwszy build na koncie pobiera ok. 1,1 GB SDK; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0659
  program: cargo-xwin
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.23.1"
---

# cargo-xwin — Rust dla Windows MSVC z Linuksa

cargo-xwin 0.23.1 ustawia dla celu `x86_64-pc-windows-msvc` linker `lld-link`, nagłówki i biblioteki SDK oraz program uruchamiający `wine`. Cel `rust-std` dla MSVC jest już zainstalowany w łańcuchu narzędzi serwera, więc nie trzeba go dociągać osobno. Pobrany zestaw bibliotek leży w pamięci podręcznej konta, w katalogu `$XDG_CACHE_HOME/cargo-xwin` (na koncie `danaco-official`: `/danaco-nexus/danaco-cache/accounts/admin/xdg/cargo-xwin`, około 1,1 GB); każde konto pobiera go osobno przy pierwszej budowie, a później korzysta z gotowej kopii.

Dzięki temu całą pracę związaną z wydaniem programu dla Windows wykonujesz na Linuksie, bez przełączania się na odrębną maszynę. Pamiętaj jednak, że zbudowanie pliku to nie to samo co pewność, że zadziała on u odbiorcy — tę pewność daje dopiero próba na docelowym systemie oraz świadomy wybór sposobu dołączenia bibliotek środowiska uruchomieniowego.

## Jak to działa i czego się spodziewać

Rust sam potrafi wygenerować kod dla Windows, ale do połączenia pliku wykonywalnego potrzebuje bibliotek środowiska uruchomieniowego Microsoftu oraz nagłówków systemowych. cargo-xwin pobiera je jednorazowo z oficjalnych pakietów, rozkłada w pamięci podręcznej konta i podstawia zgodny z MSVC program łączący z projektu LLVM. Dzięki temu nie jest potrzebna ani osobna maszyna z Windows, ani instalacja środowiska Visual Studio, co bardzo skraca drogę od kodu źródłowego do gotowego pliku. Uruchomienie takiego pliku na serwerze zapewnia `wine` — warstwa zgodności, która wykonuje program napisany dla Windows bez udawania procesora, więc działa szybko. To w zupełności wystarcza do sprawdzenia logiki działania oraz testów jednostkowych, lecz nie zastępuje rzetelnej próby na docelowym komputerze klienta, bo różnice w ścieżkach, rejestrze i sterownikach bywają widoczne dopiero tam.

## Kiedy cargo-xwin, a kiedy inny program

| Cel | Program |
|---|---|
| `.exe` Windows z projektu Rust | **cargo xwin build** |
| Linux ze starszym glibc | `cargo zigbuild` |
| C/C++ na Windows | `x86_64-w64-mingw32-gcc`, `zig cc -target x86_64-windows-gnu` |
| instalator `.msi`/NSIS | najpierw cargo xwin, potem `wixl`/`makensis` |
| test na prawdziwym Windows | strefa `windows` (`danaco-vm windows …`) |

## Zasady

Poniższe zasady wynikają z różnicy między samym zbudowaniem kodu a jego poprawnym uruchomieniem u odbiorcy. Pierwsza dotyczy świadomego wskazania celu, kolejne — środowiska uruchomieniowego oraz bibliotek, których brak na komputerze klienta najczęściej kończy się odmową uruchomienia programu.

- `cargo xwin build|run|test --target x86_64-pc-windows-msvc` — bez `--target` cargo buduje dla Linuksa.
- `run` i `test` uruchamiają `.exe` przez `wine`: wystarcza do logiki i większości API, ale ścieżki, rejestr, usługi i GUI sprawdzaj na prawdziwym Windows przed wydaniem.
- Domyślny `.exe` wymaga `VCRUNTIME140.dll` i `api-ms-win-crt-*` — u klienta bez Visual C++ Redistributable nie wystartuje. Do programów rozdawanych dodaj `RUSTFLAGS="-C target-feature=+crt-static"`: zostają tylko biblioteki systemowe (`KERNEL32.dll`, `ntdll.dll`).
- Zależności z kodem C (`cc`, `bindgen`) kompiluje `clang-cl` z SDK (`cargo xwin env --target …` pokazuje zmienne).

## Przepisy

### 1. Build .exe i uruchomienie pod wine

```bash przepis
# limit: 600
cargo new --vcs none -q xw && cd xw
printf 'fn main() { println!("system: {}", std::env::consts::OS); }\n' > src/main.rs
cargo xwin build -q --release --target x86_64-pc-windows-msvc 2>/dev/null
file target/x86_64-pc-windows-msvc/release/xw.exe
cargo xwin run -q --release --target x86_64-pc-windows-msvc 2>/dev/null
# oczekiwane: PE32+ executable for MS Windows
# oczekiwane: system: windows
```

### 2. Testy jednostkowe uruchamiane jako .exe

```bash przepis
# limit: 600
cargo new --vcs none -q --lib xt && cd xt
printf '#[cfg(test)]\nmod t {\n    #[test]\n    fn os() { assert_eq!(std::env::consts::OS, "windows"); }\n}\n' > src/lib.rs
cargo xwin test -q --target x86_64-pc-windows-msvc 2>/dev/null | grep 'test result'
# oczekiwane: test result: ok. 1 passed
```

### 3. Zależności DLL: dynamiczne i statyczne CRT

```bash przepis
# limit: 600
cargo new --vcs none -q xw && cd xw
cargo xwin build -q --release --target x86_64-pc-windows-msvc 2>/dev/null
objdump -p target/x86_64-pc-windows-msvc/release/xw.exe | grep -c 'DLL Name: VCRUNTIME140.dll'
RUSTFLAGS="-C target-feature=+crt-static" cargo xwin build -q --release --target x86_64-pc-windows-msvc 2>/dev/null
objdump -p target/x86_64-pc-windows-msvc/release/xw.exe | grep -c 'VCRUNTIME140' || true
# oczekiwane: 1
# oczekiwane: 0
```

## Kontrola wyniku przed wydaniem

Przed przekazaniem pliku klientowi sprawdź po kolei, czy rzeczywiście powstał program dla Windows, czy nie ciągnie za sobą bibliotek niedostępnych na docelowym komputerze oraz czy poprawnie działa na danych zbliżonych do rzeczywistych. Dopiero zgodność wszystkich tych punktów pozwala uznać wynik za gotowy do wydania.

1. `file app.exe` — PE32+, x86-64.
2. `objdump -p app.exe | grep 'DLL Name'` — tylko biblioteki dostępne u klienta.
3. `cargo xwin test` i uruchomienie na danych testowych pod wine.
4. Próba na prawdziwym Windows (strefa `windows`), suma `sha256sum`, nazwa z celem (`app-1.0-x86_64-windows.exe`).

## Pułapki

Najczęstsze kłopoty biorą się z pamięci podręcznej pobranego zestawu bibliotek oraz z różnic między warstwą zgodności a prawdziwym systemem docelowym. Poniższa tabela zbiera typowe objawy wraz z ich przyczyną i sprawdzonym sposobem naprawy.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pierwszy build trwa minuty | pobieranie SDK (1,1 GB) do pamięci konta | jednorazowo; nie usuwaj `$XDG_CACHE_HOME/cargo-xwin` |
| `Failed to setup clang-cl symlink … File exists` | stare dowiązanie w pamięci cargo-xwin | `rm $XDG_CACHE_HOME/cargo-xwin/clang-cl` |
| u klienta `VCRUNTIME140.dll was not found` | dynamiczne CRT | `-C target-feature=+crt-static` |
| `.exe` działa pod wine, a nie na Windows | różnice API | test w strefie `windows` |
| `can't find crate for std` dla `aarch64-pc-windows-msvc` | brak rust-std celu | tylko x86_64 MSVC jest zainstalowany |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-xwin` · danaco-id-0659 · plik `SKILL.md`
