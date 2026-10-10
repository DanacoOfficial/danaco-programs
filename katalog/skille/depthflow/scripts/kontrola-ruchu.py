# skill: depthflow
# danaco-id: danaco-id-1128
# program: depthflow
# plik: scripts/kontrola-ruchu.py
"""kontrola-ruchu.py FILM.mp4 [--petla] — mierzy ruch i szew pętli w filmie z paralaksy.

Ruch to największa średnia różnica jasności klatki od klatki pierwszej (skala 0-255), krok to mediana
różnicy między sąsiednimi klatkami, szew to różnica klatki ostatniej od pierwszej. Kod 0: ruch co najmniej
0,5; z --petla dodatkowo szew najwyżej 3 kroki (pętla bez widocznego skoku).
Wymaga numpy i ffmpeg; uruchamiaj pythonem środowiska depthflow.
"""
import subprocess
import sys

import numpy as np

PROG_RUCHU = 0.5
KROKI_SZWU = 3.0

args = [a for a in sys.argv[1:] if not a.startswith("--")]
petla = "--petla" in sys.argv
if len(args) != 1:
    sys.exit(__doc__)

surowe = subprocess.run(
    ["ffmpeg", "-nostdin", "-v", "error", "-i", args[0], "-vf", "scale=320:180,format=gray", "-f", "rawvideo", "-"],
    capture_output=True, check=True).stdout
klatki = np.frombuffer(surowe, np.uint8).reshape(-1, 180, 320).astype(float)
if len(klatki) < 2:
    sys.exit("film ma mniej niż 2 klatki")
ruch = max(abs(klatki[0] - k).mean() for k in klatki)
szew = abs(klatki[0] - klatki[-1]).mean()
krok = float(np.median([abs(klatki[i + 1] - klatki[i]).mean() for i in range(len(klatki) - 1)]))
print(f"klatki {len(klatki)} ruch {ruch:.2f} krok {krok:.2f} szew {szew:.2f}")
if ruch < PROG_RUCHU:
    print("nieruchomy")
    sys.exit(1)
if petla and szew > KROKI_SZWU * krok:
    print("szew-za-duzy")
    sys.exit(1)
print("ruch-ok")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `depthflow` · danaco-id-1128 · plik `scripts/kontrola-ruchu.py`
