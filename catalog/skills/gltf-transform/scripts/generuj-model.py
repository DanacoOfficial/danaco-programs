#!/usr/bin/env python3
# skill: gltf-transform
# danaco-id: danaco-id-0017
# program: gltf-transform
# plik: scripts/generuj-model.py
"""Generuje próbny model GLB: kula z teksturą PNG, bez zależności spoza biblioteki standardowej.

Użycie: generuj-model.py WYJSCIE.glb [--segmenty N] [--tekstura PX] [--wezly K]
                                      [--osobne-siatki] [--klatki F]

--segmenty       liczba podziałów kuli w obu osiach (domyślnie 24)
--tekstura       bok tekstury PNG w pikselach (domyślnie 256)
--wezly          liczba węzłów sceny wskazujących siatkę (domyślnie 1)
--osobne-siatki  każdy węzeł dostaje własną kopię siatki i danych (materiał do dedup i instance)
--klatki         liczba klatek animacji przesunięcia pierwszego węzła (domyślnie 0, bez animacji)
"""
import argparse
import json
import math
import struct
import zlib


def krok_generatora(stan):
    stan[0] = (stan[0] * 1103515245 + 12345) & 0x7FFFFFFF
    return stan[0]


def zakoduj_png(bok):
    stan = [20261007]
    wiersze = bytearray()
    for y in range(bok):
        wiersze.append(0)
        for x in range(bok):
            szum = krok_generatora(stan) % 48
            wiersze.extend(
                (
                    min(255, (x * 255 // max(1, bok - 1)) // 2 + szum),
                    min(255, (y * 255 // max(1, bok - 1)) // 2 + szum),
                    min(255, 96 + szum),
                )
            )

    def fragment(typ, dane):
        return (
            struct.pack(">I", len(dane))
            + typ
            + dane
            + struct.pack(">I", zlib.crc32(typ + dane) & 0xFFFFFFFF)
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + fragment(b"IHDR", struct.pack(">IIBBBBB", bok, bok, 8, 2, 0, 0, 0))
        + fragment(b"IDAT", zlib.compress(bytes(wiersze), 6))
        + fragment(b"IEND", b"")
    )


def zbuduj_kule(segmenty):
    pozycje, normalne, uv, indeksy = [], [], [], []
    for i in range(segmenty + 1):
        theta = math.pi * i / segmenty
        for j in range(segmenty + 1):
            phi = 2 * math.pi * j / segmenty
            x = math.sin(theta) * math.cos(phi)
            y = math.cos(theta)
            z = math.sin(theta) * math.sin(phi)
            pozycje.append((x, y, z))
            normalne.append((x, y, z))
            uv.append((j / segmenty, i / segmenty))
    szerokosc = segmenty + 1
    for i in range(segmenty):
        for j in range(segmenty):
            a = i * szerokosc + j
            b = a + szerokosc
            indeksy.extend((a, b, a + 1, a + 1, b, b + 1))
    return pozycje, normalne, uv, indeksy


def dopelnij(dane):
    return dane + b"\x00" * (-len(dane) % 4)


def main():
    parser = argparse.ArgumentParser(description="Generator próbnego modelu GLB")
    parser.add_argument("wyjscie")
    parser.add_argument("--segmenty", type=int, default=24)
    parser.add_argument("--tekstura", type=int, default=256)
    parser.add_argument("--wezly", type=int, default=1)
    parser.add_argument("--osobne-siatki", action="store_true")
    parser.add_argument("--klatki", type=int, default=0)
    arg = parser.parse_args()

    pozycje, normalne, uv, indeksy = zbuduj_kule(arg.segmenty)
    liczba_siatek = arg.wezly if arg.osobne_siatki else 1

    bufor = bytearray()
    widoki, akcesory = [], []

    def dodaj(dane, cel, typ, skladowa, liczba, minmax=None):
        przesuniecie = len(bufor)
        bufor.extend(dopelnij(dane))
        widok = {"buffer": 0, "byteOffset": przesuniecie, "byteLength": len(dane)}
        if cel:
            widok["target"] = cel
        widoki.append(widok)
        akcesor = {
            "bufferView": len(widoki) - 1,
            "componentType": skladowa,
            "count": liczba,
            "type": typ,
        }
        if minmax:
            akcesor["min"], akcesor["max"] = minmax
        akcesory.append(akcesor)
        return len(akcesory) - 1

    def splaszcz(lista):
        return [v for krotka in lista for v in krotka]

    dane_pozycji = struct.pack("<%df" % (len(pozycje) * 3), *splaszcz(pozycje))
    dane_normalnych = struct.pack("<%df" % (len(normalne) * 3), *splaszcz(normalne))
    dane_uv = struct.pack("<%df" % (len(uv) * 2), *splaszcz(uv))
    dane_indeksow = struct.pack("<%dI" % len(indeksy), *indeksy)
    granice = (
        [min(p[k] for p in pozycje) for k in range(3)],
        [max(p[k] for p in pozycje) for k in range(3)],
    )

    siatki = []
    for _ in range(liczba_siatek):
        atrybuty = {
            "POSITION": dodaj(dane_pozycji, 34962, "VEC3", 5126, len(pozycje), granice),
            "NORMAL": dodaj(dane_normalnych, 34962, "VEC3", 5126, len(normalne)),
            "TEXCOORD_0": dodaj(dane_uv, 34962, "VEC2", 5126, len(uv)),
        }
        indeks = dodaj(dane_indeksow, 34963, "SCALAR", 5125, len(indeksy))
        siatki.append(
            {"primitives": [{"attributes": atrybuty, "indices": indeks, "material": 0, "mode": 4}]}
        )

    wezly = []
    for k in range(arg.wezly):
        wezly.append(
            {
                "name": "kula-%d" % k,
                "mesh": k if arg.osobne_siatki else 0,
                "translation": [2.5 * k, 0.0, 0.0],
            }
        )

    korzen = {
        "asset": {"version": "2.0", "generator": "generuj-model.py"},
        "scene": 0,
        "scenes": [{"nodes": list(range(arg.wezly))}],
        "nodes": wezly,
        "meshes": siatki,
        "materials": [
            {
                "name": "powierzchnia",
                "pbrMetallicRoughness": {
                    "baseColorTexture": {"index": 0},
                    "metallicFactor": 0.0,
                    "roughnessFactor": 0.8,
                },
            }
        ],
        "textures": [{"source": 0, "sampler": 0}],
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
    }

    if arg.klatki > 0:
        czasy = [k / 30.0 for k in range(arg.klatki)]
        wartosci = []
        for k in range(arg.klatki):
            wartosci.extend((math.sin(k / 6.0), 0.0, 0.0))
        wejscie_animacji = dodaj(
            struct.pack("<%df" % len(czasy), *czasy), None, "SCALAR", 5126, len(czasy),
            ([min(czasy)], [max(czasy)]),
        )
        wyjscie_animacji = dodaj(
            struct.pack("<%df" % len(wartosci), *wartosci), None, "VEC3", 5126, arg.klatki
        )
        korzen["animations"] = [
            {
                "name": "kolysanie",
                "samplers": [
                    {"input": wejscie_animacji, "output": wyjscie_animacji, "interpolation": "LINEAR"}
                ],
                "channels": [{"sampler": 0, "target": {"node": 0, "path": "translation"}}],
            }
        ]

    png = zakoduj_png(arg.tekstura)
    przesuniecie_png = len(bufor)
    bufor.extend(dopelnij(png))
    widoki.append({"buffer": 0, "byteOffset": przesuniecie_png, "byteLength": len(png)})
    korzen["images"] = [{"mimeType": "image/png", "bufferView": len(widoki) - 1}]
    korzen["accessors"] = akcesory
    korzen["bufferViews"] = widoki
    korzen["buffers"] = [{"byteLength": len(bufor)}]

    json_bajty = json.dumps(korzen, separators=(",", ":")).encode()
    json_bajty += b" " * (-len(json_bajty) % 4)
    zawartosc = bytes(bufor)

    calosc = 12 + 8 + len(json_bajty) + 8 + len(zawartosc)
    with open(arg.wyjscie, "wb") as plik:
        plik.write(struct.pack("<4sII", b"glTF", 2, calosc))
        plik.write(struct.pack("<I4s", len(json_bajty), b"JSON") + json_bajty)
        plik.write(struct.pack("<I4s", len(zawartosc), b"BIN\x00") + zawartosc)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gltf-transform` · danaco-id-0017 · plik `scripts/generuj-model.py`
