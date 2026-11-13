#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/obrazy-www.sh
# Zestaw responsywnych obrazów na stronę z jednego wzorca: szerokości × formaty (AVIF, WebP, JPEG),
# jakość dobierana wyszukiwaniem binarnym do PROGU percepcyjnego SSIMULACRA2 (zamiast „q=80 na oko”),
# najmniejszy plik spełniający próg; na końcu gotowy znacznik <picture> z srcset.
# Użycie: obrazy-www.sh WZOR.(jpg|png|tif) KATALOG [SZEROKOSCI="480 960 1600 2400"] [PROG=80]
#   PROG (SSIMULACRA2): 90 ≈ nieodróżnialne przy oglądaniu z bliska, 80 = wysoka jakość (domyślne,
#   zdjęcia na stronie), 70 = dobra (tła, miniatury), < 60 widoczne artefakty.
#   Zmienne: FORMATY="avif webp jpg", ROZMIAR_CSS="100vw" (atrybut sizes), ALT="opis".
set -uo pipefail; export LC_ALL=C
IN=${1:?wzorzec}; OUT=${2:?katalog}; SZER=${3:-480 960 1600 2400}; PROG=${4:-80}
FORMATY=${FORMATY:-avif webp jpg}
mkdir -p "$OUT"; b=$(basename "${IN%.*}")
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/www.XXXX")
W0=$(magick identify -format '%w' "$IN[0]"); H0=$(magick identify -format '%h' "$IN[0]")
koduj() { # format jakość wej wyj
  case $1 in
    avif) avifenc -q "$2" -s 6 -j 8 "$3" "$4" >/dev/null 2>&1 ;;
    webp) cwebp -quiet -q "$2" -m 6 -mt -sharp_yuv "$3" -o "$4" ;;   # sharp_yuv: ostrzejsze barwy 4:2:0 (bez niego q95 nie dał 80 pkt)
    jpg)  cjpegli "$3" "$4" -q "$2" >/dev/null 2>&1 ;;       # jpegli: zmierzone −19% wobec libjpeg (cjpeg q94 346 kB vs q90 282 kB przy 80 pkt, 1200 px)
  esac; }
ocena() { magick "$2" "$T/d.png" 2>/dev/null; ssimulacra2 "$1" "$T/d.png" 2>/dev/null | tail -1; }
echo "wzorzec ${W0}×${H0}, próg SSIMULACRA2 ≥ $PROG"
printf '%-8s %-5s %5s %8s %8s\n' szer format q ssimu2 bajty
declare -A SRC
for w in $SZER; do
  [ "$w" -gt "$W0" ] && { echo "pomijam $w px (wzorzec ma $W0 px – nie powiększaj)"; continue; }
  # skalowanie w przestrzeni liniowej (bez ciemnienia drobnych jasnych detali), lekkie wyostrzenie po zmniejszeniu
  magick "$IN[0]" -auto-orient -colorspace RGB -filter Lanczos -resize "${w}x" -colorspace sRGB \
         -unsharp 0x0.75+0.6+0.008 -strip "$T/r.png"
  for f in $FORMATY; do
    lo=20; hi=95; najl=""
    while [ $lo -le $hi ]; do      # najniższa jakość z wynikiem ≥ PROG
      q=$(( (lo+hi)/2 )); koduj "$f" "$q" "$T/r.png" "$T/x.$f"; s=$(ocena "$T/r.png" "$T/x.$f")
      if awk -v s="$s" -v p="$PROG" 'BEGIN{exit !(s>=p)}'; then najl=$q; hi=$((q-1)); else lo=$((q+1)); fi
    done
    [ -z "$najl" ] && najl=95
    koduj "$f" "$najl" "$T/r.png" "$OUT/$b-$w.$f"; s=$(ocena "$T/r.png" "$OUT/$b-$w.$f")
    printf '%-8s %-5s %5s %8.1f %8s\n' "$w" "$f" "$najl" "$s" "$(stat -c %s "$OUT/$b-$w.$f")"
    SRC[$f]="${SRC[$f]:+${SRC[$f]}, }$b-$w.$f ${w}w"
  done
done
ZAPAS=jpg; case " $FORMATY " in *" jpg "*) ;; *) ZAPAS=${FORMATY##* };; esac   # format znacznika <img>
SR=$(echo $SZER | awk '{print ($2 != "") ? $2 : $1}')
{
  echo "<picture>"
  for f in $FORMATY; do
    [ "$f" = "$ZAPAS" ] && continue
    echo "  <source type=\"image/$f\" srcset=\"${SRC[$f]:-}\" sizes=\"${ROZMIAR_CSS:-100vw}\">"
  done
  echo "  <img src=\"$b-$SR.$ZAPAS\" srcset=\"${SRC[$ZAPAS]:-}\" sizes=\"${ROZMIAR_CSS:-100vw}\""
  echo "       width=\"$W0\" height=\"$H0\" loading=\"lazy\" decoding=\"async\" alt=\"${ALT:-}\">"
  echo "</picture>"
} > "$OUT/$b.html"
echo "znacznik: $OUT/$b.html (width/height = proporcje → brak przeskoku układu, CLS)"
rm -r "$T" >/dev/null 2>&1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/obrazy-www.sh`
