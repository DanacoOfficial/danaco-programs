#!/usr/bin/env python3
# skill: synfig
# danaco-id: danaco-id-1173
# program: synfig
# plik: scripts/wykres-slupkowy-sif.py
"""wykres-slupkowy-sif.py --dane "Q1:12,Q2:18,Q3:9" --wynik wykres.sif [opcje]

Generuje scenę Synfig z animowanym wykresem słupkowym: słupki rosną kolejno, po wzroście pojawiają się wartości.
Opcje: --tytul TEKST, --kolor RRGGBB (słupki), --tlo RRGGBB, --tekst RRGGBB, --czcionka PLIK.ttf,
--szer 1280, --wys 720, --fps 24, --wzrost 0.9 (s na słupek), --odstep 0.25 (s między słupkami),
--przytrzymanie 1.5 (s po ostatnim słupku), --jednostka TEKST (np. "%").
Kolory podajesz w sRGB (jak w CSS); scena ma gamma 1.0, więc wartości trafiają na ekran bez przeliczeń.
Napisy powstają jako obrazy PNG (ffmpeg, drawtext) w katalogu WYNIK-napisy obok sceny i wchodzą do niej warstwami
import: warstwy tekstowe Synfig 1.5.3 psują napisy, gdy ta sama czcionka występuje w scenie więcej niż raz.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from xml.sax.saxutils import escape

WYSOKOSC_SCENY = 9.0
CZCIONKA_DOMYSLNA = "/danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexMono-Bold.ttf"
SKALA_NAPISOW = 2


def kolor(hex6):
    if not re.fullmatch(r"[0-9a-fA-F]{6}", hex6):
        raise ValueError(f"kolor '{hex6}' ma mieć 6 cyfr szesnastkowych")
    r, g, b = (int(hex6[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return f"<color><r>{r:.4f}</r><g>{g:.4f}</g><b>{b:.4f}</b><a>1.0</a></color>"


def wektor(x, y):
    return f"<vector><x>{x:.4f}</x><y>{y:.4f}</y></vector>"


def wczytaj_dane(tekst):
    dane = []
    for czesc in tekst.split(","):
        etykieta, _, wartosc = czesc.strip().rpartition(":")
        if not etykieta:
            raise ValueError(f"dana '{czesc}' ma mieć postać Etykieta:liczba")
        dane.append((etykieta.strip(), float(wartosc)))
    if not dane or any(w < 0 for _, w in dane) or max(w for _, w in dane) == 0:
        raise ValueError("wartości mają być nieujemne i co najmniej jedna dodatnia")
    return dane


def napis_png(tekst, plik, rozmiar_jedn, kolor_hex, czcionka, ppu, max_szer_jedn):
    """Zapisuje napis jako PNG z alfą; zwraca (szerokość, wysokość) obrazu w jednostkach sceny."""
    px = rozmiar_jedn * ppu
    px = min(px, 0.95 * max_szer_jedn * ppu / (0.62 * max(len(tekst), 1)))
    szer_px, wys_px = int(0.62 * px * len(tekst) + 0.6 * px) , int(1.6 * px)
    s = SKALA_NAPISOW
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as tmp:
        tmp.write(tekst)
    try:
        wynik = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i",
             f"color=c=black@0.0:s={szer_px * s}x{wys_px * s}:d=1,format=rgba", "-vf",
             f"drawtext=fontfile={czcionka}:textfile={tmp.name}:expansion=none:fontsize={px * s:.1f}:fontcolor=0x{kolor_hex}:x=(w-text_w)/2:y=(h-text_h)/2",
             "-frames:v", "1", "-update", "1", plik], capture_output=True, text=True)
    finally:
        os.unlink(tmp.name)
    if wynik.returncode != 0 or not os.path.exists(plik):
        raise ValueError(f"ffmpeg nie utworzył napisu '{tekst}': {wynik.stderr.strip()[:200]}")
    return szer_px / ppu, wys_px / ppu


def warstwa_napisu(opis, katalog_wzgl, nazwa_pliku, szer_j, wys_j, x, y, krycie=""):
    return f"""  <layer type="import" active="true" version="0.2" desc="{escape(opis)}">
{krycie}    <param name="tl">{wektor(x - szer_j / 2, y + wys_j / 2)}</param>
    <param name="br">{wektor(x + szer_j / 2, y - wys_j / 2)}</param>
    <param name="filename"><string>{escape(katalog_wzgl)}/{nazwa_pliku}</string></param>
  </layer>
"""


def zbuduj(a):
    dane = wczytaj_dane(a.dane)
    if not os.path.isfile(a.czcionka):
        raise ValueError(f"brak pliku czcionki {a.czcionka}")
    katalog = os.path.splitext(a.wynik)[0] + "-napisy"
    os.makedirs(katalog, exist_ok=True)
    wzgledny = os.path.basename(katalog)
    ppu = a.wys / WYSOKOSC_SCENY
    hex_tekstu = a.tekst.lower()
    polowa_x = WYSOKOSC_SCENY * a.szer / a.wys / 2
    podstawa, wysokosc_max = -2.9, 4.8
    miejsce = (polowa_x * 2 * 0.84) / len(dane)
    start_x = -polowa_x * 0.84
    najwieksza = max(w for _, w in dane)
    koniec = a.odstep * (len(dane) - 1) + a.wzrost + a.przytrzymanie
    kolor_slupka, kolor_tekstu = kolor(a.kolor), kolor(a.tekst)
    napisy_kolor_hex = hex_tekstu
    xml = [f"""<?xml version="1.0" encoding="UTF-8"?>
