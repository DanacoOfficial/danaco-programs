#!/bin/bash
# skill: mat2
# danaco-id: danaco-id-0070
# program: mat2
# plik: scripts/przygotuj-pliki.sh
# Użycie: bash przygotuj-pliki.sh
# Tworzy w katalogu bieżącym pliki testowe z metadanymi do przepisów skilla: zdjecie.jpg (autor, komentarz,
# oprogramowanie i GPS Warszawy) wraz z kopiami lekki.jpg, naklient.jpg i partia1.jpg, partia2.png oraz oferta.pdf.
set -eu

magick -size 320x240 gradient:blue-white zdjecie.jpg
exiftool -q -overwrite_original \
    -Artist="Jan Kowalski" -Comment="dane wewnetrzne klienta" -Software="Danaco Nexus Test" \
    -GPSLatitude=52.2297 -GPSLatitudeRef=N -GPSLongitude=21.0122 -GPSLongitudeRef=E zdjecie.jpg
cp zdjecie.jpg lekki.jpg
cp zdjecie.jpg naklient.jpg
cp zdjecie.jpg partia1.jpg

magick -size 100x100 xc:red partia2.png
exiftool -q -overwrite_original -Comment="dane wewnetrzne klienta" partia2.png

magick -size 200x100 xc:white oferta.pdf
exiftool -q -overwrite_original -Author="Jan Kowalski" -Title="Oferta wewnetrzna - tajne" oferta.pdf

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mat2` · danaco-id-0070 · plik `scripts/przygotuj-pliki.sh`
