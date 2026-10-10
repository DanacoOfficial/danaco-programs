#!/usr/bin/env bash
# skill: scena-wideo
# danaco-id: danaco-id-1168
# program: scena-wideo
# plik: scripts/kontrola-petli.sh
# Sprawdza, czy film zapętla się bez widocznego skoku: porównuje różnicę ostatniej klatki od pierwszej
# z różnicą dwóch sąsiednich klatek (PSNR przez ffmpeg). Kod 0: szew nie gorszy niż zwykły krok o więcej niż 3 dB
# i nie lepszy o więcej niż 6 dB (ostatnia klatka powtarza pierwszą, więc pętla się zacina).
# Użycie: kontrola-petli.sh FILM
set -euo pipefail
[ $# -eq 1 ] && [ -f "$1" ] || { echo "użycie: kontrola-petli.sh FILM" >&2; exit 2; }
praca=$(mktemp -d); trap 'rm -rf "$praca"' EXIT
n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$1")
(( n >= 4 )) || { echo "film ma za mało klatek ($n)" >&2; exit 2; }
ffmpeg -nostdin -v error -i "$1" -vf "select='eq(n,0)+eq(n,1)+eq(n,$((n-1)))'" -fps_mode passthrough "$praca/k%d.png"
psnr() { ffmpeg -nostdin -hide_banner -i "$1" -i "$2" -lavfi psnr -f null - 2>&1 | grep -o 'average:[0-9.a-z]*' | cut -d: -f2; }
krok=$(psnr "$praca/k1.png" "$praca/k2.png")
szew=$(psnr "$praca/k1.png" "$praca/k3.png")
echo "klatki $n krok-psnr $krok szew-psnr $szew"
python3 - "$krok" "$szew" <<'PY'
import sys
krok, szew = (float("inf") if v == "inf" else float(v) for v in sys.argv[1:3])
if szew + 3.0 < krok:
    print("petla-ze-skokiem")
    sys.exit(1)
if szew > krok + 6.0:
    print("petla-ze-zdublowana-klatka")
    sys.exit(1)
print("petla-ok")
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scena-wideo` · danaco-id-1168 · plik `scripts/kontrola-petli.sh`