<canvas version="1.4" width="{a.szer}" height="{a.wys}" xres="2834.645669" yres="2834.645669" gamma-r="1.0" gamma-g="1.0" gamma-b="1.0" view-box="{-polowa_x:.4f} {WYSOKOSC_SCENY / 2} {polowa_x:.4f} {-WYSOKOSC_SCENY / 2}" antialias="1" fps="{a.fps}" begin-time="0s" end-time="{koniec:.3f}s" bgcolor="0.5 0.5 0.5 1.0">
  <name>Wykres słupkowy</name>
  <layer type="solid_color" active="true" version="0.1" desc="Tło">
    <param name="color">{kolor(a.tlo)}</param>
  </layer>
"""]
    if a.tytul:
        sz, wy = napis_png(a.tytul, os.path.join(katalog, "tytul.png"), 0.8, hex_tekstu, a.czcionka, ppu, polowa_x * 2)
        xml.append(warstwa_napisu("Tytuł", wzgledny, "tytul.png", sz, wy, 0, 3.6))
    xml.append(f"""  <layer type="rectangle" active="true" version="0.2" desc="Linia podstawy">
    <param name="color">{kolor_tekstu}</param>
    <param name="point1">{wektor(-polowa_x * 0.9, podstawa - 0.03)}</param>
    <param name="point2">{wektor(polowa_x * 0.9, podstawa + 0.03)}</param>
  </layer>
""")
    for i, (etykieta, wartosc) in enumerate(dane):
        srodek = start_x + miejsce * (i + 0.5)
        pol = miejsce * 0.3
        gora = podstawa + wysokosc_max * wartosc / najwieksza
        t0, t1 = a.odstep * i, a.odstep * i + a.wzrost
        xml.append(f"""  <layer type="rectangle" active="true" version="0.2" desc="Słupek {escape(etykieta)}">
    <param name="color">{kolor_slupka}</param>
    <param name="point1">{wektor(srodek - pol, podstawa)}</param>
    <param name="point2">
      <animated type="vector">
        <waypoint time="{t0:.3f}s" before="halt" after="halt">{wektor(srodek + pol, podstawa)}</waypoint>
        <waypoint time="{t1:.3f}s" before="halt" after="halt">{wektor(srodek + pol, gora)}</waypoint>
      </animated>
    </param>
  </layer>
""")
        sz, wy = napis_png(etykieta, os.path.join(katalog, f"etykieta{i}.png"), 0.5, hex_tekstu, a.czcionka, ppu, miejsce)
        xml.append(warstwa_napisu(f"Etykieta {etykieta}", wzgledny, f"etykieta{i}.png", sz, wy, srodek, podstawa - 0.6))
        krycie = f"""    <param name="amount">
      <animated type="real">
        <waypoint time="{t1 - 0.2:.3f}s" before="halt" after="halt"><real value="0.0"/></waypoint>
        <waypoint time="{t1 + 0.15:.3f}s" before="halt" after="halt"><real value="1.0"/></waypoint>
      </animated>
    </param>
"""
        sz, wy = napis_png(f"{wartosc:g}{a.jednostka}", os.path.join(katalog, f"wartosc{i}.png"), 0.55, hex_tekstu, a.czcionka, ppu, miejsce)
        xml.append(warstwa_napisu(f"Wartość {etykieta}", wzgledny, f"wartosc{i}.png", sz, wy, srodek, gora + 0.55, krycie))
    xml.append("</canvas>\n")
    return "".join(xml), koniec


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dane", required=True)
    p.add_argument("--wynik", required=True)
    p.add_argument("--tytul", default="")
    p.add_argument("--kolor", default="d8452b")
    p.add_argument("--tlo", default="faf5e1")
    p.add_argument("--tekst", default="1a1a1a")
    p.add_argument("--czcionka", default=CZCIONKA_DOMYSLNA)
    p.add_argument("--szer", type=int, default=1280)
    p.add_argument("--wys", type=int, default=720)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--wzrost", type=float, default=0.9)
    p.add_argument("--odstep", type=float, default=0.25)
    p.add_argument("--przytrzymanie", type=float, default=1.5)
    p.add_argument("--jednostka", default="")
    a = p.parse_args()
    try:
        tresc, koniec = zbuduj(a)
    except ValueError as blad:
        sys.exit(f"błąd: {blad}")
    with open(a.wynik, "w", encoding="utf-8") as plik:
        plik.write(tresc)
    print(f"scena {a.wynik}: {a.szer}x{a.wys}, {a.fps} kl./s, czas {koniec:.2f} s")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `synfig` · danaco-id-1173 · plik `scripts/wykres-slupkowy-sif.py`
