#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/social-grafiki.sh
# Komplet grafik do mediów społecznościowych z jednego zdjęcia: kadr „cover” wokół punktu
# zainteresowania, gradient pod tekst, nagłówek z łamaniem, logo, strefy bezpieczne; kontrola
# kontrastu tekstu (WCAG) w każdym formacie.
# Użycie: social-grafiki.sh ZDJECIE LOGO.png|svg "NAGŁÓWEK" KATALOG [FX=50] [FY=50]
#   FX, FY – punkt zainteresowania w % szerokości/wysokości zdjęcia (twarz, produkt) – kadr go nie utnie.
#   Zmienne: KROJ="Figtree-Bold" (nazwa z `magick -list font` albo ścieżka .ttf), BARWA_TEKSTU="#FFFFFF",
#            AKCENT="#8BC34A" (pasek nad nagłówkiem), FORMATY="og ig ig45 story".
# Formaty: og 1200×630 (Facebook/LinkedIn/link), ig 1080×1080, ig45 1080×1350, story 1080×1920.
set -uo pipefail; export LC_ALL=C
FOTO=${1:?zdjęcie}; LOGO=${2:?logo}; TXT=${3:?nagłówek}; OUT=${4:?katalog}; FX=${5:-50}; FY=${6:-50}
KROJ=${KROJ:-Figtree-Bold}; BT=${BARWA_TEKSTU:-#FFFFFF}; AK=${AKCENT:-#8BC34A}
mkdir -p "$OUT"; T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/social.XXXX")
read -r SW SH < <(magick identify -format '%w %h\n' "$FOTO[0]" | head -1)
case "$LOGO" in *.svg) resvg -w 800 "$LOGO" "$T/logo.png" 2>/dev/null;; *) cp "$LOGO" "$T/logo.png";; esac
for f in ${FORMATY:-og ig ig45 story}; do
  case $f in og) W=1200; H=630;; ig) W=1080; H=1080;; ig45) W=1080; H=1350;; story) W=1080; H=1920;; esac
  # strefy bezpieczne: story – góra 250 px (pasek profilu), dół 340 px (pole odpowiedzi)
  if [ "$f" = story ]; then GORA=250; DOL=340; else GORA=0; DOL=0; fi
  M=$(( W * 6 / 100 ))                                         # margines 6% szerokości
  # 1) kadr cover: skala tak, by pokryć W×H, okno przesunięte do punktu zainteresowania, w granicach zdjęcia
  read -r CW CH OX OY < <(awk -v sw="$SW" -v sh="$SH" -v w="$W" -v h="$H" -v fx="$FX" -v fy="$FY" 'BEGIN{
     s = (w/sw > h/sh) ? w/sw : h/sh; cw = w/s; ch = h/s;
     ox = sw*fx/100 - cw/2; oy = sh*fy/100 - ch/2;
     if (ox < 0) ox = 0; if (oy < 0) oy = 0; if (ox > sw-cw) ox = sw-cw; if (oy > sh-ch) oy = sh-ch;
     printf "%d %d %d %d\n", cw, ch, ox, oy }')
  magick "$FOTO[0]" -auto-orient -crop "${CW}x${CH}+${OX}+${OY}" +repage -resize "${W}x${H}!" "$T/t.png"
  # 2) nagłówek: łamanie przez caption: w polu o szerokości W-2M, wysokość ~28% kadru
  PT=$(( W / 15 )); PH=$(( (H - GORA - DOL) * 28 / 100 ))
  magick -background none -fill "$BT" -font "$KROJ" -size "$((W-2*M))x${PH}" -gravity southwest \
         -interline-spacing -$((PT/8)) caption:"$TXT" "$T/tekst.png"
  read -r TW TH < <(magick "$T/tekst.png" -trim -format '%w %h\n' info: | head -1)
  TY=$(( H - DOL - M - TH ))                                   # górna krawędź tekstu
  # 3)+4) gradient od dołu pod tekstem, przyciemniany stopniowo, aż kontrast tekstu w NAJJAŚNIEJSZYM
  #    miejscu pola (bloki 24×8, luminancja liniowa Rec.709) osiągnie 4,5:1 (WCAG AA); maks. krycie 0,92
  Lt=$(magick xc:"$BT" -colorspace RGB -grayscale Rec709Luminance -format '%[fx:maxima]' info:)
  for KR in 0.35 0.45 0.55 0.64 0.72 0.80 0.86 0.92; do
    # przejście (2M px) kończy się NAD tekstem, pod tekstem pełne krycie KR – inaczej górne wiersze
    # nagłówka stoją na jasnym tle (zmierzone: 2,9:1 przy liniowym gradiencie na całą wysokość)
    PR=$(( 2 * M )); G0=$(( TY - PR - PT / 2 )); [ "$G0" -lt 0 ] && G0=0
    magick -size "${W}x${PR}" gradient:"rgba(0,0,0,0)-rgba(0,0,0,$KR)" \
           -size "${W}x$(( H - G0 - PR ))" xc:"rgba(0,0,0,$KR)" -append "$T/grad.png"
    magick "$T/t.png" "$T/grad.png" -gravity northwest -geometry "+0+$G0" -composite "$T/t2.png"
    Lb=$(magick "$T/t2.png" -crop "${TW}x${TH}+${M}+${TY}" +repage -resize '24x8!' -colorspace RGB \
         -grayscale Rec709Luminance -format '%[fx:maxima]' info:)
    kr=$(awk -v a="$Lt" -v b="$Lb" 'BEGIN{x=(a>b?a:b); y=(a>b?b:a); printf "%.1f", (x+0.05)/(y+0.05)}')
    awk -v k="$kr" 'BEGIN{exit !(k>=4.5)}' && break
  done
  # logo: tło pod logo ciemne → wariant negatywowy (LOGO_NEGATYW), kontrast znaku do tła raportowany
  LW=$(( W * 22 / 100 )); LOGO_UZ="$T/logo.png"
  read -r LH < <(magick "$T/logo.png" -resize "${LW}x" -format '%h\n' info:)
  Ltl=$(magick "$T/t2.png" -crop "${LW}x${LH}+${M}+$((GORA + M))" +repage -colorspace RGB -grayscale Rec709Luminance -format '%[fx:mean]' info:)
  if [ -n "${LOGO_NEGATYW:-}" ] && awk -v l="$Ltl" 'BEGIN{exit !(l<0.18)}'; then
    case "$LOGO_NEGATYW" in *.svg) resvg -w 800 "$LOGO_NEGATYW" "$T/logo-n.png" 2>/dev/null;; *) cp "$LOGO_NEGATYW" "$T/logo-n.png";; esac
    LOGO_UZ="$T/logo-n.png"
  fi
  # średnia luminancja znaku ważona kryciem: mean(L·alfa) / mean(alfa)
  num=$(magick "$LOGO_UZ" \( +clone -alpha extract \) \( -clone 0 -alpha off -colorspace RGB -grayscale Rec709Luminance \) \
        -delete 0 -compose multiply -composite -format '%[fx:mean]' info:)
  den=$(magick "$LOGO_UZ" -alpha extract -format '%[fx:mean]' info:)
  Llogo=$(awk -v n="$num" -v d="$den" 'BEGIN{print (d>0?n/d:0)}')
  klogo=$(awk -v a="$Llogo" -v b="$Ltl" 'BEGIN{x=(a>b?a:b); y=(a>b?b:a); printf "%.1f", (x+0.05)/(y+0.05)}')
  # 5) składanie: tekst, pasek akcentu nad tekstem, logo w lewym górnym rogu (pod strefą bezpieczną)
  magick "$T/t2.png" \( "$T/tekst.png" -trim +repage \) -gravity northwest -geometry "+${M}+${TY}" -composite \
         -fill "$AK" -draw "rectangle $M,$((TY - PT/2 - 6)) $((M + W/10)),$((TY - PT/2))" \
         \( "$LOGO_UZ" -resize "${LW}x" \) -gravity northwest -geometry "+${M}+$((GORA + M))" -composite \
         -strip -quality 88 "$OUT/$f.jpg"
  stan=$(awk -v k="$kr" 'BEGIN{print (k>=4.5?"OK":"ZA NISKI – ciemniejszy gradient / inny kadr")}')
  printf '%-6s %4dx%-5d kadr %dx%d+%d+%d | gradient %s | tekst %s:1 %s | logo ~%s:1 | %s B\n' \
         "$f" "$W" "$H" "$CW" "$CH" "$OX" "$OY" "$KR" "$kr" "$stan" "$klogo" "$(stat -c %s "$OUT/$f.jpg")"
done
magick montage "$OUT"/*.jpg -geometry 300x300+6+6 -background '#222' "$OUT/przeglad.jpg" 2>/dev/null
echo "przegląd: $OUT/przeglad.jpg"
rm -r "$T" >/dev/null 2>&1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/social-grafiki.sh`
