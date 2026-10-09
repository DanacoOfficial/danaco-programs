#!/usr/bin/env bash
# skill: gltf-transform
# danaco-id: danaco-id-0017
# program: gltf-transform
# plik: scripts/utworz-model-probny.sh
#
# Tworzy najmniejszy poprawny model glTF 2.0: jeden trójkąt z danymi wierzchołków osadzonymi
# w pliku (identyfikator data: w polu uri bufora). Służy przepisom, które muszą same wytworzyć
# dane wejściowe w pustym katalogu.
#
# Użycie: utworz-model-probny.sh <plik.gltf> [nazwa-wezla]
#   plik.gltf    ścieżka pliku do utworzenia
#   nazwa-wezla  nazwa węzła sceny (domyślnie: trojkat); różne nazwy pozwalają sprawdzić merge

set -euo pipefail

cel="${1:?podaj ścieżkę pliku .gltf do utworzenia}"
nazwa_wezla="${2:-trojkat}"

# Trzy wierzchołki (0,0,0), (1,0,0), (0,1,0) jako liczby zmiennoprzecinkowe 32-bitowe
# w kolejności little-endian; 1.0 zapisuje się jako bajty 00 00 80 3f.
bufor=$(printf '\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x80\x3f\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x80\x3f\x00\x00\x00\x00' | base64 -w0)

cat > "$cel" <<EOF
{
  "asset": { "version": "2.0" },
  "scene": 0,
  "scenes": [ { "nodes": [ 0 ] } ],
  "nodes": [ { "name": "${nazwa_wezla}", "mesh": 0 } ],
  "meshes": [ { "name": "${nazwa_wezla}-siatka", "primitives": [ { "attributes": { "POSITION": 0 }, "mode": 4 } ] } ],
  "accessors": [
    { "bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3", "min": [ 0, 0, 0 ], "max": [ 1, 1, 0 ] }
  ],
  "bufferViews": [ { "buffer": 0, "byteOffset": 0, "byteLength": 36, "target": 34962 } ],
  "buffers": [ { "byteLength": 36, "uri": "data:application/octet-stream;base64,${bufor}" } ]
}
EOF

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gltf-transform` · danaco-id-0017 · plik `scripts/utworz-model-probny.sh`
