#!/usr/bin/env bash
# skill: python-wideo
# danaco-id: danaco-id-1164
# program: python-wideo
# plik: scripts/materialy-probne.sh
# Tworzy w katalogu bieżącym materiał do prób: krotki.mp4 (1 s, 320x180, 25 kl./s), dwie-sceny.mp4 (czerwony i niebieski po 1,5 s),
# mowa.wav (lektor Piper, polskie zdania) i mowa.mp4 (obraz 320x180 z tą ścieżką dźwiękową).
# Użycie: materialy-probne.sh
set -euo pipefail
ffmpeg -nostdin -v error -y -f lavfi -i "testsrc2=s=320x180:r=25:d=1" -c:v libx264 -pix_fmt yuv420p krotki.mp4
ffmpeg -nostdin -v error -y -f lavfi -i "color=c=red:s=320x180:r=25:d=1.5" -f lavfi -i "color=c=blue:s=320x180:r=25:d=1.5" \
  -filter_complex "[0][1]concat=n=2:v=1:a=0" -c:v libx264 -pix_fmt yuv420p dwie-sceny.mp4
echo 'Dzień dobry. Przestrzeń pracy pamięta kontekst i działa razem z Tobą. Zapraszamy na prezentację.' \
  | piper -q -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f mowa.wav >/dev/null
czas=$(ffprobe -v error -show_entries format=duration -of csv=p=0 mowa.wav)
ffmpeg -nostdin -v error -y -f lavfi -i "color=c=0x1b2a49:s=320x180:r=25:d=$czas" -i mowa.wav -shortest \
  -c:v libx264 -pix_fmt yuv420p -c:a aac mowa.mp4
echo "materiały: krotki.mp4 dwie-sceny.mp4 mowa.wav mowa.mp4 ($czas s mowy)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-wideo` · danaco-id-1164 · plik `scripts/materialy-probne.sh`
