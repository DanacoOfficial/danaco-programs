#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/kontrola-obrazu.sh
# Audyt pliku graficznego przed publikacją lub oddaniem: wymiary, MP, przestrzeń barw i profil ICC,
# głębia, alfa, orientacja EXIF, GPS i dane osobowe w metadanych, jakość JPEG, prześwietlenia/czernie,
# waga na piksel. Użycie: kontrola-obrazu.sh PLIK [PLIK…]
set -uo pipefail; export LC_ALL=C
for F in "$@"; do
  echo "== $F ($(stat -c %s "$F") B)"
  read -r W H CS D Q A < <(magick identify -format '%w %h %[colorspace] %z %Q %[opaque]\n' "$F[0]" 2>/dev/null | head -1)
  mp=$(awk -v w="$W" -v h="$H" 'BEGIN{printf "%.2f", w*h/1e6}')
  bpp=$(awk -v s="$(stat -c %s "$F")" -v w="$W" -v h="$H" 'BEGIN{printf "%.2f", s*8/(w*h)}')
  echo "   ${W}×${H} (${mp} MP), $CS, ${D} bit, nieprzezroczysty=$A, $bpp bit/piksel"
  icc=$(exiftool -s3 -ICC_Profile:ProfileDescription "$F" 2>/dev/null)
  case "$CS" in
    CMYK) echo "   UWAGA: CMYK – przeglądarki pokażą przekłamane barwy; na WWW konwertuj do sRGB z profilem";;
    sRGB|Gray) :;;
    *) echo "   UWAGA: przestrzeń $CS – sprawdź konwersję do sRGB";;
  esac
  [ -n "$icc" ] && echo "   profil ICC: $icc" || echo "   profil ICC: brak (zakładane sRGB)"
  case "$icc" in *P3*|*Adobe*|*ProPhoto*) echo "   UWAGA: profil szerokiej gamy – bez zarządzania barwą barwy wyblakną; na WWW: -profile sRGB";; esac
  ori=$(exiftool -s3 -n -Orientation "$F" 2>/dev/null); [ -n "$ori" ] && [ "$ori" != 1 ] && echo "   UWAGA: EXIF Orientation=$ori – przed -strip zrób -auto-orient"
  gps=$(exiftool -s3 -GPSPosition "$F" 2>/dev/null); [ -n "$gps" ] && echo "   PRYWATNOŚĆ: współrzędne GPS w metadanych ($gps) – usuń przed publikacją"
  for t in Artist Creator By-line OwnerName SerialNumber CameraSerialNumber; do
    v=$(exiftool -s3 -"$t" "$F" 2>/dev/null); [ -n "$v" ] && echo "   METADANE: $t obecne"
  done
  case "$F" in *.jpg|*.jpeg|*.JPG) [ "$Q" -gt 92 ] && echo "   INFO: jakość JPEG $Q – powyżej ~90 plik rośnie bez widocznej poprawy";; esac
  clip=$(magick "$F[0]" -alpha off -colorspace gray -threshold 99.6% -format '%[fx:mean*100]' info:)
  czern=$(magick "$F[0]" -alpha off -colorspace gray -negate -threshold 99.6% -format '%[fx:mean*100]' info:)
  awk -v c="$clip" -v z="$czern" 'BEGIN{printf "   prześwietlone %.2f%%, czysta czerń %.2f%%%s\n", c, z, (c>2?" – UWAGA przepalenia":"")}'
  [ "$W" -gt 3000 ] || [ "$H" -gt 3000 ] && echo "   INFO: > 3000 px – na WWW zmniejsz (obrazy-www.sh)"
done
true
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/kontrola-obrazu.sh`
