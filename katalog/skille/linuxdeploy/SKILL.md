---
name: linuxdeploy
description: "Składa katalog AppDir z programu ELF dla Linuksa: kopiuje binarkę, wyszukuje i dołącza jej biblioteki współdzielone (poza listą wykluczeń glibc), ustawia RUNPATH $ORIGIN/../lib, rozkłada plik .desktop i ikonę, tworzy AppRun, a wtyczką appimage (--output appimage) od razu buduje plik AppImage. Używaj zawsze, gdy pada „zrób AppImage z tej binarki”, „dołącz biblioteki .so do paczki”, „przenośny program dla innych dystrybucji”, „u klienta brakuje biblioteki”, „GLIBC_2.xx not found”, także przy budowie w kontenerze starszej dystrybucji. Gotowy AppDir pakuje appimagetool, pakiety .deb i .rpm nfpm, Flatpak flatpak-builder."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka na /danaco-nexus/danaco-programs/kod/appimage/program/linuxdeploy/AppRun), bez FUSE; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0773
  program: linuxdeploy
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1-alpha (07333c6, build 368)"
---

# linuxdeploy

Buduje AppDir — drzewo `usr/bin`, `usr/lib`, `usr/share/applications`, `usr/share/icons` z
dowiązaniami `AppRun`, `<nazwa>.desktop`, `<ikona>.png` i `.DirIcon` w katalogu głównym. Dla każdej
binarki przegląda zależności ELF, kopiuje biblioteki do `usr/lib` i ustawia `RUNPATH
$ORIGIN/../lib`, więc program bierze dołączone biblioteki zamiast systemowych.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `linuxdeploy` → `/danaco-nexus/danaco-programs/kod/appimage/program/linuxdeploy/AppRun` |
| wersja | `linuxdeploy version 1-alpha (git commit ID 07333c6), GitHub actions build 368` |
| wtyczki | tylko wyjściowa `appimage` (`--list-plugins`); wtyczek Qt i GTK brak |
| FUSE | brak dla kont — wynik uruchamiaj z `--appimage-extract-and-run` |

Kiedy co innego: AppDir już gotowy — `appimagetool`; pakiety systemowe `.deb`, `.rpm` — `nfpm`;
Flatpak — `flatpak-builder`; Tauri, Electron, Rust — `tauri build`, `electron-builder`,
`cargo-packager`; aplikacja Javy — `jpackage`.

## Najważniejsze: glibc odbiorcy

Biblioteki z listy wykluczeń (glibc: `libc`, `libm`, `ld-linux`, a także m.in. `libz`, `liblzma`,
biblioteki GL i X11) **nie są dołączane** — w logu „Skipping deployment of blacklisted library”.
Pochodzą z systemu odbiorcy, więc AppImage działa tylko tam, gdzie glibc jest nie starszy niż
najwyższy symbol `GLIBC_x.y` użyty przez binarki. danaco-nexus ma bardzo nowy glibc: program
zbudowany tutaj nie ruszy na Debianie 12 ani Ubuntu 22.04 („GLIBC_2.38 not found”). Wydanie dla
klienta buduj — kompilacja i linuxdeploy razem — w kontenerze najstarszej wspieranej dystrybucji
(`podman run … debian:12`, `almalinux:8`). linuxdeploy uruchomiony na hoście dla binarki z kontenera
dołączy biblioteki hosta.

## Przepisy

### AppDir z binarki i kontrola dołączonych bibliotek

```bash przepis
cp /usr/bin/xz . && bash "$SKILL_DIR/scripts/desktop-i-ikona.sh" xz >/dev/null
ARCH=x86_64 linuxdeploy --appdir AppDir -e xz -d xz.desktop -i xz.png > log 2>&1
grep -m1 -o 'Skipping deployment of blacklisted library [^ ]*libc.so.6' log
ls AppDir/usr/lib
readlink AppDir/AppRun
readelf -d AppDir/usr/bin/xz | grep -o 'Library runpath: .*'
./AppDir/AppRun --version | head -1
# oczekiwane: Skipping deployment of blacklisted library /usr/lib/x86_64-linux-gnu/libc.so.6
# oczekiwane: liblzma.so.5
# oczekiwane: usr/bin/xz
# oczekiwane: Library runpath: [$ORIGIN/../lib]
# oczekiwane: xz (XZ Utils)
```

Ikona trafia do `usr/share/icons/hicolor/<rozmiar>/apps/` według wymiarów PNG — podawaj
kwadrat w standardowym rozmiarze (64, 128, 256, 512 px).

### AppImage w jednym kroku, z przypiętym runtime

