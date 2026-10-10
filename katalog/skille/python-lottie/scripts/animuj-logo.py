#!/usr/bin/env python-lottie
# skill: python-lottie
# danaco-id: danaco-id-1163
# program: python-lottie
# plik: scripts/animuj-logo.py
"""Animacja logo SVG (w krzywych) jako Lottie – gotowe style ruchu z wyhamowaniem i kolejnością.

Użycie (interpreter python-lottie):
  python-lottie animuj-logo.py LOGO.svg WYJ.json --styl wejscie|rysowanie|puls|kolysanie
        [--grupy sygnet,logotyp] [--czas 1.6] [--fps 60] [--opoznienie 0.15] [--kreska "#1E2A23"]

Grupy = id elementów <g> z SVG (import zachowuje je jako nazwy grup Lottie). Bez --grupy: grupy
najwyższego poziomu w kolejności z pliku. Style:
  wejscie   – każda grupa: skala 60% → 104% → 100% (przestrzelenie) + krycie 0 → 100, kolejne grupy
              z opóźnieniem (stagger); koniec: logo stoi ≥ 35% czasu (czas na odczytanie).
  rysowanie – kontur rysuje się (Trim Path 0 → 100%), potem wypełnienie pojawia się, kontur znika;
              klasyczny „logo reveal”.
  puls      – pętla: delikatne „oddychanie” sygnetu 100 → 106 → 100% (loader, oczekiwanie).
  kolysanie – pętla: ±6° obrotu pierwszej grupy wokół jej środka (np. liść na wietrze).
Wynik: JSON Lottie (optymalizowany) + wypisane metadane. Podgląd: lottie-convert do GIF albo PNG z --frame.
"""
import argparse
import sys

from lottie import objects
from lottie.objects import easing
from lottie.parsers.svg.importer import parse_svg_file
from lottie.exporters.core import export_lottie
from lottie.nvector import NVector


def ease_out():
    return easing.EaseOut(0.6)


def ease_in_out():
    return easing.Sigmoid(0.6)


def grupy_najwyzsze(an):
    wynik = []
    for warstwa in an.layers:
        for s in getattr(warstwa, "shapes", []) or []:
            if isinstance(s, objects.Group):
                wynik.append(s)
    # Lottie trzyma kształty w odwrotnej kolejności malowania niż SVG – odwracamy, by kolejność
    # animacji była taka jak w pliku SVG (pierwszy <g> = pierwszy w ruchu)
    return wynik[::-1]


def znajdz(an, nazwa):
    stos = list(an.layers)
    while stos:
        o = stos.pop()
        for s in getattr(o, "shapes", []) or []:
            if isinstance(s, objects.Group):
                if s.name == nazwa:
                    return s
                stos.append(s)
    return None


def zakotwicz_w_srodku(g, t=0):
    """Środek obwiedni grupy jako punkt zaczepienia – skala i obrót wokół środka, nie rogu.
    bounding_box zwraca współrzędne RODZICA (po transformacji grupy), a anchor jest w układzie
    lokalnym: anchor = środek − dotychczasowa pozycja, pozycja = środek (import SVG często ustawia
    pozycję ≠ 0, np. przesunięcie z --export-area-drawing; zgubienie jej przesuwa grupę)."""
    bb = g.bounding_box(t)
    c = NVector((bb.x1 + bb.x2) / 2, (bb.y1 + bb.y2) / 2)
    stara = NVector(*g.transform.position.value) - NVector(*g.transform.anchor_point.value)
    g.transform.anchor_point.value = c - stara
    g.transform.position.value = c
    return c, stara


