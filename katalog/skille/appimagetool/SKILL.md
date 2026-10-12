---
name: appimagetool
description: "Pakuje gotowy katalog AppDir (AppRun, plik .desktop, ikona) w jeden uruchamialny plik AppImage dla Linuksa: obraz squashfs zstd z doklejonym runtime type2, przypięty runtime z pliku (--runtime-file), informacja o aktualizacjach (-u), podpis gpg (-s), wyłączenia (--exclude-file, .appimageignore). Używaj zawsze, gdy pada „zrób AppImage z tego katalogu”, „spakuj aplikację dla klienta na Linuksa jako jeden plik”, „AppImage nie startuje”, „Cannot mount AppImage”, „rozpakuj AppImage”, także gdy AppDir przygotował linuxdeploy albo framework. Biblioteki do AppDir zbiera linuxdeploy, pakiety .deb i .rpm robi nfpm, Flatpak flatpak-builder."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka na /danaco-nexus/danaco-programs/kod/appimage/program/appimagetool/AppRun), bez FUSE; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0629
  program: appimagetool
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "continuous 8c8c91f (build 295)"
---

# appimagetool

Zamienia katalog AppDir w plik `Nazwa-x86_64.AppImage`: buduje obraz squashfs (domyślnie zstd)
i dokleja przed nim runtime — mały statyczny program, który przy starcie montuje obraz i uruchamia
`AppRun`. Niczego nie dołącza i prawie niczego nie sprawdza: jakość AppImage zależy od AppDir.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `appimagetool` → `/danaco-nexus/danaco-programs/kod/appimage/program/appimagetool/AppRun` (rozpakowany AppImage) |
| wersja | `appimagetool, continuous build (git version 8c8c91f), build 295` |
| runtime | bez `--runtime-file` pobierany przy **każdej** budowie z gałęzi `continuous` GitHuba |
| FUSE | brak dla kont (`fusermount: mount failed: Permission denied`) — wynik uruchamiaj z `--appimage-extract-and-run` |
| `-l` / `--list` | sam program: „To be implemented”; nakładka `bin/appimagetool` (12.10.2026) liczy początek obrazu z nagłówka ELF i wypisuje listę przez `unsquashfs -l`, bez uruchamiania AppImage |

Kiedy co innego: zebranie bibliotek ELF, `.desktop`, ikony i `RUNPATH` do AppDir — `linuxdeploy`
(ma też wyjście `--output appimage`); pakiety systemowe `.deb`, `.rpm`, `.apk` — `nfpm`; Flatpak —
`flatpak-builder`; aplikacje Tauri, Electron, Rust — ich własne pakowanie (`tauri build`,
`electron-builder`, `cargo-packager`), które samo woła appimagetool.

## Wymagania wobec AppDir

W katalogu głównym AppDir muszą leżeć:

- `AppRun` — plik wykonywalny (binarka albo skrypt), od którego startuje aplikacja;
- dokładnie jeden `*.desktop` z polami `Type`, `Name`, `Exec`, `Icon` i **`Categories`** — brak
  `Categories` przerywa budowę kodem 1;
- ikona `<Icon>.png` (albo `.svg`) o nazwie z pola `Icon=`.

Brakujący `AppRun` nie jest wykrywany: budowa kończy się „Success”, a gotowy plik nie startuje.
Dlatego każdą budowę kończ uruchomieniem wyniku.

## Przepisy

Przepisy pracują offline: runtime wycina `scripts/runtime-lokalny.sh` z AppImage appimagetool
zainstalowanego na serwerze, a AppDir próbny tworzy `scripts/appdir-probny.sh`.

### Budowa z przypiętym runtime i uruchomienie bez FUSE

```bash przepis
bash "$SKILL_DIR/scripts/runtime-lokalny.sh" runtime-x86_64
bash "$SKILL_DIR/scripts/appdir-probny.sh" Demo.AppDir demo
ARCH=x86_64 appimagetool -n --runtime-file runtime-x86_64 --mksquashfs-opt -processors --mksquashfs-opt 4 \
  Demo.AppDir Demo-1.0-x86_64.AppImage > budowa.log 2>&1
grep -m1 -x Success budowa.log
./Demo-1.0-x86_64.AppImage --appimage-extract-and-run raz dwa
sha256sum Demo-1.0-x86_64.AppImage > Demo-1.0-x86_64.AppImage.sha256 && echo suma-zapisana
# oczekiwane: runtime: runtime-x86_64 (944632 B)
# oczekiwane: Success
# oczekiwane: demo uruchomiony: raz dwa
# oczekiwane: suma-zapisana
```

`ARCH` podawaj zawsze: przy AppDir bez binarek ELF (sam skrypt) appimagetool nie zgadnie
architektury i przerwie budowę. mksquashfs domyślnie zajmuje wszystkie 32 wątki serwera —
`--mksquashfs-opt -processors --mksquashfs-opt 4` je ogranicza. `-n` (`--no-appstream`) pomija kontrolę metadanych AppStream,
których AppDir zwykle nie ma. Runtime przechowuj z projektem razem z sumą — budowa jest wtedy
powtarzalna i nie zależy od sieci.

### Błędy, które przerywają budowę

