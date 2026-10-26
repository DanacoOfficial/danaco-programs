#!/usr/bin/env bash
# skill: hyperframes
# danaco-id: danaco-id-1139
# program: hyperframes
# plik: scripts/warianty.sh
# Renderuje kilka krótkich wariantów (--batch, jakość draft), robi arkusz klatek każdego i ocenę rytmu.
# Użycie: warianty.sh PROJEKT WIERSZE.json KATALOG_WYNIKOW [klatki_co_sekunde=2]
# Wynik: KATALOG/w-N.mp4, KATALOG/arkusz-N.png (do obejrzenia narzędziem Read), tabela oceny na stdout.
set -uo pipefail
[ $# -ge 3 ] || { echo "użycie: warianty.sh PROJEKT WIERSZE.json KATALOG [klatki_co_sekunde]" >&2; exit 2; }
projekt=$1; wiersze=$2; wyniki=$3; co=${4:-2}
[ -f "$projekt/index.html" ] || { echo "brak pliku index.html w projekcie $projekt" >&2; exit 2; }
skill=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$wyniki"
dziennik=$(mktemp "${TMPDIR:-/tmp}/hf-warianty.XXXXXX")
trap 'rm -f "$dziennik"' EXIT
OMP_NUM_THREADS=4 nice -n 10 timeout "${LIMIT_RENDERU:-1800}" \
  hyperframes render "$projekt" --batch "$wiersze" -o "$wyniki/w-{index}.mp4" -q draft -w "${PROCESY_ROBOCZE:-2}" --quiet >"$dziennik" 2>&1
kod=$?
if [ $kod -ne 0 ]; then
  echo "render wariantów nie powiódł się (kod $kod):" >&2
  grep -v 'Render:trace' "$dziennik" | tail -15 >&2
  exit 1
fi
for f in "$wyniki"/w-*.mp4; do
  n=${f##*/w-}; n=${n%.mp4}
  czas=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  kolumny=$(awk -v c="$czas" -v k="$co" 'BEGIN { n = int(c * k); if (n < 2) n = 2; if (n > 8) n = 8; print n }')
  ffmpeg -nostdin -v error -y -i "$f" -vf "fps=$co,scale=480:-1,tile=${kolumny}x1" -frames:v 1 -update 1 "$wyniki/arkusz-$n.png"
done
python-ocena "$skill/scripts/ocena-ruchu.py" "$wyniki"/w-*.mp4
exit 0

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hyperframes` · danaco-id-1139 · plik `scripts/warianty.sh`
