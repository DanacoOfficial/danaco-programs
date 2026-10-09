---
name: appimage-budowanie
description: "Budowa AppImage (jeden plik uruchamialny na wielu dystrybucjach Linuksa) z programu ELF: linuxdeploy (AppDir, dołączanie bibliotek, .desktop, ikona, RUNPATH) i appimagetool (squashfs zstd + runtime, przypięty --runtime-file). Kluczowe: zgodność glibc — budowa w kontenerze najstarszej docelowej dystrybucji (podman), test uruchomienia na starszym systemie. Sięgaj przy „zrób AppImage”, „spakuj program dla klienta na Linuksa jako jeden plik”, „AppImage nie startuje u klienta: GLIBC_2.xx not found”."
---

# AppImage: linuxdeploy + appimagetool

## 1. Kiedy AppImage, a kiedy coś innego

| Odbiorca i program | Format | Uzasadnienie |
|---|---|---|
| Użytkownik desktopu, różne dystrybucje, bez uprawnień administratora | **AppImage** | jeden plik, bez instalacji |
| Serwer, usługa | kontener (podman/docker) | izolacja, aktualizacje obrazu |
| Debian/Ubuntu klienta, integracja z systemem, aktualizacje apt | `.deb` (`cargo-deb`, `jpackage`, skill `cargo-pakowanie`) | zależności systemowe, odinstalowanie |
| Aplikacja Rust/Tauri/Electron | ich własne pakowanie (`cargo-packager`, `electron-builder`) — potrafią same zrobić AppImage | mniej ręcznej pracy |
| Skrypt Pythona/powłoki | najpierw binarka (PyInstaller, Nuitka), potem AppImage — albo zwykły `tar.gz` | linuxdeploy przyjmuje tylko ELF |

Narzędzia na serwerze (01.10.2026): `linuxdeploy 1-alpha (07333c6, build 368)`,
`appimagetool continuous (8c8c91f, build 295)` — nakładki w `/danaco-nexus/danaco-programs/bin`, programy w
`/danaco-nexus/danaco-programs/kod/appimage/program`.

## 2. Jak działa AppImage (to decyduje o jakości)

- **AppDir** to drzewo `usr/bin`, `usr/lib`, `usr/share/…` plus w korzeniu `AppRun`,
  `nazwa.desktop`, ikona. linuxdeploy kopiuje binarkę, wyszukuje jej biblioteki (`ldd`) i kopiuje
  je do `usr/lib`, ustawia w binarce `RUNPATH $ORIGIN/../lib`.
- **Lista wykluczeń:** glibc (`libc`, `libm`, `ld-linux`), `libz`, biblioteki GL/X11 i inne
  „zawsze obecne” **nie są dołączane** — w próbie: „Skipping deployment of blacklisted library
  libz.so.1, libc.so.6, libm.so.6”; dołączone tylko `libsqlite3` i `libpng16`. Wersje tych
  bibliotek pochodzą z systemu **odbiorcy**.
- **Wniosek najważniejszy:** AppImage działa tylko na systemach z glibc **nie starszym** niż
  najwyższa wersja symbolu `GLIBC_x.y` użyta przez binarkę i dołączone biblioteki. Zbudowany na
  danaco-nexus (Ubuntu, glibc 2.43) wymagał `GLIBC_2.38` i w Debianie 11 skończył się:
  `version 'GLIBC_2.34' not found (required by …/libsqlite3.so.0)`. **Buduj na najstarszej
  dystrybucji, którą klient ma wspierać.**
- **Runtime** (ok. 945 KB, statyczny ELF) montuje squashfs przez FUSE. Bez FUSE (kontenery, część
  serwerów — także danaco-nexus: „fusermount: mount failed: Permission denied”) uruchamia się go z
  `--appimage-extract-and-run`.

## 3. Przepis: AppImage zgodny ze starszymi systemami (sprawdzone 01.10.2026)

Program próbny `licz.c` używa zlib, SQLite i libpng.

### 3.1 Pliki wejściowe

```ini
# licz.desktop — Name, Exec, Icon, Categories są wymagane; Exec = nazwa binarki
[Desktop Entry]
Type=Application
Name=Licz
Comment=Program przykładowy
Exec=licz
Icon=licz
Categories=Utility;
Terminal=true
```

Ikona: PNG kwadratowy (256×256 lub 512×512), nazwa pliku = wartość `Icon=` + `.png`.

### 3.2 Runtime raz, przypięty

`appimagetool` bez `--runtime-file` przy **każdej** budowie pobiera runtime z gałęzi
`continuous` (log: „Downloading runtime file from …/continuous/runtime-x86_64”) — wynik zależy od
dnia budowy i od sieci. Pobierz raz, zapisz sumę i przechowuj z projektem:

```bash
curl -sL -o runtime-x86_64 https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64
sha256sum runtime-x86_64 > runtime-x86_64.sha256      # 944 632 B w próbie
```

### 3.3 AppDir w kontenerze starszej dystrybucji

```bash
podman run --rm -v "$PWD/projekt:/w:Z" -v /danaco-nexus/danaco-programs/kod/appimage/program:/ai:ro -w /w \
  -e ARCH=x86_64 docker.io/library/debian:12 bash -c '
    apt-get -qq update && apt-get -qq install -y gcc libc6-dev libpng-dev libsqlite3-dev zlib1g-dev file
    gcc -O2 licz.c -o licz -lz -lsqlite3 -lpng
    /ai/linuxdeploy/AppRun --appdir AppDir -e licz -d licz.desktop -i licz.png'
```

- linuxdeploy **musi** działać w tym samym systemie, w którym zbudowano program — inaczej dołączy
  biblioteki hosta z nowszym glibc.
