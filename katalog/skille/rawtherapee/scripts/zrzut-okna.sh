#!/bin/sh
# skill: rawtherapee
# danaco-id: danaco-id-0988
# program: rawtherapee
# plik: scripts/zrzut-okna.sh
set -eu

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    echo "użycie: zrzut-okna.sh WEJŚCIE ZRZUT.png [SEKUNDY=20]" >&2
    exit 2
fi
wejscie=$1
zrzut=$2
czekaj=${3:-20}
: "${XDG_CONFIG_HOME:?ustaw XDG_CONFIG_HOME na katalog zadania}"
: "${XDG_CACHE_HOME:?ustaw XDG_CACHE_HOME na katalog zadania}"

timeout $((czekaj + 60)) xvfb-run -a -s "-screen 0 1280x800x24" sh -c '
    rawtherapee "$1" > rawtherapee-okno.log 2>&1 &
    pid=$!
    sleep "$3"
    xwininfo -root -tree | grep -o "\"RawTherapee [0-9.]*\"" | head -1
    magick import -window root "$2"
    kill "$pid"
' sh "$wejscie" "$zrzut" "$czekaj"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rawtherapee` · danaco-id-0988 · plik `scripts/zrzut-okna.sh`
