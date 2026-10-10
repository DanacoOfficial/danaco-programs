#!/usr/bin/env python3
# skill: gyroflow
# danaco-id: danaco-id-1138
# program: gyroflow
# plik: scripts/kolysanie-testowe.py
"""Klip z kołysaniem kamery (obrót sinusoidalny) i zgodny plik telemetrii GCSV do prób Gyroflow.

Użycie: kolysanie-testowe.py PREFIKS [--czas S] [--stopnie A] [--hz F] [--szer W] [--wys H]
Tworzy PREFIKS.mp4 (testsrc2 obrócony o A*sin(2*pi*F*t) stopni) i PREFIKS.gcsv
(żyroskop gz = pochodna kąta w rad/s, 200 próbek/s, akcelerometr 1 g w osi Y).
"""
import argparse
import math
import subprocess

CZESTOTLIWOSC_IMU = 200


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("prefiks")
    p.add_argument("--czas", type=float, default=3.0)
    p.add_argument("--stopnie", type=float, default=2.9)
    p.add_argument("--hz", type=float, default=2.0)
    p.add_argument("--szer", type=int, default=640)
    p.add_argument("--wys", type=int, default=360)
    a = p.parse_args()

    amp = math.radians(a.stopnie)
    w = 2 * math.pi * a.hz
    filtr = f"rotate={amp:.6f}*sin({w:.6f}*t):fillcolor=black"
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi",
         "-i", f"testsrc2=s={a.szer}x{a.wys}:r=30:d={a.czas}", "-vf", filtr,
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", f"{a.prefiks}.mp4"],
        check=True,
    )
    wiersze = ["GYROFLOW IMU LOG", "version,1.3", "id,kolysanie-testowe", "orientation,XYZ",
               "tscale,0.001", "gscale,1.0", "ascale,1.0", "t,gx,gy,gz,ax,ay,az"]
    for n in range(int(a.czas * CZESTOTLIWOSC_IMU) + 1):
        t = n / CZESTOTLIWOSC_IMU
        gz = amp * w * math.cos(w * t)
        wiersze.append(f"{t * 1000:.1f},0,0,{gz:.6f},0,1,0")
    with open(f"{a.prefiks}.gcsv", "w", encoding="utf-8") as f:
        f.write("\n".join(wiersze) + "\n")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gyroflow` · danaco-id-1138 · plik `scripts/kolysanie-testowe.py`
