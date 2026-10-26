#!/bin/bash
# skill: observable
# danaco-id: danaco-id-0156
# program: observable
# plik: scripts/nowy-raport.sh
# Użycie: bash nowy-raport.sh KATALOG [DANE.csv]
# Zakłada dwustronicowy raport ze wzorca assets/wzorzec-raportu: polskie formaty, paleta Okabe-Ito, karty KPI, wykres
# liniowy, słupkowy i mapa cieplna, ładowarki DuckDB. Bez DANE.csv powstaje deterministyczny zbiór przykładowy
# (kolumny data, godzina, miasto, kategoria, kwota). Katalog docelowy nie może istnieć.
set -eu

katalog="${1:?podaj katalog nowego raportu}"
dane="${2:-}"
[ ! -e "$katalog" ] || { echo "katalog juz istnieje: $katalog" >&2; exit 2; }
[ -z "$dane" ] || [ -f "$dane" ] || { echo "brak pliku danych: $dane" >&2; exit 2; }

paczka="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$katalog"
cp -r "$paczka/assets/wzorzec-raportu/." "$katalog/"
for strona in "$katalog"/src/*.md; do
    sed -i '/^<!--$/,$d; /^skill: observable$/d; /^danaco-id: /d; /^program: observable$/d; /^plik: /d; /^temat: /d' "$strona"
done
if [ -n "$dane" ]; then
    cp "$dane" "$katalog/src/data/zamowienia.csv"
else
    python3 "$paczka/scripts/dane-przykladowe.py" > "$katalog/src/data/zamowienia.csv"
fi
echo raport-gotowy
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `observable` · danaco-id-0156 · plik `scripts/nowy-raport.sh`
