#!/bin/bash
# skill: enblend
# danaco-id: danaco-id-0962
# program: enblend
# plik: scripts/kadry.sh
# Dwa próbne kadry panoramy z jednego zdjęcia: lewy 0..LEWY, prawy od PRAWY_OD do końca, prawy
# rozjaśniony o 15% (jak inna ekspozycja), oba jako TIFF z alfą i położeniem na wspólnym płótnie.
#   kadry.sh ZDJECIE [SZEROKOSC_KADRU=400] -> lewy.tif prawy.tif
set -euo pipefail
zrodlo=${1:?podaj zdjęcie}
kadr=${2:-400}
szer=$(magick identify -format '%w' "$zrodlo")
wys=$(magick identify -format '%h' "$zrodlo")
magick "$zrodlo" -crop "${kadr}x${wys}+0+0" -alpha set lewy.tif
magick "$zrodlo" -modulate 115 -crop "${kadr}x${wys}+$((szer - kadr))+0" -alpha set prawy.tif
magick identify -format '%f %wx%h%O\n' lewy.tif prawy.tif
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `enblend` · danaco-id-0962 · plik `scripts/kadry.sh`
