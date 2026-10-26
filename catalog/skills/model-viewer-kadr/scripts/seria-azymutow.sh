#!/usr/bin/env bash
# skill: model-viewer-kadr
# danaco-id: danaco-id-0023
# program: model-viewer-kadr
# plik: scripts/seria-azymutow.sh
#
# Seria kadrów jednego modelu z kamerą obracaną wokół osi pionowej, do galerii produktu.
# Użycie: bash seria-azymutow.sh model.glb prefiks [krok_w_stopniach] [elewacja_w_stopniach]
# Wynik: prefiks-000.png, prefiks-045.png i dalej, aż do pełnego obrotu.
set -eu

if [ "$#" -lt 2 ]; then
  echo "użycie: seria-azymutow.sh model.glb prefiks [krok] [elewacja]" >&2
  exit 2
fi

model=$1
prefiks=$2
krok=${3:-45}
elewacja=${4:-75}

azymut=0
while [ "$azymut" -lt 360 ]; do
  numer=$(printf '%03d' "$azymut")
  env -u DISPLAY model-viewer-kadr "$model" -o "${prefiks}-${numer}.png" \
    --tlo transparent --cien 1 --orbita "${azymut}deg ${elewacja}deg auto" \
    --szer 800 --wys 600
  azymut=$((azymut + krok))
done

# Skill `model-viewer-kadr` · danaco-id-0023 · plik `scripts/seria-azymutow.sh`
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
