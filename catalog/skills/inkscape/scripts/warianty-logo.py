#!/usr/bin/env python3
# skill: inkscape · danaco-id: danaco-id-0572 · program: inkscape · plik: scripts/warianty-logo.py
"""Warianty kolorystyczne logo z jednego SVG (w krzywych) + kontrola kontrastu + plansza podglądu.

Użycie:
  warianty-logo.py LOGO.svg KATALOG [--jasne "#F4F1EA"] [--ciemne "#1E2A23"] [--akcent "#2E7D4F"]
                   [--detal "#FFFFFF"]
  --detal – barwy detali WEWNĄTRZ znaku (żyłka, prześwit): w wariantach jednobarwnych przyjmują
            barwę tła (inaczej znikną, zlewając się ze znakiem) i nie są oceniane kontrastem do tła.

Tworzy: logo-pozytyw.svg (oryginał), logo-negatyw.svg (barwy ciemne → jasne na ciemne tło),
logo-mono-czarne.svg, logo-mono-biale.svg, logo-akcent.svg (jedna barwa marki) i plansza.png
(każdy wariant na tle, na którym ma działać). Wypisuje kontrast WCAG każdej barwy wobec tła;
< 3:1 dla elementu graficznego (WCAG 1.4.11) = wariant nie nadaje się na to tło.
Gradienty są zastępowane barwą średnią ich przystanków (w mono – barwą mono).
"""
import argparse
import os
import re
import subprocess
import tempfile


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminancja(h):
    def kan(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (kan(c) for c in hex_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def kontrast(a, b):
    la, lb = sorted((luminancja(a), luminancja(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def srednia(kolory):
    rgb = [hex_rgb(k) for k in kolory]
    return "#%02X%02X%02X" % tuple(round(sum(c[i] for c in rgb) / len(rgb)) for i in range(3))


KOLOR = r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b"


def splaszcz_gradienty(svg):
    """url(#id) gradientu → barwa średnia przystanków; zwraca (svg, mapa id→barwa)."""
    mapa = {}
    for m in re.finditer(r'<(linear|radial)Gradient[^>]*id="([^"]+)"(.*?)</\1Gradient>', svg, re.S):
        stopy = re.findall(r'stop-color[=:]"?\s*(' + KOLOR + ')', m.group(3))
        if stopy:
            mapa[m.group(2)] = srednia(stopy)
    for gid, kol in mapa.items():
        svg = svg.replace(f"url(#{gid})", kol)
    return svg, mapa


def zamien_kolory(svg, funkcja):
    """Podmienia barwy w fill/stroke/stop-color (atrybuty i style), poza obszarem <defs>."""
    def podmien(m):
        return m.group(1) + funkcja(m.group(2).upper())
    return re.sub(r'((?:fill|stroke|stop-color)\s*[=:]\s*"?\s*)(' + KOLOR + ')', podmien, svg)


def kolory_w(svg):
    bez_defs = re.sub(r"<defs>.*?</defs>", "", svg, flags=re.S)
    return sorted({k.upper() for k in re.findall(r'(?:fill|stroke)\s*[=:]\s*"?\s*(' + KOLOR + ')', bez_defs)})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("katalog")
    ap.add_argument("--jasne", default="#FFFFFF", help="tło jasne / barwa negatywu")
    ap.add_argument("--ciemne", default="#111111", help="tło ciemne / barwa mono-czarnej")
    ap.add_argument("--akcent", default=None, help="barwa wariantu jednobarwnego marki")
    ap.add_argument("--detal", default="", help="barwy detali wewnętrznych, po przecinku")
    a = ap.parse_args()
    os.makedirs(a.katalog, exist_ok=True)
    zrodlo = open(a.svg, encoding="utf-8").read()
    if "<text" in zrodlo:
        print("UWAGA: SVG zawiera <text> – najpierw zamień tekst na krzywe (zestaw-logo.sh / -T).")
    plaskie, grad = splaszcz_gradienty(zrodlo)
    kolory = kolory_w(plaskie)
    # Negatyw: barwy ciemne (luminancja < 0,18) → barwa jasna; jasne i średnie zostają.
    detal = {k.strip().upper() for k in a.detal.split(",") if k.strip()}
    negatyw = zamien_kolory(plaskie, lambda k: k if k in detal else (a.jasne if luminancja(k) < 0.18 else k))

    def mono(barwa, tlo):
        return zamien_kolory(plaskie, lambda k: tlo if k in detal else barwa)
    warianty = {
        "pozytyw": (zrodlo, a.jasne),
        "negatyw": (negatyw, a.ciemne),
        "mono-czarne": (mono(a.ciemne, a.jasne), a.jasne),
        "mono-biale": (mono(a.jasne, a.ciemne), a.ciemne),
    }
    if a.akcent:
        warianty["akcent"] = (mono(a.akcent, a.jasne), a.jasne)
    print(f"barwy w logo: {', '.join(kolory)}; gradienty spłaszczone: {grad or 'brak'}")
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    kafle = []
    for nazwa, (svg, tlo) in warianty.items():
        sciezka = os.path.join(a.katalog, f"logo-{nazwa}.svg")
        open(sciezka, "w", encoding="utf-8").write(svg)
        uzyte = [k for k in kolory_w(splaszcz_gradienty(svg)[0]) if k not in detal and k != tlo.upper()]
        ocena = [(k, kontrast(k, tlo)) for k in uzyte]
        najsl = min(ocena, key=lambda x: x[1])
        stan = "OK " if najsl[1] >= 3 else "SŁABO"
        print(f"{stan} {nazwa:12s} tło {tlo}: " + ", ".join(f"{k} {c:.1f}:1" for k, c in ocena))
        png = os.path.join(tmp, nazwa + ".png")
        subprocess.run(["resvg", "-w", "520", "--background", tlo, sciezka, png],
                       check=True, stderr=subprocess.DEVNULL)
        kafel = os.path.join(tmp, nazwa + "-k.png")
        subprocess.run(["magick", png, "-bordercolor", tlo, "-border", "40",
                        "-gravity", "south", "-background", "#DDDDDD", "-splice", "0x28",
                        "-font", "DejaVu-Sans", "-pointsize", "18", "-fill", "#222222",
                        "-annotate", "+0+4", f"{nazwa}  (min. kontrast {najsl[1]:.1f}:1)", kafel], check=True)
        kafle.append(kafel)
    subprocess.run(["magick", *kafle, "-append", "-resize", "600x", "-strip",
                    os.path.join(a.katalog, "plansza.png")], check=True)
    print(f"plansza: {os.path.join(a.katalog, 'plansza.png')}")
    subprocess.run(["rm", "-r", tmp], stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
