#!/bin/bash
# skill: enfuse
# danaco-id: danaco-id-0963
# program: enfuse
# plik: scripts/seria-ekspozycji.sh
# Próbna seria bracketingu z jednego zdjęcia: mnożenie w świetle liniowym (2 EV = 4x), TIFF 16-bit.
#   seria-ekspozycji.sh ZDJECIE [PRZEDROSTEK] -> PRZEDROSTEK-2.tif, PRZEDROSTEK0.tif, PRZEDROSTEK+2.tif
set -euo pipefail
zrodlo=${1:?podaj zdjęcie}
p=${2:-ev}
magick "$zrodlo" -colorspace RGB -evaluate multiply 0.25 -colorspace sRGB -depth 16 "${p}-2.tif"
magick "$zrodlo" -depth 16 "${p}0.tif"
magick "$zrodlo" -colorspace RGB -evaluate multiply 4 -colorspace sRGB -depth 16 "${p}+2.tif"
echo "${p}-2.tif ${p}0.tif ${p}+2.tif"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `enfuse` · danaco-id-0963 · plik `scripts/seria-ekspozycji.sh`
