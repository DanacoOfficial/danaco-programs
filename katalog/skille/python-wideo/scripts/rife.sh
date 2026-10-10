#!/usr/bin/env bash
# skill: python-wideo
# danaco-id: danaco-id-1164
# program: python-wideo
# plik: scripts/rife.sh
# Interpolacja klatek RIFE (wersja 4.25) na CPU: płynniejszy ruch albo zwolnione tempo, z kontrolą wyniku.
# --model musi wskazywać katalog z flownet.pkl (train_log), a nie katalog wersji.
# Użycie: rife.sh FILM WYNIK [MNOZNIK=2] [FPS_WYJSCIA]
#   FPS_WYJSCIA równy fps wejścia daje zwolnienie MNOZNIK razy (slow motion); bez niego fps rośnie MNOZNIK razy.
# Czas rośnie z liczbą klatek i rozdzielczością: dłuższy materiał najpierw na wycinku (ffmpeg -t 3).
set -uo pipefail
[ $# -ge 2 ] || { echo "użycie: rife.sh FILM WYNIK [MNOZNIK] [FPS_WYJSCIA]" >&2; exit 2; }
film=$1; wynik=$2; mnoznik=${3:-2}; fps=${4:-}
[ -f "$film" ] || { echo "brak pliku wejściowego: $film" >&2; exit 2; }
opcje=(--video="$film" --output="$wynik" --multi="$mnoznik"
  --model=/danaco-nexus/danaco-programs/modele/wideo/rife/v4.25/train_log)
[ -n "$fps" ] && opcje+=(--fps="$fps")
dziennik=$(mktemp "${TMPDIR:-/tmp}/rife.XXXXXX")
trap 'rm -f "$dziennik"' EXIT
OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 nice -n 10 timeout "${LIMIT_RIFE:-3600}" \
  python-wideo /danaco-nexus/danaco-programs/wideo/rife/program/inference_video.py "${opcje[@]}" >"$dziennik" 2>&1
kod=$?
if [ $kod -ne 0 ] || [ ! -s "$wynik" ]; then
  echo "RIFE nie powiódł się (kod $kod):" >&2
  tr '\r' '\n' <"$dziennik" | grep -v 'it/s' | tail -10 >&2
  exit 1
fi
klatki() { ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$1"; }
we=$(klatki "$film"); wy=$(klatki "$wynik")
echo "klatki: wejście $we, wynik $wy (mnożnik $mnoznik); fps wyniku $(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$wynik")"
python3 -c "import sys; sys.exit(0 if abs($wy - $we * $mnoznik) <= $mnoznik + 1 else 1)" || { echo "liczba klatek wyniku odbiega od oczekiwanej" >&2; exit 1; }

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-wideo` · danaco-id-1164 · plik `scripts/rife.sh`
