#!/bin/sh
# skill: jalv
# danaco-id: danaco-id-0501
# program: jalv
# plik: scripts/host-na-serwerze-probnym.sh
#
# Uruchamia nazwany serwer JACK bez karty dźwiękowej (sterownik dummy), uruchamia na nim jalv z podaną wtyczką LV2
# w trybie konsolowym na zadany czas i zatrzymuje serwer. Kod 124 z timeout oznacza, że host działał do końca czasu.
# Wypisuje wiersz kod_hosta=N. Użycie: host-na-serwerze-probnym.sh URI_WTYCZKI [SEKUNDY]

if [ "$#" -lt 1 ]; then
  echo "Użycie: host-na-serwerze-probnym.sh URI_WTYCZKI [SEKUNDY]" >&2
  exit 64
fi

uri="$1"
sekundy="${2:-8}"
nazwa="danaco-proba-$$"
dziennik="${TMPDIR:-/danaco-nexus/danaco-cache}/jackd-$nazwa.log"

export JACK_NO_AUDIO_RESERVATION=1
export JACK_DEFAULT_SERVER="$nazwa"

jackd -n "$nazwa" -d dummy -r 48000 -p 1024 > "$dziennik" 2>&1 &
pid_jack=$!
sleep 2

sleep $((sekundy + 2)) | timeout "$sekundy" jalv -i "$uri" > /dev/null 2>&1
kod=$?
echo "kod_hosta=$kod"

kill "$pid_jack" 2> /dev/null
wait "$pid_jack" 2> /dev/null
exit 0

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jalv` · danaco-id-0501 · plik `scripts/host-na-serwerze-probnym.sh`
