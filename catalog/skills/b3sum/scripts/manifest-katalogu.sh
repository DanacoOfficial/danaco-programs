#!/bin/bash
# skill: b3sum
# danaco-id: danaco-id-0249
# program: b3sum
# plik: scripts/manifest-katalogu.sh
# Użycie: bash manifest-katalogu.sh zbuduj KATALOG [MANIFEST]    albo    bash manifest-katalogu.sh sprawdz KATALOG [MANIFEST]
# zbuduj zapisuje w KATALOGU manifest sum BLAKE3 wszystkich plików drzewa (ścieżki względne, kolejność bajtowa, bez
# samego manifestu; domyślnie MANIFEST.b3). sprawdz weryfikuje manifest z wnętrza tego samego katalogu, bo ścieżki są
# względne. Kod wyjścia sprawdz: 0 wszystko zgodne, 1 niezgodność albo brak pliku, 2 błąd użycia.
set -u

tryb="${1:-}"
katalog="${2:-}"
manifest="${3:-MANIFEST.b3}"

if [ -z "$tryb" ] || [ ! -d "$katalog" ]; then
    echo "Użycie: manifest-katalogu.sh zbuduj|sprawdz KATALOG [MANIFEST]" >&2
    exit 2
fi

case "$tryb" in
    zbuduj)
        (cd "$katalog" && find . -type f ! -name "$(basename "$manifest")" -print0 \
            | LC_ALL=C sort -z | xargs -0 -r b3sum > "$manifest")
        echo "zapisano $manifest: $(wc -l < "$katalog/$manifest") plikow"
        ;;
    sprawdz)
        (cd "$katalog" && b3sum --check "$manifest")
        ;;
    *)
        echo "nieznany tryb: $tryb" >&2
        exit 2
        ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `b3sum` · danaco-id-0249 · plik `scripts/manifest-katalogu.sh`
