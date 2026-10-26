#!/usr/bin/env bash
# skill: appimagetool
# danaco-id: danaco-id-0629
# program: appimagetool
# plik: scripts/appdir-probny.sh
#
# Tworzy minimalny AppDir <katalog> gotowy do pakowania: AppRun (skrypt wypisujący argumenty),
# <nazwa>.desktop z polami Type, Name, Exec, Icon, Categories oraz ikonę PNG 16x16.
# Użycie: appdir-probny.sh <katalog> [nazwa]   (katalog nie może istnieć; nazwa domyślnie demo)
set -euo pipefail

cel="${1:?podaj katalog AppDir}"
nazwa="${2:-demo}"
[ ! -e "$cel" ] || { echo "katalog $cel już istnieje" >&2; exit 2; }
mkdir -p "$cel/usr/bin"
printf '#!/bin/sh\necho "%s uruchomiony: $*"\n' "$nazwa" > "$cel/AppRun"
chmod +x "$cel/AppRun"
printf '[Desktop Entry]\nType=Application\nName=%s\nExec=%s\nIcon=%s\nCategories=Utility;\nTerminal=true\n' \
  "$nazwa" "$nazwa" "$nazwa" > "$cel/$nazwa.desktop"
python3 - "$cel/$nazwa.png" <<'PY'
import struct, sys, zlib
def blok(typ, dane):
    return struct.pack(">I", len(dane)) + typ + dane + struct.pack(">I", zlib.crc32(typ + dane))
piksele = b"".join(b"\x00" + b"\x20\x60\xa0" * 16 for _ in range(16))
naglowek = struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0)
with open(sys.argv[1], "wb") as plik:
    plik.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", naglowek) + blok(b"IDAT", zlib.compress(piksele)) + blok(b"IEND", b""))
PY
echo "AppDir gotowy: $cel"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `appimagetool` · danaco-id-0629 · plik `scripts/appdir-probny.sh`
