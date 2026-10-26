#!/usr/bin/env bash
# skill: linuxdeploy
# danaco-id: danaco-id-0773
# program: linuxdeploy
# plik: scripts/desktop-i-ikona.sh
#
# Tworzy w bieżącym katalogu <nazwa>.desktop (Type, Name, Exec, Icon, Categories, Terminal) i ikonę
# <nazwa>.png 64x64 — komplet wymagany przez linuxdeploy -d i -i. Exec i Icon = nazwa programu.
# Użycie: desktop-i-ikona.sh <nazwa> [kategoria]   (kategoria domyślnie Utility)
set -euo pipefail

nazwa="${1:?podaj nazwę programu}"
kategoria="${2:-Utility}"
printf '[Desktop Entry]\nType=Application\nName=%s\nExec=%s\nIcon=%s\nCategories=%s;\nTerminal=true\n' \
  "$nazwa" "$nazwa" "$nazwa" "$kategoria" > "$nazwa.desktop"
python3 - "$nazwa.png" <<'PY'
import struct, sys, zlib
def blok(typ, dane):
    return struct.pack(">I", len(dane)) + typ + dane + struct.pack(">I", zlib.crc32(typ + dane))
piksele = b"".join(b"\x00" + b"\x30\x80\x50" * 64 for _ in range(64))
naglowek = struct.pack(">IIBBBBB", 64, 64, 8, 2, 0, 0, 0)
with open(sys.argv[1], "wb") as plik:
    plik.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", naglowek) + blok(b"IDAT", zlib.compress(piksele)) + blok(b"IEND", b""))
PY
echo "utworzono $nazwa.desktop i $nazwa.png"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `linuxdeploy` · danaco-id-0773 · plik `scripts/desktop-i-ikona.sh`
