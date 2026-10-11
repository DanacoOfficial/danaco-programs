#!/usr/bin/env python3
# skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: scripts/kontrola-kodu-ui.py
"""Kontrola kodu interfejsu aplikacji Expo: wady, które model zostawia najczęściej.

Użycie: python3 -I kontrola-kodu-ui.py <katalog projektu>
Wyjście: TSV plik<TAB>reguła<TAB>wiersz<TAB>fragment, na końcu "uwag: N"; kod 1, gdy N > 0.
Pomija src/motyw/ (tam kolory i rozmiary mają prawo być literałami) oraz __tests__.
"""
import re
import sys
from pathlib import Path

HEX = re.compile(r"['\"]#[0-9a-fA-F]{3,8}['\"]")
POCZATEK_JSX = re.compile(r"<(Pressable|TouchableOpacity|TouchableHighlight|TextInput|Image)\b")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
ROZMIAR = re.compile(r"\b(fontSize|lineHeight)\s*:\s*\d+")
ODSTEP = re.compile(r"\b(padding\w*|margin\w*|gap)\s*:\s*(\d+)")
SIATKA = {0, 1, 2, 4, 8, 12, 16, 24, 32, 48, 64}
ZASTEPCZY = re.compile(r"lorem ipsum|tekst tutaj|przykładowy tytuł|todo|fixme", re.I)
DEBUG = re.compile(r"\bconsole\.(log|debug)\b")
MALY_CEL = re.compile(r"\b(width|height|minHeight|minWidth)\s*:\s*(\d+)")


def blok_znacznika(linie, i):
    """Tekst otwierającego znacznika JSX od wiersza i do pierwszego '>' kończącego atrybuty."""
    tekst = ""
    for j in range(i, min(i + 25, len(linie))):
        tekst += linie[j] + "\n"
        if re.search(r"^\s*/?>|>\s*$", linie[j]) and j > i or linie[j].rstrip().endswith(("/>", ">")):
            break
    return tekst


def kontroluj(plik, korzen):
    wady = []
    linie = plik.read_text(encoding="utf-8").splitlines()
    for i, l in enumerate(linie):
        n = i + 1
        if l.lstrip().startswith("//"):
            continue
        if HEX.search(l):
            wady.append((n, "kolor-poza-tokenami", l.strip()))
        if ROZMIAR.search(l):
            wady.append((n, "rozmiar-pisma-wprost", l.strip()))
        for m in ODSTEP.finditer(l):
            if int(m.group(2)) not in SIATKA:
                wady.append((n, "odstep-nie-z-siatki", l.strip()))
        if EMOJI.search(l):
            wady.append((n, "emoji-w-interfejsie", l.strip()))
        if ZASTEPCZY.search(l):
            wady.append((n, "tekst-zastepczy", l.strip()))
        if DEBUG.search(l):
            wady.append((n, "console-log", l.strip()))
        for m in MALY_CEL.finditer(l):
            if int(m.group(2)) < 44 and "Icon" not in l and "hairline" not in l and m.group(1) in ("minHeight", "minWidth"):
                wady.append((n, "cel-dotyku-ponizej-44", l.strip()))
        m = POCZATEK_JSX.search(l)
        if m:
            znacznik = blok_znacznika(linie, i)
            nazwa = m.group(1)
            if nazwa == "Image" and "alt=" not in znacznik and "accessibilityLabel" not in znacznik:
                wady.append((n, "obraz-bez-opisu", l.strip()))
            elif nazwa in ("Pressable", "TouchableOpacity", "TouchableHighlight") and "accessibilityRole" not in znacznik and "role=" not in znacznik:
                wady.append((n, "dotyk-bez-roli", l.strip()))
            elif nazwa == "TextInput" and "accessibilityLabel" not in znacznik and "aria-label" not in znacznik:
                wady.append((n, "pole-bez-etykiety", l.strip()))
    return [(str(plik.relative_to(korzen)), r, str(n), f) for n, r, f in wady]


def main():
    if len(sys.argv) != 2:
        print("użycie: kontrola-kodu-ui.py <katalog projektu>", file=sys.stderr)
        return 2
    korzen = Path(sys.argv[1]).resolve()
    wszystkie = []
    for plik in sorted(korzen.rglob("*.tsx")):
        rel = plik.relative_to(korzen).parts
        if {"node_modules", "dist", "android", "ios", "__tests__"} & set(rel) or "motyw" in rel:
            continue
        wszystkie += kontroluj(plik, korzen)
    for w in wszystkie:
        print("\t".join(w))
    print(f"uwag: {len(wszystkie)}")
    return 1 if wszystkie else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `expo-nowy` · danaco-id-1250 · plik `scripts/kontrola-kodu-ui.py`
