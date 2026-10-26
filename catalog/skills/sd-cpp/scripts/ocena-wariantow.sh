#!/usr/bin/env bash
# skill: sd-cpp
# danaco-id: danaco-id-0047
# program: sd-cpp
# plik: scripts/ocena-wariantow.sh
# Mierzy warianty obrazu: jasność, kontrast, obcięcie świateł i cieni, spokój lewej i prawej strony kadru (miejsce na nagłówek) oraz estetykę.
# Użycie: ocena-wariantow.sh PLIK_LUB_KATALOG... [--bez-estetyki] [--pas 35]
#   spokoj_L i spokoj_P: energia detalu pasa o szerokości --pas procent kadru (odchylenie różnicy obrazu i jego rozmycia, x100); poniżej 1,5 = gładkie tło pod tekst, powyżej 4 = zajęte.
#   werdykt: USZKODZONY (kadr jednolity), UWAGA (światła lub cienie obcięte powyżej 2%), OK. Ocena estetyki: ocena-estetyki v25, skala ok. 1-10.
# Wynik: tabela posortowana malejąco według estetyki (bez estetyki: według nazwy). Kod wyjścia: 0 brak uszkodzonych, 1 jest uszkodzony, 2 błąd użycia.
set -uo pipefail
export LC_ALL=C

pliki=(); estetyka=1; pas=35
while [ "$#" -gt 0 ]; do
  case "$1" in
    --bez-estetyki) estetyka=0; shift ;;
    --pas) pas=$2; shift 2 ;;
    *) if [ -d "$1" ]; then
         while IFS= read -r f; do pliki+=("$f"); done < <(find "$1" -maxdepth 1 -type f \( -name '*.png' -o -name '*.jpg' -o -name '*.webp' \) ! -name 'plansza*' | sort)
       else pliki+=("$1"); fi
       shift ;;
  esac
done
[ "${#pliki[@]}" -gt 0 ] || { echo "BŁĄD: użycie: ocena-wariantow.sh PLIK_LUB_KATALOG... [--bez-estetyki]" >&2; exit 2; }

declare -A nota
if [ "$estetyka" -eq 1 ]; then
  while IFS=$'\t' read -r plik wartosc; do nota["$plik"]=$wartosc; done < <(
    OMP_NUM_THREADS=4 nice -n 10 ocena-estetyki --model v25 --json --watki 4 "${pliki[@]}" 2> /dev/null | jq -r '.[] | [.plik, .v25] | @tsv')
fi

tmp=$(mktemp)
kod=0
for plik in "${pliki[@]}"; do
  [ -f "$plik" ] || { echo "BŁĄD: brak pliku $plik" >&2; kod=1; continue; }
  wymiary=$(magick identify -format '%wx%h' "$plik[0]")
  jasnosc=$(magick "$plik[0]" -colorspace Gray -format '%[fx:mean]' info:)
  kontrast=$(magick "$plik[0]" -colorspace Gray -format '%[fx:standard_deviation]' info:)
  swiatla=$(magick "$plik[0]" -colorspace Gray -threshold 98% -format '%[fx:mean*100]' info:)
  cienie=$(magick "$plik[0]" -colorspace Gray -negate -threshold 98% -format '%[fx:mean*100]' info:)
  lewa=$(magick "$plik[0]" -gravity West -crop "${pas}%x100%+0+0" +repage -colorspace Gray \( +clone -blur 0x6 \) -compose Difference -composite -format '%[fx:standard_deviation*100]' info:)
  prawa=$(magick "$plik[0]" -gravity East -crop "${pas}%x100%+0+0" +repage -colorspace Gray \( +clone -blur 0x6 \) -compose Difference -composite -format '%[fx:standard_deviation*100]' info:)
  werdykt=OK
  if awk -v j="$jasnosc" -v k="$kontrast" 'BEGIN { exit !(j < 0.03 || j > 0.97 || k < 0.02) }'; then
    werdykt="USZKODZONY"; kod=1
  elif awk -v s="$swiatla" -v c="$cienie" 'BEGIN { exit !(s > 2 || c > 2) }'; then
    werdykt="UWAGA"
  fi
  printf '%s\t%s\t%.3f\t%.3f\t%.1f\t%.1f\t%.1f\t%.1f\t%s\t%s\n' "$plik" "$wymiary" "$jasnosc" "$kontrast" "$swiatla" "$cienie" \
    "$lewa" "$prawa" "${nota[$plik]:-brak}" "$werdykt" >> "$tmp"
done

{
  printf 'plik\twymiary\tjasn\tkontr\tswiatla%%\tcienie%%\tspokoj_L\tspokoj_P\testetyka\twerdykt\n'
  if [ "$estetyka" -eq 1 ]; then sort -t$'\t' -k9,9gr "$tmp"; else sort "$tmp"; fi
} | column -t -s $'\t'
rm -f "$tmp"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sd-cpp` · danaco-id-0047 · plik `scripts/ocena-wariantow.sh`
