---
name: cargo-kompilacja-krzyzowa
description: "Kompilacja Rust z Linuksa na inne cele: cargo-xwin 0.23 (Windows x86_64-pc-windows-msvc z SDK MSVC, uruchamianie i testy .exe przez wine) i cargo-zigbuild (zig jako linker — binarki Linux ze starszym glibc, np. .2.17 dla starych serwerów klienta). Uczy, jakie cele są zainstalowane na serwerze (gnu i windows-msvc; reszta wymaga właściciela), jak sprawdzić wynik (file, objdump GLIBC, wine) i typowe awarie. Sięgaj przy „zbuduj .exe dla Windows z Rusta”, „binarka ma działać na CentOS 7/starym Debianie”, „GLIBC_2.xx not found u klienta”, „kompilacja krzyżowa Rust”."
---

# Kompilacja krzyżowa Rust: cargo-xwin i cargo-zigbuild

## 1. Co jest możliwe na danaco-nexus (sprawdzone 02.10.2026)

| Cel | Narzędzie | Stan |
|---|---|---|
| Windows 64-bit MSVC (`x86_64-pc-windows-msvc`) | `cargo xwin` | działa: `.exe` w 0,1–2 s (mały program), uruchamianie i testy przez `wine` |
| Linux x86_64 ze starszym glibc (`x86_64-unknown-linux-gnu.2.17`) | `cargo zigbuild` | działa: wymaga tylko `GLIBC_2.16` |
| Linux natywny | `cargo build` | działa (wymaga glibc ≥ 2.34 u odbiorcy) |
| aarch64, musl, macOS, Windows GNU | — | **brak** biblioteki `std` celu: `error[E0463]: can't find crate for 'std' … target may not be installed` |

`rustup target list --installed` → `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`.
`RUSTUP_HOME=/danaco-nexus/danaco-programs/kod/rust/rustup` należy do roota (`755`) — nowy cel
(`rustup target add aarch64-unknown-linux-gnu`) dodaje właściciel serwera; zgłoś potrzebę, nie
twórz prywatnej kopii toolchaina. Statyczny musl: zamiast celu musl użyj zigbuild ze starym glibc
albo kontenera (skill `appimage-budowanie`).

Wersje: `cargo-xwin 0.23.1`, `cargo-zigbuild` (bez `--version` — „unexpected argument”), `zig 0.16.0`,
`wine` w PATH. W sesji bez zmiennych Rust: `. /etc/profile.d/51-danaco-cache.sh`.

## 2. Windows: cargo-xwin

```bash
cargo xwin build --release --target x86_64-pc-windows-msvc
file target/x86_64-pc-windows-msvc/release/app.exe   # PE32+ executable for MS Windows 6.00 (console), x86-64
cargo xwin run  --release --target x86_64-pc-windows-msvc   # „czesc z windows” — przez wine
cargo xwin test --target x86_64-pc-windows-msvc             # test result: ok. 1 passed (assert OS == "windows")
```

Jak to działa: `cargo xwin env --target …` pokazuje ustawienia — linker `lld-link`, `llvm-lib`,
nagłówki i biblioteki SDK MSVC z `$XWIN_CACHE_DIR` (na koncie admin 1,1 GB w
`/danaco-nexus/danaco-cache/konta/admin/xdg/cargo-xwin`), **runner `wine`** — dlatego `run` i `test` działają
na Linuksie.

Decyzje i jakość:

- **Licencja SDK MSVC:** pobranie oznacza akceptację licencji Microsoft (dozwolone do budowy
  własnego oprogramowania; nie redystrybuuj samego SDK).
- **Testy pod wine ≠ test na Windows.** wine wystarcza do logiki i większości API; ścieżki,
  rejestr, usługi, GUI i sterowniki sprawdź na prawdziwym Windows (skill `maszyna-windows`) przed
  wydaniem. Inne języki na Windows z Linuksa: skill `windows-krzyzowo-z-linuksa`.
- Zależności z kodem C (`cc`, `bindgen`) kompilują się `clang-cl` z SDK — błędy nagłówków to zwykle
  brak części SDK; `--xwin-arch`, `--xwin-variant` w `cargo xwin build --help`.
