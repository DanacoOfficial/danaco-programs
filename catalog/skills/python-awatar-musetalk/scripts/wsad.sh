#!/usr/bin/env bash
# skill: python-awatar-musetalk
# danaco-id: danaco-id-1160
# program: python-awatar-musetalk
# plik: scripts/wsad.sh
# Wsad MuseTalk: wiele zadań w jednym przebiegu (modele ładują się raz). Każde zadanie ma własną nazwę wyniku.
# Użycie: wsad.sh LISTA.tsv KATALOG_WYNIKÓW   (wiersz listy: FILM|ZDJĘCIE <tab> NAGRANIE <tab> NAZWA_WYNIKU.mp4; zmienna LIMIT_S)
set -euo pipefail
[ $# -eq 2 ] || { echo "użycie: wsad.sh LISTA.tsv KATALOG" >&2; exit 2; }
lista=$(realpath -m "$1"); katalog=$(realpath -m "$2")
mkdir -p "$katalog"
praca=$(mktemp -d "${TMPDIR:-/tmp}/musetalk-wsad-XXXXXX")
trap 'rm -rf "$praca"' EXIT
n=0
: > "$praca/zadanie.yaml"
while IFS=$'\t' read -r wideo dzwiek nazwa; do
  [ -n "$wideo" ] || continue
  wideo=$(realpath -m "$wideo"); dzwiek=$(realpath -m "$dzwiek")
  case "$wideo$dzwiek" in *" "*) echo "ścieżki ze spacją nie są obsługiwane: $wideo" >&2; exit 2;; esac
  printf 'task_%d:\n video_path: "%s"\n audio_path: "%s"\n result_name: "%s"\n' "$n" "$wideo" "$dzwiek" "$nazwa" >> "$praca/zadanie.yaml"
  n=$((n + 1))
done < "$lista"
[ "$n" -gt 0 ] || { echo "pusta lista zadań" >&2; exit 2; }
cd /danaco-nexus/danaco-programs/video/awatary/musetalk/program
nice -n 10 timeout "${LIMIT_S:-7200}" python-awatar-musetalk -m scripts.inference \
  --inference_config "$praca/zadanie.yaml" --result_dir "$praca/wyniki" \
  --unet_config models/musetalkV15/musetalk.json --version v15 > "$praca/dziennik.txt" 2>&1 || true
bledy=$(grep -c 'Error occurred' "$praca/dziennik.txt" || true)
cp "$praca"/wyniki/v15/*.mp4 "$katalog"/ 2>/dev/null || true
echo "zadań: $n, błędów w dzienniku: $bledy, wyników: $(ls "$katalog"/*.mp4 2>/dev/null | wc -l)"
[ "$bledy" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-musetalk` · danaco-id-1160 · plik `scripts/wsad.sh`
