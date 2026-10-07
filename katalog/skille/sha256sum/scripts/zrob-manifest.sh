#!/usr/bin/env bash
# skill: sha256sum
# danaco-id: danaco-id-0338
# program: sha256sum
# plik: scripts/zrob-manifest.sh
# Tworzy manifest sum SHA-256 wszystkich plików katalogu; ścieżki w manifeście są względne wobec katalogu.
# Użycie: zrob-manifest.sh KATALOG PLIK_MANIFESTU ; plik manifestu nie może leżeć wewnątrz katalogu
katalog="${1:?podaj katalog}"
manifest="${2:?podaj plik manifestu}"
[ -d "$katalog" ] || { echo "BŁĄD: $katalog nie jest katalogiem" >&2; exit 1; }
manifest_bezwzgledny="$(cd "$(dirname "$manifest")" && pwd)/$(basename "$manifest")"
case "$manifest_bezwzgledny" in
  "$(cd "$katalog" && pwd)"/*) echo "BŁĄD: manifest nie może leżeć wewnątrz katalogu" >&2; exit 1 ;;
esac
(cd "$katalog" && find . -type f -print0 | sort -z | xargs -0 -r sha256sum --) > "$manifest_bezwzgledny"
echo "manifest ${manifest}: $(wc -l < "$manifest_bezwzgledny") plików"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sha256sum` · danaco-id-0338 · plik `scripts/zrob-manifest.sh`
