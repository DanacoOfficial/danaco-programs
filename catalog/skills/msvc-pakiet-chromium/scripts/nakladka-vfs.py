#!/usr/bin/env python3
# skill: msvc-pakiet-chromium
# danaco-id: danaco-id-0789
# program: msvc-pakiet-chromium
# plik: scripts/nakladka-vfs.py
"""Nakładka VFS clang i lld bez rozróżniania wielkości liter dla nagłówków i bibliotek MSVC oraz Windows SDK.

Użycie: nakladka-vfs.py WYJŚCIE.yaml [--arch x64|x86|arm64]
Kompilator dostaje -vfsoverlay WYJŚCIE.yaml, linker /vfsoverlay:WYJŚCIE.yaml.
"""
import argparse
import json
import os

SV = "10.0.28000.0"
SDK = "/danaco-nexus/danaco-programs/code/msvc/rozpakowane/sdk-10.0.28000.2270/Program Files/Windows Kits/10"
MSVC = "/danaco-nexus/danaco-programs/code/msvc/rozpakowane/vs18/VC/Tools/MSVC/14.51.36231"


def drzewo(katalog):
    wpisy = []
    for nazwa in sorted(os.listdir(katalog)):
        sciezka = os.path.join(katalog, nazwa)
        if os.path.isdir(sciezka):
            wpisy.append({"name": nazwa, "type": "directory", "contents": drzewo(sciezka)})
        else:
            wpisy.append({"name": nazwa, "type": "file", "external-contents": sciezka})
    return wpisy


def main() -> None:
    parser = argparse.ArgumentParser(description="Nakładka VFS dla MSVC i Windows SDK.")
    parser.add_argument("wyjscie")
    parser.add_argument("--arch", default="x64", choices=["x64", "x86", "arm64"])
    arg = parser.parse_args()
    katalogi = [f"{SDK}/Include/{SV}/{k}" for k in ("ucrt", "um", "shared", "winrt")]
    katalogi += [f"{SDK}/Lib/{SV}/{k}/{arg.arch}" for k in ("ucrt", "um")]
    katalogi += [f"{MSVC}/include", f"{MSVC}/lib/{arg.arch}"]
    korzenie = [{"name": k, "type": "directory", "contents": drzewo(k)} for k in katalogi]
    with open(arg.wyjscie, "w", encoding="utf-8") as plik:
        json.dump({"version": 0, "case-sensitive": "false", "roots": korzenie}, plik)
    print(f"{arg.wyjscie}: {os.path.getsize(arg.wyjscie) // 1024} kB, architektura {arg.arch}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `msvc-pakiet-chromium` · danaco-id-0789 · plik `scripts/nakladka-vfs.py`
