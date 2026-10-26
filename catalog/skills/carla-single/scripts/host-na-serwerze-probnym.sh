#!/bin/sh
# skill: carla-single
# danaco-id: danaco-id-0490
# program: carla-single
# plik: scripts/host-na-serwerze-probnym.sh
#
# Uruchamia nazwany serwer JACK bez karty dźwiękowej (sterownik dummy), uruchamia na nim carla-single z wtyczką
# podanego formatu na zadany czas i zatrzymuje serwer. Kod 124 z timeout oznacza, że host działał do końca czasu.
# Wypisuje wiersz kod_hosta=N. Dla LV2 ustawia LV2_PATH na katalogi systemowe, jeśli zmienna jest pusta.
# Użycie: host-na-serwerze-probnym.sh FORMAT WTYCZKA [SEKUNDY]   (np. lv2 http://calf.sourceforge.net/plugins/Reverb)

if [ "$#" -lt 2 ]; then
  echo "Użycie: host-na-serwerze-probnym.sh FORMAT WTYCZKA [SEKUNDY]" >&2
  exit 64
fi

format="$1"
wtyczka="$2"
sekundy="${3:-8}"
nazwa="danaco-proba-$$"
dziennik="${TMPDIR:-/danaco-nexus/danaco-cache}/jackd-$nazwa.log"

export JACK_NO_AUDIO_RESERVATION=1
export JACK_DEFAULT_SERVER="$nazwa"
export LV2_PATH="${LV2_PATH:-/usr/lib/lv2:/usr/lib/x86_64-linux-gnu/lv2}"

jackd -n "$nazwa" -d dummy -r 48000 -p 1024 > "$dziennik" 2>&1 &
pid_jack=$!
sleep 2

timeout "$sekundy" carla-single "$format" "$wtyczka" > /dev/null 2>&1
kod=$?
echo "kod_hosta=$kod"

kill "$pid_jack" 2> /dev/null
wait "$pid_jack" 2> /dev/null
exit 0

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `carla-single` · danaco-id-0490 · plik `scripts/host-na-serwerze-probnym.sh`
