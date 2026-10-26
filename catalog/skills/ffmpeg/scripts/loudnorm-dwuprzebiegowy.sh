#!/usr/bin/env bash
# skill: ffmpeg
# danaco-id: danaco-id-1130
# program: ffmpeg
# plik: scripts/loudnorm-dwuprzebiegowy.sh
# Normalizacja głośności EBU R128 w dwóch przebiegach: pomiar loudnorm, potem korekta liniowa
# z podanymi wartościami zmierzonymi. Obraz kopiowany bez zmian, dźwięk AAC 48 kHz.
# Użycie: loudnorm-dwuprzebiegowy.sh WEJSCIE WYJSCIE [I=-16] [TP=-1.5] [LRA=11]
set -euo pipefail
we="$1"; wy="$2"; i="${3:--16}"; tp="${4:--1.5}"; lra="${5:-11}"
pomiar=$(ffmpeg -nostdin -hide_banner -i "$we" -vn \
  -af "loudnorm=I=$i:TP=$tp:LRA=$lra:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
pole() { printf '%s' "$pomiar" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
mi=$(pole input_i); mtp=$(pole input_tp); mlra=$(pole input_lra); mth=$(pole input_thresh); off=$(pole target_offset)
echo "pomiar: I=$mi LUFS, TP=$mtp dBTP, LRA=$mlra LU"
ffmpeg -nostdin -v error -y -i "$we" -c:v copy \
  -af "loudnorm=I=$i:TP=$tp:LRA=$lra:measured_I=$mi:measured_TP=$mtp:measured_LRA=$mlra:measured_thresh=$mth:offset=$off:linear=true,aresample=48000" \
  -c:a aac -b:a 192k "$wy"
echo "zapisano: $wy"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ffmpeg` · danaco-id-1130 · plik `scripts/loudnorm-dwuprzebiegowy.sh`
