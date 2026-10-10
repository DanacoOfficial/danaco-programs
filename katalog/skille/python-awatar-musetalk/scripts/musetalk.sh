#!/usr/bin/env bash
# skill: python-awatar-musetalk
# danaco-id: danaco-id-1160
# program: python-awatar-musetalk
# plik: scripts/musetalk.sh
# Synchronizuje usta filmu albo zdjęcia z nagraniem (MuseTalk 1.5, CPU); sprawdza plik wyniku i błędy w dzienniku.
# Użycie: musetalk.sh FILM|ZDJĘCIE NAGRANIE.wav WYNIK.mp4   (zmienna LIMIT_S, domyślnie 3600)
# Ścieżki wejściowe bez spacji: program składa polecenia ffmpeg bez cytowania.
set -euo pipefail
[ $# -eq 3 ] || { echo "użycie: musetalk.sh FILM NAGRANIE WYNIK.mp4" >&2; exit 2; }
wideo=$(realpath -m "$1"); dzwiek=$(realpath -m "$2"); wynik=$(realpath -m "$3")
[ -s "$wideo" ] && [ -s "$dzwiek" ] || { echo "brak pliku wejściowego" >&2; exit 2; }
case "$wideo$dzwiek" in *" "*) echo "ścieżki ze spacją nie są obsługiwane przez program" >&2; exit 2;; esac
mkdir -p "$(dirname "$wynik")"
praca=$(mktemp -d "${TMPDIR:-/tmp}/musetalk-XXXXXX")
trap 'rm -rf "$praca"' EXIT
printf 'task_0:\n video_path: "%s"\n audio_path: "%s"\n result_name: "wynik.mp4"\n' "$wideo" "$dzwiek" > "$praca/zadanie.yaml"
cd /danaco-nexus/danaco-programs/wideo/awatary/musetalk/program
nice -n 10 timeout "${LIMIT_S:-3600}" python-awatar-musetalk -m scripts.inference \
  --inference_config "$praca/zadanie.yaml" --result_dir "$praca/wyniki" \
  --unet_config models/musetalkV15/musetalk.json --version v15 > "$praca/dziennik.txt" 2>&1 || true
if grep -q 'Error occurred' "$praca/dziennik.txt" || [ ! -s "$praca/wyniki/v15/wynik.mp4" ]; then
  grep -E 'Error occurred|Error' "$praca/dziennik.txt" | head -5 >&2
  echo "MuseTalk nie wytworzył wyniku" >&2
  exit 1
fi
cp "$praca/wyniki/v15/wynik.mp4" "$wynik"
echo "wynik: $wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-musetalk` · danaco-id-1160 · plik `scripts/musetalk.sh`
