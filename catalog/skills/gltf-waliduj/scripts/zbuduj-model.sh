#!/usr/bin/env bash
# skill: gltf-waliduj
# danaco-id: danaco-id-0018
# program: gltf-waliduj
# plik: scripts/zbuduj-model.sh
#
# Tworzy w bieżącym katalogu najmniejszy poprawny model glTF 2.0: jeden trójkąt.
# Wynik: trojkat.gltf (dane w identyfikatorze data:), trojkat.glb (kontener binarny)
# oraz bufor.bin (surowy bufor użyty w obu plikach). Skrypt niczego nie pobiera.
set -eu

zapisz_le32() {
  local n=$1
  printf "$(printf '\\x%02x\\x%02x\\x%02x\\x%02x' $((n & 255)) $(((n >> 8) & 255)) $(((n >> 16) & 255)) $(((n >> 24) & 255)))"
}

# Indeksy 0, 1, 2 jako uint16 z dopełnieniem do 8 bajtów, potem trzy wierzchołki float32:
# (0,0,0), (1,0,0), (0,1,0). Liczba 1.0 w float32 little-endian to bajty 00 00 80 3f.
{
  printf '\000\000\001\000\002\000\000\000'
  printf '\000\000\000\000\000\000\000\000\000\000\000\000'
  printf '\000\000\200\077\000\000\000\000\000\000\000\000'
  printf '\000\000\000\000\000\000\200\077\000\000\000\000'
} > bufor.bin

opis_wspolny='"asset":{"version":"2.0","generator":"zbuduj-model.sh"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],"meshes":[{"primitives":[{"attributes":{"POSITION":1},"indices":0}]}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":6,"target":34963},{"buffer":0,"byteOffset":8,"byteLength":36,"target":34962}],"accessors":[{"bufferView":0,"componentType":5123,"count":3,"type":"SCALAR","max":[2],"min":[0]},{"bufferView":1,"componentType":5126,"count":3,"type":"VEC3","max":[1,1,0],"min":[0,0,0]}]'

dane=$(base64 -w0 bufor.bin)
printf '{%s,"buffers":[{"uri":"data:application/octet-stream;base64,%s","byteLength":44}]}\n' \
  "$opis_wspolny" "$dane" > trojkat.gltf

json=$(printf '{%s,"buffers":[{"byteLength":44}]}' "$opis_wspolny")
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

# Skill `gltf-waliduj` · danaco-id-0018 · plik `scripts/zbuduj-model.sh`
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
