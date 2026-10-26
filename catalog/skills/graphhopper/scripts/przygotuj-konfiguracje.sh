#!/bin/bash
# skill: graphhopper
# danaco-id: danaco-id-0138
# program: graphhopper
# plik: scripts/przygotuj-konfiguracje.sh
# Użycie: bash przygotuj-konfiguracje.sh PLIK_PBF PORT PORT_ADMIN [KATALOG_GRAFU]
# Zapisuje config.yml w katalogu bieżącym na podstawie szablonu assets/config.yml. Porty muszą być większe niż 20000,
# bo niższe zajmują usługi serwera. Serwer GraphHoppera słucha wyłącznie na 127.0.0.1.
set -eu

pbf="${1:?podaj plik .osm.pbf}"
port="${2:?podaj port aplikacji}"
port_admin="${3:?podaj port administracyjny}"
graf="${4:-graf}"

for numer in "$port" "$port_admin"; do
    case "$numer" in
        ''|*[!0-9]*) echo "port musi byc liczba: $numer" >&2; exit 2 ;;
    esac
    if [ "$numer" -le 20000 ]; then
        echo "port musi byc wiekszy niz 20000: $numer" >&2
        exit 2
    fi
done

szablon="$(dirname "$0")/../assets/config.yml"
[ -f "$szablon" ] || { echo "brak szablonu: $szablon" >&2; exit 3; }

sed -e "s|@PBF@|$pbf|" -e "s|@GRAF@|$graf|" -e "s|@PORT@|$port|" -e "s|@PORT_ADMIN@|$port_admin|" \
    "$szablon" > config.yml
echo "zapisano config.yml: dane $pbf, graf $graf, porty $port i $port_admin"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `graphhopper` · danaco-id-0138 · plik `scripts/przygotuj-konfiguracje.sh`