- Rozmiar: `app.exe` „hello” 130 KB w release.

## 3. Starszy glibc: cargo-zigbuild

```bash
cargo zigbuild --release --target x86_64-unknown-linux-gnu.2.17
objdump -T target/x86_64-unknown-linux-gnu/release/app | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1   # GLIBC_2.16
cargo build --release && objdump -T target/release/app | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1  # GLIBC_2.34
```

Pomiar: 1,96 s (mały program). Ten sam kod zbudowany zwykłym `cargo build` wymaga glibc 2.34
(Ubuntu 22.04+, Debian 12+, RHEL 9+); przez zigbuild z `.2.17` — działa na CentOS 7, Debianie 9 i
nowszych. Wybór wersji: **najstarszy system, który klient ma wspierać** (2.17 — RHEL/CentOS 7,
2.28 — RHEL 8 / Debian 10, 2.31 — Ubuntu 20.04).

Ograniczenia: zależności linkujące biblioteki systemowe (`openssl-sys`, `libpq`) potrzebują tych
bibliotek dla celu — na starym glibc wybierz funkcje czysto rustowe (`rustls` zamiast OpenSSL),
albo buduj w kontenerze starej dystrybucji.

## 4. Weryfikacja wyniku (zawsze)

1. `file <binarka>` — format i architektura zgodne z celem.
2. Linux: najwyższy `GLIBC_x.y` z `objdump -T` ≤ wersji u odbiorcy; `ldd` pokazuje tylko biblioteki
   dostępne u odbiorcy.
3. Windows: `cargo xwin test` + uruchomienie `.exe` przez `wine` na danych testowych; zależności DLL:
   `objdump -p app.exe | grep 'DLL Name'`. Sprawdzone: domyślny build wymaga `VCRUNTIME140.dll` i
   `api-ms-win-crt-*` (u klienta bez „Visual C++ Redistributable” program nie wystartuje). Z
   `RUSTFLAGS="-C target-feature=+crt-static"` zostają tylko `KERNEL32.dll`, `ntdll.dll`,
   `api-ms-win-core-synch` (systemowe), plik rośnie ze 130 do 227 KB — dla narzędzi rozdawanych
   klientom wybieraj statyczne CRT.
4. Suma `sha256sum` i nazwa pliku z celem (`app-1.0-x86_64-windows.exe`).

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `can't find crate for 'std'` / `target may not be installed` | brak `rust-std` celu w RUSTUP_HOME | właściciel: `rustup target add …`; do tego czasu zigbuild/kontener |
| `Failed to setup clang-cl symlink … File exists (os error 17)` | stare dowiązanie `clang-cl → /usr/bin/clang` w pamięci cargo-xwin po migracji clang do `/danaco-nexus/danaco-programs` | `rm $XWIN_CACHE_DIR/clang-cl` (naprawione na koncie admin 02.10.2026) |
| `GLIBC_2.34 not found` u klienta | zwykły `cargo build` na nowym systemie | `cargo zigbuild --target x86_64-unknown-linux-gnu.2.17` |
| `cargo zigbuild --version` → błąd | brak tej flagi | `cargo zigbuild --help` |
| `.exe` działa pod wine, nie na Windows | różnice API/środowiska | test na prawdziwym Windows |
| błąd linkowania `openssl` przy zigbuild | biblioteka C dla celu | `rustls`, `vendored`, kontener |

## 6. Łączenie z innymi programami

- `cargo-pakowanie` — `.deb`, instalatory (cargo-packager) z binarek zbudowanych tutaj.
- `appimage-budowanie` — dystrybucja Linux jako jeden plik; zasada glibc.
- `zig` — `zig cc -target x86_64-linux-gnu.2.28` dla kodu C; szczegóły zig jako wspólnego
  mianownika: `references/zig-jako-wspolny-mianownik.md`.
- `cargo-narzedzia-jakosci` — testy i pokrycie przed wydaniem.

Licencje: cargo-xwin, cargo-zigbuild — MIT; zig — MIT; SDK MSVC — licencja Microsoft (tylko
budowa, bez redystrybucji SDK).
