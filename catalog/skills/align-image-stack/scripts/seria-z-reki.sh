#!/bin/bash
# skill: align-image-stack
# danaco-id: danaco-id-0946
# program: align_image_stack
# plik: scripts/seria-z-reki.sh
# Próbna seria „z ręki”: trzy wycinki 600x400 przesunięte o kilka pikseli, z ekspozycją -2, 0, +2 EV.
#   seria-z-reki.sh ZDJECIE -> k0.jpg k1.jpg k2.jpg
set -euo pipefail
zrodlo=${1:?podaj zdjęcie co najmniej 614x410}
i=0
for wariant in "+0+0 0.25" "+7+4 1" "+13+9 4"; do
  read -r przesuniecie mnoznik <<< "$wariant"
  magick "$zrodlo" -crop "600x400$przesuniecie" +repage -colorspace RGB \
    -evaluate multiply "$mnoznik" -colorspace sRGB "k$i.jpg"
  i=$((i + 1))
done
echo k0.jpg k1.jpg k2.jpg
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `align-image-stack` · danaco-id-0946 · plik `scripts/seria-z-reki.sh`
