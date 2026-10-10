#!/bin/bash
# skill: scsynth · danaco-id: danaco-id-0531 · program: scsynth · plik: scripts/renderuj.sh
# Renderuje partyturę OSC scsynth bez czasu rzeczywistego i mierzy wynik; kod 0 = jest dźwięk, 3 = cisza, 2 = błąd użycia.
# Użycie: renderuj.sh partytura.osc wynik.wav [wejście.wav|_] [częstotliwość] [kanały wejścia]
set -uo pipefail
osc=${1:?użycie: renderuj.sh partytura.osc wynik.wav [wejście.wav|_] [częstotliwość] [kanały wejścia]}
wy=${2:?brak pliku wynikowego}
we=${3:-_}
sr=${4:-48000}
kan_we=${5:-0}
nice -n 10 timeout 120 scsynth -D 0 -V -1 -N "$osc" "$we" "$wy" "$sr" WAV int16 -i "$kan_we" -o 2 2>&1 | grep -v nextOSCPacket
[ -s "$wy" ] || { echo "BŁĄD: scsynth nie zapisał $wy"; exit 2; }
echo "długość: $(soxi -D "$wy") s"
sox "$wy" -n stats 2>&1 | grep -E 'Pk lev dB|RMS lev dB'
rms=$(sox "$wy" -n stat 2>&1 | awk '/RMS +amplitude/{print $3}')
if awk -v r="$rms" 'BEGIN{exit !(r < 0.0005)}'; then
  echo "CISZA: sprawdź kolejność węzłów (źródła przed efektami) i numery szyn"
  exit 3
fi
echo "dźwięk: tak"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