- `debian:11` nie ma już działających repozytoriów apt (`apt-get` kończy się kodem 100) —
  `debian:12` (glibc 2.36) obejmuje Debian 12+, Ubuntu 22.04+, RHEL 9+. Dla starszych celów
  rozważ obraz `almalinux:8` (glibc 2.28).
- Podman działa bez roota na koncie admin; pliki w `projekt/` należą potem do konta.

### 3.4 Pakowanie i kontrola

```bash
ARCH=x86_64 appimagetool --runtime-file runtime-x86_64 projekt/AppDir Licz-1.0-x86_64.AppImage
for f in projekt/AppDir/usr/bin/* projekt/AppDir/usr/lib/*.so*; do objdump -T "$f" | grep -o 'GLIBC_[0-9.]*'; done | sort -uV | tail -1
# GLIBC_2.34 (zbudowane na hoście: GLIBC_2.38)
podman run --rm -v "$PWD:/w:Z" -w /w docker.io/library/debian:12 ./Licz-1.0-x86_64.AppImage --appimage-extract-and-run
# licz 1.0: zlib 1.2.13, sqlite 3.40.1, libpng 1.6.39
./Licz-1.0-x86_64.AppImage --appimage-extract-and-run          # na danaco-nexus: zlib 1.3.1 (systemowe)
```

Plik: 1,74 MB, squashfs zstd. Szybka ścieżka bez kontenera (tylko gdy klient ma równie nowy
system): `ARCH=x86_64 linuxdeploy --appdir AppDir -e licz -d licz.desktop -i licz.png --output appimage`
— 1,2 s, ale wymaga glibc ≥ 2.38.

## 4. Kryteria gotowego AppImage (lista kontrolna)

1. Najwyższy `GLIBC_x.y` ≤ glibc najstarszego wspieranego systemu (polecenie z 3.4).
2. Uruchomienie w kontenerze tego systemu daje oczekiwany wynik i kod 0.
3. `./X.AppImage --appimage-extract` → w `squashfs-root/usr/lib` są tylko biblioteki spoza
   listy wykluczeń; brak bibliotek deweloperskich, plików `.a`, nagłówków.
4. `.desktop` ma `Type`, `Name`, `Exec`, `Icon`, `Categories`. Sprawdzone: bez `Categories`
   linuxdeploy przechodzi, a appimagetool kończy się kodem 1 („.desktop file is missing a
   Categories= key”); `desktop-file-validate` nie ma na serwerze.
5. Nazwa pliku `Nazwa-wersja-architektura.AppImage`; obok suma `sha256sum`.
6. Runtime przypięty (`--runtime-file`), wersje narzędzi zapisane w README wydania.
7. Licencje dołączonych bibliotek (`usr/lib`) zgodne z dystrybucją: LGPL wymaga możliwości podmiany
   biblioteki — dynamiczne dołączenie w AppDir to spełnia.
8. Opcjonalnie podpis `appimagetool --sign` (gpg) i informacja o aktualizacjach `-u` (zsync).

## 5. Pułapki sprawdzone na serwerze

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ElfFileParseError: Invalid magic bytes` (linuxdeploy kończy się awarią) | `-e` wskazuje skrypt, nie ELF | binarka ELF albo własny `AppRun` (skrypt) + `--custom-apprun` |
| appimagetool „Success”, a plik nie startuje: `Failed to run …/AppRun: No such file or directory` | AppDir bez `AppRun` — appimagetool niczego nie sprawdza | buduj AppDir przez linuxdeploy; zawsze uruchom wynik |
| `GLIBC_2.xx not found` u klienta | budowa na zbyt nowym systemie | kontener starszej dystrybucji (sekcja 3.3) |
| `fusermount: mount failed: Permission denied` / `Cannot mount AppImage` | brak FUSE dla konta | `--appimage-extract-and-run` albo `--appimage-extract` |
| `Failed to download runtime file` | brak sieci lub certyfikatów w kontenerze | `--runtime-file` z pliku pobranego wcześniej |
| biblioteka dołączona, ale program bierze systemową | brak RUNPATH (AppDir składany ręcznie) | buduj przez linuxdeploy (`RUNPATH $ORIGIN/../lib`) albo `patchelf --set-rpath` |
| aplikacja Qt/GTK bez wtyczek (brak okien, czcionek) | linuxdeploy bez wtyczki frameworka | na serwerze jest tylko wtyczka `appimage` (`linuxdeploy --list-plugins`); `linuxdeploy-plugin-qt`/`-gtk` trzeba dołożyć do katalogu programu (zgłoś właścicielowi) |

## 6. Łączenie z innymi programami

- `cargo-pakowanie` — `cargo-packager` z formatem AppImage dla Rust; `cargo-deb` dla `.deb`.
- `cargo-kompilacja-krzyzowa` — `cargo zigbuild --target x86_64-unknown-linux-gnu.2.28` daje
  binarkę Rust ze starszym glibc bez kontenera.
- `zig cc -target x86_64-linux-gnu.2.28` — to samo dla C bez bibliotek zewnętrznych (sprawdzone:
  wynik wymaga tylko `GLIBC_2.2.5`); z bibliotekami jak SQLite/libpng użyj kontenera.
- `electron`, `aplikacje-desktop-wails-dioxus-avalonia` — frameworki z własnym pakowaniem.
- `jdk-21` — `jpackage` (instalator z runtime Javy) jako alternatywa dla aplikacji JVM.

Sprzątanie: `rm -r AppDir squashfs-root` (kosz); obrazy kontenerów zostają w pamięci podman
konta (`podman images`). Licencje: linuxdeploy, appimagetool, runtime — MIT.
