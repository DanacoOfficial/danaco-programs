#!/usr/bin/env bash
# skill: python-awatar-ditto
# danaco-id: danaco-id-1155
# program: python-awatar-ditto
# plik: scripts/ditto.sh
# Uruchamia Ditto (mówiąca głowa) na CPU z bezwzględnymi ścieżkami, nice i timeout; usuwa plik pośredni.
# Użycie: ditto.sh ZDJĘCIE|FILM NAGRANIE.wav WYNIK.mp4   (zmienna LIMIT_S: limit czasu, domyślnie 1800)
set -euo pipefail
[ $# -eq 3 ] || { echo "użycie: ditto.sh ZDJĘCIE NAGRANIE WYNIK.mp4" >&2; exit 2; }
zrodlo=$(realpath "$1"); dzwiek=$(realpath "$2"); wynik=$(realpath -m "$3")
[ -s "$zrodlo" ] && [ -s "$dzwiek" ] || { echo "brak pliku wejściowego" >&2; exit 2; }
mkdir -p "$(dirname "$wynik")"
modele=/danaco-nexus/danaco-programs/modele/wideo/ditto-onnx
nice -n 10 timeout "${LIMIT_S:-1800}" python-awatar-ditto \
  /danaco-nexus/danaco-programs/wideo/awatary/ditto/program/inference.py \
  --data_root "$modele" --cfg_pkl "$modele/ditto_cfg/v0.4_hubert_cfg_onnx_cpu.pkl" \
  --audio_path "$dzwiek" --source_path "$zrodlo" --output_path "$wynik"
rm -f "$wynik.tmp.mp4"
echo "wynik: $wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-ditto` · danaco-id-1155 · plik `scripts/ditto.sh`
