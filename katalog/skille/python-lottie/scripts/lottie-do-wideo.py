#!/usr/bin/env python-lottie
# skill: python-lottie
# danaco-id: danaco-id-1163
# program: python-lottie
# plik: scripts/lottie-do-wideo.py
"""Lottie → wideo do montażu i social: klatki PNG (cairo, jeden proces) → ffmpeg.

Użycie:
  python-lottie lottie-do-wideo.py ANIM.json KATALOG [--szerokosc 1920] [--tlo "#FFFFFF"|brak]
        [--margines 0.15] [--powtorz 1]
Wynik: KATALOG/<nazwa>.mp4 (H.264 yuv420p, faststart, tło pełne – działa wszędzie),
       KATALOG/<nazwa>-alfa.webm (VP9 z kanałem alfa – nakładka na stronę/Chrome/Firefox),
       KATALOG/<nazwa>-alfa.mov (ProRes 4444 z alfą – montaż: DaVinci, Premiere, Final Cut).
Dlaczego nie `lottie-convert anim.json anim.mp4`: daje kodek MPEG-4 part 2 (mpeg4), którego
przeglądarki nie odtwarzają, i jedną klatkę za dużo (renderuje też klatkę op, która jest poza
animacją). Wymiary H.264 muszą być parzyste – skrypt to pilnuje.
"""
import argparse
import glob
import os
import subprocess

from lottie.exporters.cairo import export_png
from lottie.importers.core import import_lottie

ap = argparse.ArgumentParser()
ap.add_argument("plik")
ap.add_argument("katalog")
ap.add_argument("--szerokosc", type=int, default=1920, help="szerokość wideo w px (animacja + margines)")
ap.add_argument("--tlo", default="#FFFFFF", help="tło MP4 (#HEX) albo 'brak' (tylko wersje z alfą)")
ap.add_argument("--margines", type=float, default=0.15, help="pusty margines wokół, ułamek szerokości")
ap.add_argument("--powtorz", type=int, default=1, help="ile razy powtórzyć (pętle w social)")
a = ap.parse_args()

an = import_lottie(a.plik)
nazwa = os.path.splitext(os.path.basename(a.plik))[0]
kl = os.path.join(a.katalog, nazwa + "-klatki")
os.makedirs(kl, exist_ok=True)
for f in glob.glob(kl + "/*.png"):
    os.remove(f)
wew = round(a.szerokosc * (1 - 2 * a.margines))          # szerokość samej animacji
dpi = 96 * wew / an.width
ip, op = int(an.in_point), int(an.out_point)
for i, k in enumerate(range(ip, op)):                     # op jest wyłączne
    with open(f"{kl}/k_{i:04d}.png", "wb") as fp:
        export_png(an, fp, k, dpi)
W = a.szerokosc + a.szerokosc % 2
h_anim = round(an.height * wew / an.width)
H = h_anim + 2 * round(a.szerokosc * a.margines * an.height / an.width) if a.margines else h_anim
H += H % 2
wej = ["-framerate", str(an.frame_rate), "-stream_loop", str(a.powtorz - 1), "-i", f"{kl}/k_%04d.png"]
pad = f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x00000000"
uruch = lambda *x: subprocess.run(["ffmpeg", "-v", "error", "-y", *x], check=True)
if a.tlo != "brak":
    uruch(*wej, "-f", "lavfi", "-i", f"color=c={a.tlo.replace('#', '0x')}:s={W}x{H}:r={an.frame_rate}",
          "-filter_complex", f"[0]{pad}[a];[1][a]overlay=shortest=1,format=yuv420p",
          "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-movflags", "+faststart",
          f"{a.katalog}/{nazwa}.mp4")
uruch(*wej, "-vf", f"{pad},format=yuva420p", "-c:v", "libvpx-vp9", "-crf", "30", "-b:v", "0",
      "-auto-alt-ref", "0", "-row-mt", "1", "-threads", "8", f"{a.katalog}/{nazwa}-alfa.webm")
uruch(*wej, "-vf", f"{pad},format=yuva444p10le", "-c:v", "prores_ks", "-profile:v", "4444",
      f"{a.katalog}/{nazwa}-alfa.mov")
for f in sorted(glob.glob(f"{a.katalog}/{nazwa}*.*")):
    if os.path.isfile(f):
        print(f"{os.path.basename(f)}: {os.path.getsize(f)} B")
print(f"{op - ip} klatek × {a.powtorz}, {W}×{H}, {an.frame_rate} fps; klatki PNG: {kl}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lottie` · danaco-id-1163 · plik `scripts/lottie-do-wideo.py`
