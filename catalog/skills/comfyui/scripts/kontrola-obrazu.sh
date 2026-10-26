#!/usr/bin/env bash
# skill: comfyui
# danaco-id: danaco-id-0954
# program: comfyui
# plik: scripts/kontrola-obrazu.sh
# Kontroluje wygenerowane obrazy: wymiary, jasność, kontrast, obcięcie świateł i cieni, nasycenie i ostrość (wariancja laplasjanu).
# Użycie: kontrola-obrazu.sh PLIK... [--wymiary SZERxWYS]
#   Werdykt USZKODZONY: obraz prawie jednolity lub czarny albo biały kadr, albo wymiary inne niż oczekiwane.
#   Werdykt UWAGA: obcięte światła lub cienie powyżej 2% pikseli. Pozostałe: OK. Liczby służą do porównań wariantów tej samej sceny.
# Kod wyjścia: 0 wszystkie OK lub UWAGA, 1 przynajmniej jeden USZKODZONY, 2 błąd użycia.
set -uo pipefail
export LC_ALL=C

pliki=()
oczekiwane=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --wymiary) oczekiwane=$2; shift 2 ;;
    *) pliki+=("$1"); shift ;;
  esac
done

if [ "${#pliki[@]}" -eq 0 ]; then
  echo "BŁĄD: użycie: kontrola-obrazu.sh PLIK... [--wymiary SZERxWYS]" >&2
  exit 2
fi

kod=0
printf '%-34s %-9s %6s %6s %6s %6s %6s %8s %s\n' plik wymiary jasn. kontr. swiat% cienie% nasyc. ostrosc werdykt
for plik in "${pliki[@]}"; do
  if [ ! -f "$plik" ]; then
    echo "BŁĄD: brak pliku $plik" >&2
    kod=1
    continue
  fi
  wymiary=$(magick identify -format '%wx%h' "$plik[0]")
  jasnosc=$(magick "$plik[0]" -colorspace Gray -format '%[fx:mean]' info:)
  kontrast=$(magick "$plik[0]" -colorspace Gray -format '%[fx:standard_deviation]' info:)
  swiatla=$(magick "$plik[0]" -colorspace Gray -threshold 98% -format '%[fx:mean*100]' info:)
  cienie=$(magick "$plik[0]" -colorspace Gray -negate -threshold 98% -format '%[fx:mean*100]' info:)
  nasycenie=$(magick "$plik[0]" -colorspace HSL -channel G -separate +channel -format '%[fx:mean]' info:)
  ostrosc=$(magick "$plik[0]" -colorspace Gray -morphology Convolve Laplacian:0 -format '%[fx:standard_deviation*standard_deviation*1e4]' info:)
  werdykt=OK
  if awk -v j="$jasnosc" -v k="$kontrast" 'BEGIN { exit !(j < 0.03 || j > 0.97 || k < 0.02) }'; then
    werdykt="USZKODZONY (kadr jednolity)"
    kod=1
  elif [ -n "$oczekiwane" ] && [ "$wymiary" != "$oczekiwane" ]; then
    werdykt="USZKODZONY (wymiary $wymiary zamiast $oczekiwane)"
    kod=1
  elif awk -v s="$swiatla" -v c="$cienie" 'BEGIN { exit !(s > 2 || c > 2) }'; then
    werdykt="UWAGA (obcięte światła lub cienie)"
  fi
  printf '%-34s %-9s %6.3f %6.3f %6.2f %6.2f %6.3f %8.1f %s\n' "$(basename "$plik")" "$wymiary" "$jasnosc" "$kontrast" "$swiatla" "$cienie" "$nasycenie" "$ostrosc" "$werdykt"
done
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `comfyui` · danaco-id-0954 · plik `scripts/kontrola-obrazu.sh`
