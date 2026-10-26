#!/usr/bin/env bash
# skill: open-screenshot-generator
# danaco-id: danaco-id-0943
# program: open-screenshot-generator
# plik: scripts/podglad-interfejsu.sh
#
# Robi zrzut interfejsu edytora w Chrome bez okna i sprawdza, że plik PNG powstał.
# Użycie: podglad-interfejsu.sh <port> <plik.png> [szerokość] [wysokość]   (domyślnie 1280 800)
# Wyjście: wiersz plik-utworzony (kod 0) albo komunikat błędu (kod 1).
set -u

port="${1:?brak numeru portu}"
plik="$(realpath -m "${2:?brak ścieżki pliku PNG}")"
szerokosc="${3:-1280}"
wysokosc="${4:-800}"

env -u DISPLAY chrome --headless=new --no-sandbox --disable-gpu \
  --screenshot="$plik" --window-size="$szerokosc,$wysokosc" \
  "http://127.0.0.1:$port/" >/dev/null 2>&1

if [ -s "$plik" ]; then
  echo "plik-utworzony"
else
  echo "Chrome nie zapisał zrzutu: $plik" >&2
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `open-screenshot-generator` · danaco-id-0943 · plik `scripts/podglad-interfejsu.sh`
