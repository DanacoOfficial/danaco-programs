# skill: python-wideo
# danaco-id: danaco-id-1164
# program: python-wideo
# plik: scripts/sceny.py
# Wykrywa cięcia scen (PySceneDetect) i wypisuje listę "numer początek koniec" w sekundach; opcjonalnie dzieli film
# na pliki scen z ponownym kodowaniem (dokładne granice, bez przesunięcia na klatkę kluczową).
# Uruchamianie przez python-wideo: python-wideo sceny.py FILM [--prog 27] [--adaptacyjny] [--podziel KATALOG]
import argparse
import subprocess
import sys
from pathlib import Path

from scenedetect import AdaptiveDetector, ContentDetector, detect


def main():
    parser = argparse.ArgumentParser(description="Wykrywanie scen i podział filmu")
    parser.add_argument("film")
    parser.add_argument("--prog", type=float, default=27.0, help="próg ContentDetector: niższy = czulszy")
    parser.add_argument("--adaptacyjny", action="store_true", help="AdaptiveDetector (lepszy przy płynnych przejściach)")
    parser.add_argument("--podziel", metavar="KATALOG", help="zapisz sceny jako pliki scena-NNN.mp4")
    argumenty = parser.parse_args()

    detektor = AdaptiveDetector() if argumenty.adaptacyjny else ContentDetector(threshold=argumenty.prog)
    sceny = detect(argumenty.film, detektor)
    if not sceny:
        print("brak wykrytych cięć: cały film to jedna scena")
        return 0
    for numer, (poczatek, koniec) in enumerate(sceny, 1):
        print(f"{numer} {poczatek.seconds:.3f} {koniec.seconds:.3f}")
    if argumenty.podziel:
        katalog = Path(argumenty.podziel)
        katalog.mkdir(parents=True, exist_ok=True)
        for numer, (poczatek, koniec) in enumerate(sceny, 1):
            wynik = katalog / f"scena-{numer:03d}.mp4"
            subprocess.run(
                ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", argumenty.film,
                 "-ss", f"{poczatek.seconds:.3f}", "-to", f"{koniec.seconds:.3f}",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(wynik)],
                check=True,
            )
        print(f"zapisano {len(sceny)} plików w {katalog}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-wideo` · danaco-id-1164 · plik `scripts/sceny.py`
