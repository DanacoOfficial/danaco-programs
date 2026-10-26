#!/usr/bin/env bash
# skill: model-viewer-kadr
# danaco-id: danaco-id-0023
# program: model-viewer-kadr
# plik: scripts/zbuduj-model.sh
#
# Tworzy w bieżącym katalogu trojkat.glb: pomarańczowy, dwustronny trójkąt w poprawnym
# kontenerze GLB. Model służy jako dane wejściowe przepisów; skrypt niczego nie pobiera.
set -eu

zapisz_le32() {
  local n=$1
  printf "$(printf '\\x%02x\\x%02x\\x%02x\\x%02x' $((n & 255)) $(((n >> 8) & 255)) $(((n >> 16) & 255)) $(((n >> 24) & 255)))"
}

# Indeksy 0, 1, 2 (uint16) z dopełnieniem do 8 bajtów, potem wierzchołki float32:
# (0,0,0), (1,0,0), (0,1,0). Liczba 1.0 w float32 little-endian to bajty 00 00 80 3f.
{
  printf '\000\000\001\000\002\000\000\000'
  printf '\000\000\000\000\000\000\000\000\000\000\000\000'
  printf '\000\000\200\077\000\000\000\000\000\000\000\000'
  printf '\000\000\000\000\000\000\200\077\000\000\000\000'
} > bufor.bin

json='{"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],"meshes":[{"primitives":[{"attributes":{"POSITION":1},"indices":0,"material":0}]}],"materials":[{"pbrMetallicRoughness":{"baseColorFactor":[0.9,0.4,0.1,1],"metallicFactor":0},"doubleSided":true}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":6,"target":34963},{"buffer":0,"byteOffset":8,"byteLength":36,"target":34962}],"accessors":[{"bufferView":0,"componentType":5123,"count":3,"type":"SCALAR","max":[2],"min":[0]},{"bufferView":1,"componentType":5126,"count":3,"type":"VEC3","max":[1,1,0],"min":[0,0,0]}],"buffers":[{"byteLength":44}]}'
while (( ${#json} % 4 != 0 )); do json+=" "; done
dlugosc_json=${#json}
dlugosc_calosci=$((12 + 8 + dlugosc_json + 8 + 44))

{
  printf 'glTF'
  zapisz_le32 2
  zapisz_le32 "$dlugosc_calosci"
  zapisz_le32 "$dlugosc_json"
  printf 'JSON'
  printf '%s' "$json"
  zapisz_le32 44
  printf 'BIN\000'
  cat bufor.bin
} > trojkat.glb

# Skill `model-viewer-kadr` · danaco-id-0023 · plik `scripts/zbuduj-model.sh`
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