```bash przepis
bash "$SKILL_DIR/scripts/runtime-lokalny.sh" rt >/dev/null
bash "$SKILL_DIR/scripts/appdir-probny.sh" Bez.AppDir demo >/dev/null
sed -i '/^Categories/d' Bez.AppDir/demo.desktop
ARCH=x86_64 appimagetool -n --runtime-file rt Bez.AppDir x.AppImage 2>&1 | grep -m1 Categories= || true
bash "$SKILL_DIR/scripts/appdir-probny.sh" Arch.AppDir demo >/dev/null
appimagetool -n --runtime-file rt Arch.AppDir y.AppImage > arch.log 2>&1 || echo "bez ARCH kod=$?"
grep -m1 -o 'Unable to guess the architecture' arch.log
# oczekiwane: .desktop file is missing a Categories= key
# oczekiwane: bez ARCH kod=1
# oczekiwane: Unable to guess the architecture
```

### Zawartość gotowego AppImage

```bash przepis
bash "$SKILL_DIR/scripts/runtime-lokalny.sh" rt >/dev/null
bash "$SKILL_DIR/scripts/appdir-probny.sh" D.AppDir demo >/dev/null
echo "dziennik" > D.AppDir/usr/bin/zbedny.log
printf 'usr/bin/*.log\n' > wykluczenia.txt
ARCH=x86_64 appimagetool -n --runtime-file rt --exclude-file wykluczenia.txt D.AppDir D.AppImage >/dev/null 2>&1
./D.AppImage --appimage-offset
./D.AppImage --appimage-extract >/dev/null && ls squashfs-root
ls squashfs-root/usr/bin | grep -c log || true
appimagetool -l D.AppImage | grep -x 'squashfs-root/AppRun'
# oczekiwane: 944632
# oczekiwane: AppRun
# oczekiwane: demo.desktop
# oczekiwane: 0
# oczekiwane: squashfs-root/AppRun
```

`--appimage-extract [wzorzec]` rozpakowuje obraz do `squashfs-root/` w bieżącym katalogu —
to sposób na wyciągnięcie plików; samą listę daje `appimagetool -l PLIK.AppImage`. `--exclude-file` wyklucza pliki wzorcami
mksquashfs względnymi wobec AppDir (`usr/bin/*.log`; sam `*.log` nie działa w podkatalogach).
Plik `.appimageignore` jest czytany z **bieżącego katalogu**, nie z AppDir.

### Informacja o aktualizacjach

```bash przepis
bash "$SKILL_DIR/scripts/runtime-lokalny.sh" rt >/dev/null
bash "$SKILL_DIR/scripts/appdir-probny.sh" U.AppDir demo >/dev/null
ARCH=x86_64 appimagetool -n --runtime-file rt -u 'zsync|https://pliki.example.com/Demo-latest-x86_64.AppImage.zsync' U.AppDir U.AppImage >/dev/null 2>&1
./U.AppImage --appimage-updateinformation
# oczekiwane: zsync|https://pliki.example.com/Demo-latest-x86_64.AppImage.zsync
```

Plik `.zsync` powstaje tylko, gdy w `PATH` jest `zsyncmake` (na serwerze go nie ma) — wtedy
publikujesz go obok AppImage, a aktualizacje pobierają tylko zmienione bloki.

## Podpis i kompresja

```bash
ARCH=x86_64 appimagetool -n --runtime-file runtime-x86_64 -s --sign-key 0x1234ABCD AppDir A.AppImage
ARCH=x86_64 appimagetool -n --runtime-file runtime-x86_64 --comp xz AppDir A.AppImage
```

`-s` wymaga klucza gpg konta (na serwerze brak) — podpis sprawdza `--appimage-signature`.
`--comp xz` daje mniejszy plik i wolniejszy start niż domyślny `zstd`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot mount AppImage, please check your FUSE setup` | brak FUSE dla konta, kontener | `--appimage-extract-and-run` albo `APPIMAGE_EXTRACT_AND_RUN=1` |
| `Failed to run …/AppRun: No such file or directory` przy starcie | AppDir bez `AppRun`, budowa przeszła | dodaj `AppRun` albo zbuduj AppDir przez `linuxdeploy` |
| `Downloading runtime file from …/continuous/…`, budowa wisi lub pada | brak `--runtime-file` | `scripts/runtime-lokalny.sh` i `--runtime-file` |
| u klienta `GLIBC_2.xx not found` | binarki i biblioteki z nowszego systemu | zbuduj AppDir na najstarszej wspieranej dystrybucji (`linuxdeploy` w kontenerze) |
| aplikacja bierze biblioteki systemowe zamiast dołączonych | AppDir składany ręcznie, bez `RUNPATH` | `linuxdeploy` ustawia `RUNPATH $ORIGIN/../lib` |
| `-l` wypisywało „To be implemented” | funkcja niezaimplementowana w programie; od 12.10.2026 obsługuje ją nakładka (ELF + `unsquashfs`) | `appimagetool -l PLIK.AppImage`; wyciągnięcie plików: `--appimage-extract` |

## Pliki paczki

- `scripts/runtime-lokalny.sh` — uruchom przed każdą budową, żeby dostać runtime x86_64 bez
  pobierania z sieci (wycina go z AppImage appimagetool na serwerze).
- `scripts/appdir-probny.sh` — uruchom, gdy potrzebujesz poprawnego AppDir do prób albo wzoru
  pliku `.desktop` i ikony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `appimagetool` · danaco-id-0629 · plik `SKILL.md`
