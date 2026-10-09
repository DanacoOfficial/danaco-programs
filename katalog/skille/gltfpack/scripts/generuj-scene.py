#!/usr/bin/env python3
# skill: gltfpack
# danaco-id: danaco-id-0019
# program: gltfpack
# plik: scripts/generuj-scene.py
"""Tworzy w bieżącym katalogu scena.gltf: trzy nazwane węzły z jedną siatką
(kwadrat) i jedną animacją przesunięcia środkowego węzła (31 klatek, 1 s).

Plik służy przepisom, które sprawdzają animacje, nazwy węzłów i instancje.
Bufor jest osadzony w pliku (data URI), więc scena jest jednym plikiem.
"""
import base64
import json
import math
import struct

POZYCJE = [(-0.5, -0.5, 0.0), (0.5, -0.5, 0.0), (0.5, 0.5, 0.0), (-0.5, 0.5, 0.0)]
INDEKSY = [0, 1, 2, 0, 2, 3]
LICZBA_KLATEK = 31


def zbuduj_bufor():
    czasy = [i / 30 for i in range(LICZBA_KLATEK)]
    przesuniecia = [(math.sin(2 * math.pi * t), 0.0, 0.0) for t in czasy]
    bufor = b"".join(struct.pack("<3f", *p) for p in POZYCJE)
    bufor += b"".join(struct.pack("<H", i) for i in INDEKSY) + b"\x00\x00"
    poczatek_czasow = len(bufor)
    bufor += b"".join(struct.pack("<f", t) for t in czasy)
    poczatek_przesuniec = len(bufor)
    bufor += b"".join(struct.pack("<3f", *p) for p in przesuniecia)
    return bufor, poczatek_czasow, poczatek_przesuniec


def zbuduj_scene():
    bufor, o_czasy, o_przesuniecia = zbuduj_bufor()
    return {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0, 1, 2]}],
        "nodes": [
            {"name": "lewy", "mesh": 0, "translation": [-2, 0, 0]},
            {"name": "srodek", "mesh": 0},
            {"name": "prawy", "mesh": 0, "translation": [2, 0, 0]},
        ],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
        "materials": [
            {"name": "czerwony", "pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.1, 0.1, 1]}}
        ],
        "buffers": [
            {
                "byteLength": len(bufor),
                "uri": "data:application/octet-stream;base64," + base64.b64encode(bufor).decode(),
            }
        ],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": 48, "target": 34962},
            {"buffer": 0, "byteOffset": 48, "byteLength": 12, "target": 34963},
            {"buffer": 0, "byteOffset": o_czasy, "byteLength": 4 * LICZBA_KLATEK},
            {"buffer": 0, "byteOffset": o_przesuniecia, "byteLength": 12 * LICZBA_KLATEK},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3",
             "min": [-0.5, -0.5, 0], "max": [0.5, 0.5, 0]},
            {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"},
            {"bufferView": 2, "componentType": 5126, "count": LICZBA_KLATEK, "type": "SCALAR",
             "min": [0], "max": [1]},
            {"bufferView": 3, "componentType": 5126, "count": LICZBA_KLATEK, "type": "VEC3"},
        ],
        "animations": [
            {
                "name": "kolysanie",
                "samplers": [{"input": 2, "output": 3, "interpolation": "LINEAR"}],
                "channels": [{"sampler": 0, "target": {"node": 1, "path": "translation"}}],
            }
        ],
    }


def main():
    with open("scena.gltf", "w", encoding="utf-8") as plik:
        json.dump(zbuduj_scene(), plik)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gltfpack` · danaco-id-0019 · plik `scripts/generuj-scene.py`
