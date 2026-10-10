# skill: depthflow
# danaco-id: danaco-id-1128
# program: depthflow
# plik: scripts/ruch-paralaksy.py
"""ruch-paralaksy.py RUCH [SIŁA] input -i ZDJĘCIE -d MAPA [state ...] main -o WYNIK.mp4 [opcje main]

Polecenie depthflow 1.0.1 renderuje obraz nieruchomy, bo metoda update sceny jest pusta. Ten skrypt
podstawia własną scenę z ruchami kamery o regulowanej sile; resztę wiersza poleceń przekazuje bez zmian.

RUCH: poziomo | pionowo | okrag | orbita | dolly | najazd | odjazd      SIŁA: 0.1-1.0 (domyślnie 0.5)
Pełny cykl ruchu trwa tyle, ile -t, więc poziomo, pionowo, okrag, orbita i dolly zapętlają się bez szwu.
Uruchamianie: python środowiska depthflow, WINDOW_BACKEND=headless (robi to paralaksa.sh).
"""
import math
import os
import sys

from attrs import define
from depthflow.scene import DepthScene

RUCHY = ("poziomo", "pionowo", "okrag", "orbita", "dolly", "najazd", "odjazd")
RUCH = sys.argv[1] if len(sys.argv) > 1 else ""
try:
    SILA = float(sys.argv[2])
    ARGS = sys.argv[3:]
except (IndexError, ValueError):
    SILA = 0.5
    ARGS = sys.argv[2:]

if RUCH not in RUCHY:
    sys.exit(f"nieznany ruch '{RUCH}'; dozwolone: {', '.join(RUCHY)}\n\n{__doc__}")


@define
class Ruch(DepthScene):
    def update(self):
        s, c = SILA, self.cycle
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
        elif RUCH in ("najazd", "odjazd"):
            postep = math.atan(2.0 * self.tau) * (2.0 / math.pi)
            postep = postep if RUCH == "najazd" else 1.0 - postep
            st.height = s * postep
            st.zoom = 1.0 - 0.3 * s * postep


if __name__ == "__main__":
    os.environ.setdefault("WINDOW_BACKEND", "headless")
    Ruch().cli.meta(ARGS)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `depthflow` · danaco-id-1128 · plik `scripts/ruch-paralaksy.py`
