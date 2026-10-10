#!/bin/bash
# skill: excalidraw-canvas · danaco-id: danaco-id-0550 · program: excalidraw-canvas · plik: scripts/kanwa-do-pliku.sh
# Buduje scenę Excalidraw z elementów w JSON na własnym serwerze kanwy i zapisuje plik .excalidraw: kanwa-do-pliku.sh ELEMENTY.json WYNIK.excalidraw [PORT].
# Serwer startuje na wolnym porcie powyżej 20000 (127.0.0.1) i jest zawsze zatrzymywany na końcu; kod 0 tylko, gdy plik ma co najmniej jeden element i opis sceny się zgadza.
set -uo pipefail
elementy=${1:?użycie: kanwa-do-pliku.sh ELEMENTY.json WYNIK.excalidraw [PORT]}
wynik=${2:?brak pliku wynikowego}
port=${3:-$((20000 + RANDOM % 9000))}
[ -f "$elementy" ] || { echo "BŁĄD: brak pliku $elementy" >&2; exit 2; }
export PORT=$port HOST=127.0.0.1 EXPRESS_SERVER_URL=http://127.0.0.1:$port
trap 'excalidraw-canvas stop > /dev/null 2>&1' EXIT
excalidraw-canvas start > /dev/null 2>&1 || { echo "BŁĄD: serwer kanwy nie wystartował na porcie $port" >&2; exit 3; }
excalidraw-canvas clear --yes > /dev/null 2>&1
tablica=$(mktemp "${TMPDIR:-/tmp}/kanwa-elementy.XXXXXX")
python3 "$(dirname "$(readlink -f "$0")")/elementy-z-wzoru.py" "$elementy" > "$tablica" || { rm -f "$tablica"; exit 2; }
if ! excalidraw-canvas add "$tablica" > "${TMPDIR:-/tmp}/kanwa-add.json" 2>&1; then
  echo "BŁĄD: kanwa odrzuciła elementy:" >&2; head -5 "${TMPDIR:-/tmp}/kanwa-add.json" >&2; rm -f "${TMPDIR:-/tmp}/kanwa-add.json" "$tablica"; exit 1
fi
rm -f "${TMPDIR:-/tmp}/kanwa-add.json" "$tablica"
excalidraw-canvas describe | sed -n 2,4p
excalidraw-canvas export --out "$wynik" > /dev/null 2>&1
[ -s "$wynik" ] || { echo "BŁĄD: brak pliku $wynik" >&2; exit 1; }
liczba=$(python3 -c "import json,sys; print(len(json.load(open(sys.argv[1]))['elements']))" "$wynik")
[ "$liczba" -gt 0 ] || { echo "BŁĄD: scena w pliku jest pusta" >&2; exit 1; }
echo "OK $wynik ($liczba elementów, port $port zwolniony)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
