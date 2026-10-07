#!/usr/bin/env bash
# Pomiar jakości renderu logo 3D (PNG): prześwietlenia, zgniecione czernie, szum tła, kadr.
# Użycie: kontrola-renderu.sh RENDER.png
# Progi (grafika produktowa): prześwietlone piksele < 0,5% (poza odblaskami punktowymi),
# czysta czerń < 30% kadru, szum tła (odch. std. wycinka tła) < 1,5%, logo zajmuje 45–80% szerokości.
set -uo pipefail; export LC_ALL=C
F=${1:?png}
read -r W H A < <(magick identify -format '%w %h %[opaque]\n' "$F" | head -1)
clip=$(magick "$F" -alpha off -colorspace gray -threshold 99.6% -format '%[fx:mean*100]' info:)
czern=$(magick "$F" -background white -alpha remove -alpha off -colorspace gray -negate -threshold 99.2% -format '%[fx:mean*100]' info:)
jasn=$(magick "$F" -alpha off -colorspace gray -format '%[fx:mean*100]' info:)
# szum: odchylenie std. w lewym górnym rogu (zwykle samo tło), po odjęciu rozmycia (tylko składowa wysokoczęstotliwościowa)
szum=$(magick "$F" -alpha off -colorspace gray -crop "$((W/8))x$((H/8))+$((W/40))+$((H/40))" +repage \
       \( +clone -blur 0x2 \) -compose minus -composite -format '%[fx:standard_deviation*100]' info:)
bb=""
# kadr liczymy tylko dla PNG z alfą (scena przezroczysta): prostokąt nieprzezroczystych pikseli.
# W scenach studyjnych smugi softboxów na cykloramie i poświata psują każdą heurystykę – oceń okiem.
[ "$A" = "False" ] && bb=$(magick "$F" -alpha extract -threshold 10% -format '%@' info:)
printf 'rozmiar %sx%s | jasność średnia %.1f%%\n' "$W" "$H" "$jasn"
awk -v v="$clip" 'BEGIN{printf "prześwietlone (≥99,6%%): %.2f%% %s\n", v, (v<0.5?"OK":"ZA DUŻO – obniż --ekspozycja / moc")}'
awk -v v="$czern" 'BEGIN{printf "czysta czerń (≤0,8%%): %.1f%% %s\n", v, (v<30?"OK":"dużo – sprawdź, czy logo nie ginie w tle")}'
awk -v v="$szum" 'BEGIN{printf "szum tła: %.2f%% %s\n", v, (v<1.5?"OK":"widoczny – więcej --probki")}'
if [ -n "$bb" ]; then
  bw=${bb%%x*}; rest=${bb#*x}; bh=${rest%%+*}
  awk -v b="$bw" -v w="$W" -v bh="$bh" -v h="$H" 'BEGIN{p=b*100/w; printf "logo: %.0f%% szerokości, %.0f%% wysokości kadru %s\n", p, bh*100/h, (p>=45&&p<=85?"OK":"skoryguj --margines")}'
else echo "kadr: scena studyjna – oceń okiem (logo 45–80% szerokości, nie ucięte)"; fi
