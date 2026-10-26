#!/usr/bin/env bash
# skill: msvc-pakiet-chromium
# danaco-id: danaco-id-0789
# program: msvc-pakiet-chromium
# plik: scripts/clang-cl-msvc.sh
# Użycie: clang-cl-msvc.sh [opcje i pliki clang-cl] [/link opcje lld-link]
# Dodaje cel x86_64-pc-windows-msvc, nagłówki i biblioteki MSVC 14.51 i SDK 10.0.28000 oraz nakładkę VFS
# (tworzoną raz w $VFS_MSVC albo $TMPDIR), więc wywołanie podaje tylko własne pliki i opcje.
set -euo pipefail
M=/danaco-nexus/danaco-programs/code/msvc/rozpakowane/vs18/VC/Tools/MSVC/14.51.36231
S="/danaco-nexus/danaco-programs/code/msvc/rozpakowane/sdk-10.0.28000.2270/Program Files/Windows Kits/10"
SV=10.0.28000.0
VFS="${VFS_MSVC:-${TMPDIR:-/tmp}/msvc-vfs-$SV-x64.yaml}"
[ -s "$VFS" ] || python3 "$(dirname "$(readlink -f "$0")")/nakladka-vfs.py" "$VFS" > /dev/null

kompilator=()
linker=()
po_link=0
for a in "$@"; do
  if [ "$a" = "/link" ]; then po_link=1; continue; fi
  if [ "$po_link" -eq 1 ]; then linker+=("$a"); else kompilator+=("$a"); fi
done

exec clang-cl --target=x86_64-pc-windows-msvc /nologo -vfsoverlay "$VFS" \
  -imsvc "$M/include" -imsvc "$S/Include/$SV/ucrt" -imsvc "$S/Include/$SV/um" -imsvc "$S/Include/$SV/shared" \
  "${kompilator[@]}" -fuse-ld=lld \
  /link /vfsoverlay:"$VFS" /LIBPATH:"$M/lib/x64" /LIBPATH:"$S/Lib/$SV/ucrt/x64" /LIBPATH:"$S/Lib/$SV/um/x64" \
  "${linker[@]}"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `msvc-pakiet-chromium` · danaco-id-0789 · plik `scripts/clang-cl-msvc.sh`
