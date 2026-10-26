#!/usr/bin/env bash
# skill: scrcpy
# danaco-id: danaco-id-0945
# program: scrcpy
# plik: scripts/nagraj-ekran.sh
# Nagrywa ekran telefonu Android bez okna: sprawdza urządzenie, ogranicza czas i sprawdza wynik.
# Użycie: nagraj-ekran.sh plik.mp4 [sekundy] [numer_seryjny]   (domyślnie 30 s, jedyne urządzenie)
# Kod wyjścia: 0 nagranie poprawne, 1 brak urządzenia lub błąd nagrania, 2 błąd użycia.
set -uo pipefail

if [ "$#" -lt 1 ]; then
  echo "BŁĄD: użycie: nagraj-ekran.sh plik.mp4 [sekundy] [numer_seryjny]" >&2
  exit 2
fi

plik=$1
czas=${2:-30}
numer=${3:-}

urzadzenia=$(adb devices | awk 'NR > 1 && $2 == "device" { print $1 }')
if [ -z "$urzadzenia" ]; then
  echo "brak urządzenia w adb devices (debugowanie USB, kabel, autoryzacja)" >&2
  exit 1
fi

opcje=(--no-window --no-audio --record "$plik" --time-limit "$czas")
if [ -n "$numer" ]; then
  opcje+=(-s "$numer")
elif [ "$(printf '%s\n' "$urzadzenia" | wc -l)" -gt 1 ]; then
  echo "kilka urządzeń: podaj numer seryjny jako trzeci argument" >&2
  exit 2
fi

if ! timeout $((czas + 30)) scrcpy "${opcje[@]}"; then
  echo "BŁĄD: scrcpy zakończył się niepowodzeniem" >&2
  exit 1
fi

dlugosc=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$plik" 2> /dev/null || true)
if [ -z "$dlugosc" ]; then
  echo "BŁĄD: nagranie nieczytelne: $plik" >&2
  exit 1
fi
echo "nagranie: $plik, długość ${dlugosc} s"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scrcpy` · danaco-id-0945 · plik `scripts/nagraj-ekran.sh`
