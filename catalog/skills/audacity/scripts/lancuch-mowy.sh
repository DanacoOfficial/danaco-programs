#!/bin/sh
# skill: audacity
# danaco-id: danaco-id-0483
# program: audacity
# plik: scripts/lancuch-mowy.sh
# Użycie: lancuch-mowy.sh WEJSCIE.wav WYJSCIE.wav
# Łańcuch obróbki mowy w jednym przebiegu ffmpeg, w kolejności z checklisty skilla:
# filtr górnoprzepustowy 80 Hz, korektor +3 dB przy 3 kHz, filtr dolnoprzepustowy 16 kHz,
# kompresor, normalizacja głośności do -16 LUFS i limiter. Wynik ma 48 kHz.
# Odszumianie wykonaj wcześniej (deep-filter), bo łańcuch go nie obejmuje.
set -e
wejscie="$1"
wyjscie="$2"
ffmpeg -hide_banner -loglevel error -y -i "$wejscie" \
  -af "highpass=f=80,equalizer=f=3000:t=q:w=1:g=3,lowpass=f=16000,acompressor=threshold=-18dB:ratio=3:attack=20:release=250,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=-1dB" \
  -ar 48000 "$wyjscie"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `audacity` · danaco-id-0483 · plik `scripts/lancuch-mowy.sh`
