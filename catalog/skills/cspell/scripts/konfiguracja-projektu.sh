#!/bin/bash
# skill: cspell
# danaco-id: danaco-id-0387
# program: cspell
# plik: scripts/konfiguracja-projektu.sh
# Użycie: bash konfiguracja-projektu.sh [KATALOG] [SLOWO...]
# Zapisuje w KATALOGU (domyślnie bieżącym) plik cspell.json, który importuje polską konfigurację serwera (słownik pl_PL z
# odmianą, angielski) i dopisuje podane słowa do listy words (nazwy własne i terminy firmowe). Każdy cspell.json w katalogu
# wyłącza konfigurację domyślną nakładki, więc plik musi importować polską konfigurację sam. Import jest bezwzględny.
set -eu

katalog="${1:-.}"
[ "$#" -gt 0 ] && shift

konfiguracja=""
for kandydat in /danaco-nexus/danaco-programs/content/cspell-pl/cspell.json /danaco-nexus/danaco-programs/documents/cspell-pl/cspell.json; do
    if [ -f "$kandydat" ]; then
        konfiguracja="$kandydat"
        break
    fi
done
[ -n "$konfiguracja" ] || { echo "nie znaleziono polskiej konfiguracji cspell na serwerze" >&2; exit 3; }

slowa=""
for slowo in "$@"; do
    case "$slowo" in
        *\"*|*\\*) echo "niedozwolony znak w słowie: $slowo" >&2; exit 2 ;;
    esac
    slowa="$slowa${slowa:+, }\"$slowo\""
done

mkdir -p "$katalog"
cat > "$katalog/cspell.json" <<KONFIGURACJA
{
  "version": "0.2",
  "import": ["$konfiguracja"],
  "words": [$slowa]
}
KONFIGURACJA
echo "zapisano $katalog/cspell.json, import: $konfiguracja"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `cspell` · danaco-id-0387 · plik `scripts/konfiguracja-projektu.sh`
