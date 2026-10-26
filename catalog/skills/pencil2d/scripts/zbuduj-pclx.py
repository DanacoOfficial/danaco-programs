#!/usr/bin/env python3
# skill: pencil2d
# danaco-id: danaco-id-1151
# program: pencil2d
# plik: scripts/zbuduj-pclx.py
"""zbuduj-pclx.py KATALOG_KLATEK WYNIK.pclx [--fps 12] [--widok SZERxWYS] [--kamera SPEC] [--nazwa-warstwy NAZWA]

Składa projekt Pencil2D z klatek PNG. Plik o nazwie liczbowej (0001.png, 0007.png) jest klatką kluczową
o tym numerze i trwa do następnej klatki kluczowej; pliki o innych nazwach dostają kolejne numery wg alfabetu.
Wszystkie obrazy muszą mieć ten sam rozmiar. Domyślnie kamera widzi cały obraz; --widok 480x270 ustawia
mniejszy kadr kamery, dzięki czemu przy ruchu kamery nie odsłania się puste pole poza obrazem
(obrazy mają być większe od kadru o zapas na ruch). DX > 0 przesuwa obraz w prawo, DY > 0 w dół.

SPEC kamery: lista klatek kluczowych kamery oddzielona przecinkami, każda KLATKA:SKALA[:DX[:DY[:OBRÓT]]],
np. 1:1,24:1.6:40:0 (najazd z przesunięciem). Kamera interpoluje płynnie między kluczami.
Kod 0: projekt zapisany; 1: błędne dane wejściowe.
"""
import argparse
import glob
import os
import re
import struct
import sys
import zipfile
from xml.sax.saxutils import quoteattr


def rozmiar_png(sciezka):
    with open(sciezka, "rb") as plik:
        naglowek = plik.read(24)
    if naglowek[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{sciezka} nie jest plikiem PNG")
    return struct.unpack(">II", naglowek[16:24])


def wczytaj_klatki(katalog):
    pliki = sorted(glob.glob(os.path.join(katalog, "*.png")))
    if not pliki:
        raise ValueError(f"brak plików PNG w {katalog}")
    liczbowe = [bool(re.fullmatch(r"\d+", os.path.splitext(os.path.basename(p))[0])) for p in pliki]
    klatki, nastepna = [], 1
    for sciezka, ma_numer in zip(pliki, liczbowe):
        numer = int(os.path.splitext(os.path.basename(sciezka))[0]) if all(liczbowe) else nastepna
        if numer < 1:
            raise ValueError("numery klatek zaczynają się od 1")
        klatki.append((numer, sciezka))
        nastepna = numer + 1
    if len({n for n, _ in klatki}) != len(klatki):
        raise ValueError("powtórzony numer klatki")
    return klatki


def klucze_kamery(spec):
    wynik = []
    for czesc in spec.split(","):
        pola = czesc.split(":")
        if not 2 <= len(pola) <= 5:
            raise ValueError(f"zła specyfikacja kamery: {czesc}")
        klatka, skala = int(pola[0]), float(pola[1])
        dx, dy, obrot = (float(p) for p in (pola[2:] + ["0", "0", "0"][len(pola) - 2:])[:3])
        wynik.append((klatka, skala, dx, dy, obrot))
    return wynik


def zbuduj(katalog, wynik, fps, kamera, nazwa_warstwy, widok):
    klatki = wczytaj_klatki(katalog)
    rozmiary = {rozmiar_png(p) for _, p in klatki}
    if len(rozmiary) != 1:
        raise ValueError(f"obrazy mają różne rozmiary: {sorted(rozmiary)}")
    szer, wys = rozmiary.pop()
    widok_szer, widok_wys = widok or (szer, wys)
    ostatnia = max(max(n for n, _ in klatki), max((k[0] for k in kamera), default=0))
    xml = ['<!DOCTYPE PencilDocument>', '<document>', ' <object>',
           f'  <layer name={quoteattr(nazwa_warstwy)} id="1" visibility="1" type="1">']
    for numer, _ in klatki:
        xml.append(f'   <image frame="{numer}" src="001.{numer:03d}.png" topLeftX="{-(szer // 2)}" topLeftY="{-(wys // 2)}"/>')
    xml += ['  </layer>', f'  <layer name="Camera Layer" id="2" visibility="1" type="5" width="{widok_szer}" height="{widok_wys}">']
    for klatka, skala, dx, dy, obrot in kamera or [(1, 1.0, 0.0, 0.0, 0.0)]:
        xml.append(f'   <camera frame="{klatka}" r="{obrot:g}" s="{skala:g}" dx="{dx:g}" dy="{dy:g}"/>')
    xml += ['  </layer>', ' </object>', ' <editor>', '  <currentLayer value="1"/>', '  <currentFrame value="1"/>',
            '  <currentView m11="1" m12="0" m21="0" m22="1" dx="0" dy="0"/>', f'  <currentFps value="{fps}"/>',
            '  <isLoop value="false"/>', '  <isRangedPlayback value="false"/>', '  <markInFrame value="0"/>',
            f'  <markOutFrame value="{ostatnia}"/>', ' </editor>', '</document>']
    with zipfile.ZipFile(wynik, "w", zipfile.ZIP_DEFLATED) as zip_:
        zip_.writestr("mimetype", "application/x-pencil2d-pclx")
        zip_.writestr("main.xml", "\n".join(xml))
        for numer, sciezka in klatki:
            zip_.write(sciezka, f"data/001.{numer:03d}.png")
    return len(klatki), ostatnia, widok_szer, widok_wys


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("katalog")
    parser.add_argument("wynik")
    parser.add_argument("--fps", type=int, default=12)
    parser.add_argument("--widok", default="")
    parser.add_argument("--kamera", default="")
    parser.add_argument("--nazwa-warstwy", default="Bitmap Layer")
    argumenty = parser.parse_args()
    try:
        kamera = klucze_kamery(argumenty.kamera) if argumenty.kamera else []
        dopasowanie = re.fullmatch(r"(\d+)x(\d+)", argumenty.widok) if argumenty.widok else None
        if argumenty.widok and not dopasowanie:
            raise ValueError("--widok ma postać SZERxWYS, np. 480x270")
        widok = (int(dopasowanie.group(1)), int(dopasowanie.group(2))) if dopasowanie else None
        liczba, ostatnia, szer, wys = zbuduj(argumenty.katalog, argumenty.wynik, argumenty.fps, kamera,
                                            argumenty.nazwa_warstwy, widok)
    except (ValueError, OSError) as blad:
        sys.exit(f"błąd: {blad}")
    print(f"projekt {argumenty.wynik}: {liczba} klatek kluczowych, długość {ostatnia} klatek, {szer}x{wys}, {argumenty.fps} kl./s")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pencil2d` · danaco-id-1151 · plik `scripts/zbuduj-pclx.py`
