"""ruch_paralaksa.py RUCH [SIŁA] input -i ZDJĘCIE -d MAPA main -o WYNIK.mp4 [opcje main]

Polecenie `depthflow` w wersji 1.0.1 renderuje obraz NIERUCHOMY (pusta metoda update sceny) - ruch kamery
trzeba zaprogramować. Ten skrypt dodaje ruchy na wzór examples/presets.py z regulowaną siłą.

RUCH: poziomo | pionowo | okrag | orbita | dolly | najazd | odjazd      SIŁA: 0.1-1.0 (domyślnie 0.5)
Uruchamianie (nakładka depthflow ustawia też WINDOW_BACKEND i ffmpeg w PATH):
  WINDOW_BACKEND=headless /danaco-nexus/danaco-programs/wideo/depthflow/srodowisko/bin/python ruch_paralaksa.py okrag 0.4 \
      input -i foto.jpg -d foto-glebia.png main -o ruch.mp4 -w 1920 -h 1080 -t 6 -f 30
Pełny cykl ruchu trwa tyle, ile -t (pętla bez szwu dla poziomo/pionowo/okrag/orbita/dolly).
"""
import math
import os
import sys

from attrs import define
from depthflow.scene import DepthScene

RUCH = sys.argv[1] if len(sys.argv) > 1 else ""
try:
    SILA = float(sys.argv[2]); ARGS = sys.argv[3:]
except (IndexError, ValueError):
    SILA = 0.5; ARGS = sys.argv[2:]


@define
class Ruch(DepthScene):
    def update(self):
        s, c = SILA, self.cycle          # cycle: 0..2π w czasie całego filmu
        st = self.state
        if RUCH in ("poziomo", "pionowo", "okrag"):
            st.isometric, st.steady = 0.6, 0.3
            x = s * math.sin(c + math.pi / 2) if RUCH == "okrag" else (s * math.sin(c) if RUCH == "poziomo" else 0.0)
            y = s * math.sin(c) if RUCH in ("okrag", "pionowo") else 0.0
            st.offset = (x, y)
        elif RUCH == "orbita":
            st.steady, st.focus, st.zoom = 0.3, 0.3, 0.98
            st.isometric = 0.5 * math.cos(c) + 0.75
            st.offset = (s * math.sin(c), 0.0)
        elif RUCH == "dolly":
            st.height, st.steady, st.focus, st.zoom = 0.3, 0.35, 0.35, 0.95
            st.isometric = s * (1.0 - math.cos(c))
        elif RUCH == "najazd":
            st.height = s * math.atan(2.0 * self.tau) * (2.0 / math.pi)
        elif RUCH == "odjazd":
            st.height = s * (1.0 - math.atan(2.0 * self.tau) * (2.0 / math.pi))
        else:
            sys.exit(__doc__)


if __name__ == "__main__":
    os.environ.setdefault("WINDOW_BACKEND", "headless")
    Ruch().cli.meta(ARGS)
