#!/usr/bin/env bash
# skill: acestep-neural-codec
# danaco-id: danaco-id-0480
# program: acestep-neural-codec
# plik: scripts/kodek-obieg.sh
# Koduje nagranie neuronowym kodekiem ACE-Step i dekoduje je do osobnego pliku, wypisuje rozmiar latentu,
# przepływność i długość. Dekodowanie bez -o nadpisałoby źródłowy WAV, dlatego wynik ma przyrostek -dekod.
# Użycie: kodek-obieg.sh PLIK.wav [vae|q8|q4] [KATALOG]
set -euo pipefail
we="${1:?podaj plik WAV albo MP3}"
jakosc="${2:-q8}"
katalog="${3:-.}"
vae=/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf/vae-BF16.gguf
case "$jakosc" in
  vae) opcja="" rozsz=vae ;;
  q8) opcja="--q8" rozsz=nac8 ;;
  q4) opcja="--q4" rozsz=nac4 ;;
  *) echo "jakość: vae, q8 albo q4" >&2; exit 2 ;;
esac
mkdir -p "$katalog"
nazwa="$(basename "${we%.*}")"
latent="$katalog/$nazwa.$rozsz"
wy="$katalog/$nazwa-dekod.wav"
# shellcheck disable=SC2086
acestep-neural-codec --vae "$vae" --encode -i "$we" -o "$latent" $opcja > "$katalog/kodek.log" 2>&1
acestep-neural-codec --vae "$vae" --decode -i "$latent" -o "$wy" >> "$katalog/kodek.log" 2>&1
sekundy=$(soxi -D "$wy")
bajty=$(wc -c < "$latent")
echo "latent: $latent ($bajty B)"
awk -v b="$bajty" -v s="$sekundy" 'BEGIN { printf "przepływność: %.1f kb/s\n", b * 8 / s / 1000 }'
echo "dekodowany: $wy ($(soxi -r "$wy") Hz, $(soxi -c "$wy") kanały, $sekundy s)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-neural-codec` · danaco-id-0480 · plik `scripts/kodek-obieg.sh`