def main():
    p = argparse.ArgumentParser()
    p.add_argument("svg")
    p.add_argument("wyj")
    p.add_argument("--styl", choices=["wejscie", "rysowanie", "puls", "kolysanie"], default="wejscie")
    p.add_argument("--grupy", default="")
    p.add_argument("--czas", type=float, default=None, help="sekundy (domyślnie: wejscie 1.6, rysowanie 2.4, pętle 2.0)")
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--opoznienie", type=float, default=0.15, help="stagger między grupami, s")
    p.add_argument("--kreska", default=None, help="barwa konturu w stylu rysowanie (domyślnie barwa wypełnienia)")
    a = p.parse_args()

    an = parse_svg_file(a.svg)
    czas = a.czas or {"wejscie": 1.6, "rysowanie": 2.4}.get(a.styl, 2.0)
    an.frame_rate = a.fps
    an.in_point = 0
    an.out_point = round(czas * a.fps)
    for w in an.layers:
        w.in_point, w.out_point = 0, an.out_point
    N = an.out_point
    grupy = [znajdz(an, n) for n in a.grupy.split(",") if n] if a.grupy else grupy_najwyzsze(an)
    if not grupy or any(g is None for g in grupy):
        sys.exit(f"Nie znaleziono grup {a.grupy!r}; dostępne: {[g.name for g in grupy_najwyzsze(an)]}")
    d = round(a.opoznienie * a.fps)

    if a.styl == "wejscie":
        trwanie = round(0.55 * a.fps)          # 0,55 s na element – szybko, ale czytelnie
        for i, g in enumerate(grupy):
            zakotwicz_w_srodku(g)
            t0 = i * d
            g.transform.scale.add_keyframe(0, NVector(60, 60), ease_out())
            g.transform.scale.add_keyframe(t0, NVector(60, 60), ease_out())
            g.transform.scale.add_keyframe(t0 + round(trwanie * 0.7), NVector(104, 104), ease_in_out())
            g.transform.scale.add_keyframe(t0 + trwanie, NVector(100, 100))
            g.transform.opacity.add_keyframe(0, 0, ease_out())
            g.transform.opacity.add_keyframe(t0, 0, ease_out())
            g.transform.opacity.add_keyframe(t0 + round(trwanie * 0.5), 100)
        koniec = (len(grupy) - 1) * d + trwanie
        if koniec > 0.65 * N:
            print(f"UWAGA: animacja kończy się w {koniec}/{N} kl. – mniej niż 35% czasu na odczytanie; wydłuż --czas")
    elif a.styl == "rysowanie":
        rys = round(0.55 * N)
        for i, g in enumerate(grupy):
            # wypełnienia płaskie i gradientowe oraz istniejące obrysy (np. żyłka) – pojawiają się po rysowaniu
            wyp = list(g.find_all((objects.Fill, objects.GradientFill, objects.Stroke)))
            plaskie = [f for f in wyp if isinstance(f, objects.Fill)]
            barwa = (NVector(*[int(a.kreska.lstrip("#")[k:k + 2], 16) / 255 for k in (0, 2, 4)])
                     if a.kreska else (plaskie[0].color.value if plaskie else NVector(0, 0, 0)))
            bb = g.bounding_box(0)
            grubosc = max(0.8, 0.02 * min(bb.width, bb.height))   # cienko: kontur ma prowadzić oko, nie pogrubiać liter
            t0 = i * d
            # Trim działa w praktyce tylko na ścieżki w TEJ SAMEJ grupie (sprawdzone: python-lottie
            # i lottie-web przycinały tylko ostatnią podgrupę, reszta rysowała się od razu w całości),
            # dlatego Trim + Stroke trafiają do każdej podgrupy, która bezpośrednio zawiera ścieżki.
            liscie = [x for x in [g, *g.find_all(objects.Group)]
                      if any(isinstance(k, (objects.Path, objects.Rect, objects.Ellipse, objects.Star))
                             for k in x.shapes)]
            for lg in liscie:
                obrys = objects.Stroke(barwa, grubosc)
                obrys.line_cap = objects.LineCap.Butt   # okrągłe zakończenie rysuje kropkę przy długości 0
                trim = objects.Trim()
                trim.end.add_keyframe(t0, 0, ease_in_out())
                trim.end.add_keyframe(t0 + rys, 100)
                obrys.opacity.add_keyframe(t0 + rys, 100, ease_out())
                obrys.opacity.add_keyframe(t0 + rys + round(0.25 * a.fps), 0)
                lg.add_shape(trim)
                lg.add_shape(obrys)
            for f in wyp:
                f.opacity.add_keyframe(0, 0)
                f.opacity.add_keyframe(t0 + round(rys * 0.75), 0, ease_out())
                f.opacity.add_keyframe(t0 + rys + round(0.2 * a.fps), 100)
    elif a.styl == "puls":
        g = grupy[0]
        zakotwicz_w_srodku(g)
        for t, v in ((0, 100), (N // 2, 106), (N, 100)):
            g.transform.scale.add_keyframe(t, NVector(v, v), ease_in_out())
    elif a.styl == "kolysanie":
        g = grupy[0]
        c, stara = zakotwicz_w_srodku(g)
        bb = g.bounding_box(0)
        # oś obrotu u dołu grupy (trzonek liścia, podstawa znaku) – naturalniejsze niż środek
        g.transform.anchor_point.value = NVector(c.x, bb.y2) - stara
        g.transform.position.value = NVector(c.x, bb.y2)
        for t, v in ((0, 0), (N // 4, 6), (3 * N // 4, -6), (N, 0)):
            g.transform.rotation.add_keyframe(t, v, ease_in_out())

    export_lottie(an, a.wyj)
    import os
    print(f"{a.wyj}: {os.path.getsize(a.wyj)} B, {an.width}x{an.height}, {N} kl. @ {a.fps} fps "
          f"({N / a.fps:.2f} s), grupy: {[g.name for g in grupy]}")


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lottie` · danaco-id-1163 · plik `scripts/animuj-logo.py`
