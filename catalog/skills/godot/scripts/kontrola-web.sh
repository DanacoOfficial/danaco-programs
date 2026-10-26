#!/usr/bin/env bash
# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/kontrola-web.sh
#
# Kontrola eksportu Web w przeglądarce: serwuje katalog z nagłówkami COOP i COEP, robi zrzut przez playwright,
# mierzy go i wypisuje ostrzeżenie, gdy ekran wygląda na komunikat błędu silnika zamiast gry.
# Użycie: kontrola-web.sh <katalog eksportu z index.html> <zrzut.png> [czas oczekiwania w ms, domyślnie 6000]
# Zmienne: PORT - port nasłuchu na 127.0.0.1 (domyślnie losowy powyżej 20000).
# Kod wyjścia: 0 zrzut zapisany i zmierzony, 1 brak zrzutu albo pusty ekran. Zrzut obejrzyj narzędziem Read.
set -u

if [ "$#" -lt 2 ]; then
    echo "użycie: kontrola-web.sh <katalog eksportu> <zrzut.png> [czas ms]" >&2
    exit 2
fi

katalog_skilla=$(cd "$(dirname "$0")/.." && pwd)
katalog=$1
zrzut=$(realpath -m "$2")
czas=${3:-6000}
port=${PORT:-$((20000 + RANDOM % 20000))}

python3 "$katalog_skilla/scripts/serwer-web.py" "$katalog" "$port" > /dev/null 2>&1 &
serwer=$!
trap 'kill "$serwer" 2>/dev/null' EXIT
sleep 1

export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright
timeout -k 3 120 playwright screenshot --wait-for-timeout "$czas" --viewport-size=1280,720 \
    "http://127.0.0.1:$port/index.html" "$zrzut" > /dev/null 2>&1
if [ ! -s "$zrzut" ]; then
    echo "brak zrzutu: przeglądarka nie otworzyła strony" >&2
    exit 1
fi
python-ocena "$katalog_skilla/scripts/ocena-zrzutu.py" "$zrzut"
kod=$?
echo "zapisano $zrzut (obejrzyj: ekran błędu silnika też daje wynik ok)"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/kontrola-web.sh`
