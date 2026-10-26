#!/bin/bash
# skill: mat2
# danaco-id: danaco-id-0070
# program: mat2
# plik: scripts/czysc-katalog.sh
# Użycie: czysc-katalog.sh KATALOG
# Czyści mat2 każdy plik katalogu i podkatalogów z pominięciem plików *.cleaned.*, żeby kolejne uruchomienie
# nie produkowało nazw *.cleaned.cleaned.*. Wypisuje wiersz "wyczyszczono=N bledy=M"; kod wyjścia 1, gdy M > 0.
set -u

katalog="${1:?podaj katalog z plikami do wyczyszczenia}"
[ -d "$katalog" ] || { echo "to nie jest katalog: $katalog" >&2; exit 2; }

wyczyszczono=0
bledy=0
while IFS= read -r -d '' plik; do
    if mat2 "$plik" >/dev/null 2>&1; then
        wyczyszczono=$((wyczyszczono + 1))
    else
        echo "BLAD: $plik" >&2
        bledy=$((bledy + 1))
    fi
done < <(find "$katalog" -type f ! -name '*.cleaned.*' -print0)

echo "wyczyszczono=$wyczyszczono bledy=$bledy"
[ "$bledy" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mat2` · danaco-id-0070 · plik `scripts/czysc-katalog.sh`