Wtyczka `appimage` bez ustawień pobiera runtime z gałęzi `continuous` GitHuba przy każdej budowie.
`LDAI_RUNTIME_FILE` wskazuje runtime z pliku; runtime x86_64 jest początkiem AppImage appimagetool
zainstalowanego na serwerze (do przesunięcia `--appimage-offset`).

```bash przepis
A=/danaco-nexus/danaco-programs/kod/appimage/program/appimagetool-x86_64.AppImage
head -c "$("$A" --appimage-offset)" "$A" > runtime-x86_64
cp /usr/bin/xz . && bash "$SKILL_DIR/scripts/desktop-i-ikona.sh" xz >/dev/null
ARCH=x86_64 LDAI_RUNTIME_FILE=runtime-x86_64 LDAI_OUTPUT=Xz-1.0-x86_64.AppImage LDAI_NO_APPSTREAM=1 \
  linuxdeploy --appdir AppDir -e xz -d xz.desktop -i xz.png --output appimage > log 2>&1
grep -c Downloading log || true
./Xz-1.0-x86_64.AppImage --appimage-extract-and-run --version | head -1
# oczekiwane: 0
# oczekiwane: xz (XZ Utils)
```

Zmienne wtyczki: `LDAI_OUTPUT` (nazwa pliku), `LDAI_RUNTIME_FILE`, `LDAI_NO_APPSTREAM`,
`LDAI_UPDATE_INFORMATION` (np. `zsync|https://…`), `LDAI_COMP`, `LDAI_SIGN` i `LDAI_SIGN_KEY`.
Bez `ARCH` wtyczka przerywa pakowanie.

### Co linuxdeploy odrzuca

```bash przepis
printf '#!/bin/sh\necho skrypt\n' > start.sh
ARCH=x86_64 linuxdeploy --appdir B -e start.sh --create-desktop-file > log 2>&1 || echo "skrypt jako -e kod=$?"
grep -m1 -o 'Invalid magic bytes in file header' log
# oczekiwane: skrypt jako -e kod=134
# oczekiwane: Invalid magic bytes in file header
```

`-e` przyjmuje wyłącznie ELF. Aplikację startowaną skryptem (Python, Java, wrapper z
parametrami) składaj tak: binarki i biblioteki przez `-e`/`--deploy-deps-only`, własny skrypt
startowy przez `--custom-apprun start.sh` (linuxdeploy skopiuje go jako `AppRun` zamiast dowiązania).
`--create-desktop-file` tworzy prosty `.desktop`, ale ikonę i tak trzeba podać przez `-i`.

## Opcje używane najczęściej

| Opcja | Działanie |
|---|---|
| `-e PLIK` (wiele razy) | binarka ELF do `usr/bin` z zależnościami |
| `-l BIBLIOTEKA` | dodatkowa biblioteka (np. ładowana przez `dlopen`, której `ldd` nie widzi) |
| `--exclude-library 'wzorzec*'` | nie dołączaj pasujących bibliotek |
| `--deploy-deps-only ŚCIEŻKA` | dołącz zależności plików już leżących w AppDir, bez kopiowania ich |
| `-d PLIK.desktop`, `-i IKONA` | plik `.desktop` i ikona; nazwa ikony = pole `Icon=` |
| `--custom-apprun SKRYPT` | własny `AppRun` zamiast dowiązania do binarki |
| `--output appimage` | po złożeniu AppDir zbuduj AppImage |
| `-v0` | pełny dziennik (diagnoza brakujących bibliotek) |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| u klienta `version 'GLIBC_2.xx' not found` | budowa na nowym hoście | kompilacja i linuxdeploy w kontenerze najstarszej dystrybucji |
| `ElfFileParseError: Invalid magic bytes`, kod 134 | `-e` wskazuje skrypt | ELF w `-e`, skrypt przez `--custom-apprun` |
| `Downloading runtime file …` przy `--output appimage` | brak `LDAI_RUNTIME_FILE` | runtime z pliku (przepis 2) |
| aplikacja Qt lub GTK bez wtyczek, czcionek, okien | brak wtyczek `linuxdeploy-plugin-qt` / `-gtk` | zgłoś właścicielowi doinstalowanie wtyczki |
| biblioteka ładowana dynamicznie nie trafia do AppDir | `dlopen`, niewidoczne w zależnościach ELF | dodaj ją przez `-l` |
| „Could not find copyright files … dpkg-query” | plik spoza pakietu dpkg | ostrzeżenie, nie błąd |

## Pliki paczki

- `scripts/desktop-i-ikona.sh` — uruchom, gdy potrzebujesz poprawnego pliku `.desktop` (z
  `Categories`) i ikony PNG 64×64 dla programu przed wywołaniem `linuxdeploy -d … -i …`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `linuxdeploy` · danaco-id-0773 · plik `SKILL.md`
