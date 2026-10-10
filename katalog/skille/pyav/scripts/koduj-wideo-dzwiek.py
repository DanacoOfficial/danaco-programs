# skill: pyav
# danaco-id: danaco-id-1152
# program: pyav
# plik: scripts/koduj-wideo-dzwiek.py
# Zapisuje MP4 z wideo (klatki numpy, H.264) i dźwiękiem (sinus 440 Hz, AAC) przez PyAV, bez podprocesu ffmpeg.
# Wymiary parzyste dla yuv420p, rate strumienia audio równy częstotliwości ramki, kodery opróżniane na końcu.
# Użycie: python-animacja koduj-wideo-dzwiek.py WYNIK.mp4 [SEKUNDY=2]
import sys

import av
import numpy as np

KLATKI_NA_SEKUNDE, CZESTOTLIWOSC = 25, 48000


def main():
    sciezka = sys.argv[1]
    sekundy = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    with av.open(sciezka, "w") as wyjscie:
        wideo = wyjscie.add_stream("libx264", rate=KLATKI_NA_SEKUNDE, options={"crf": "22"})
        wideo.width, wideo.height, wideo.pix_fmt = 320, 180, "yuv420p"
        dzwiek = wyjscie.add_stream("aac", rate=CZESTOTLIWOSC)
        dzwiek.layout = "mono"
        for i in range(sekundy * KLATKI_NA_SEKUNDE):
            obraz = np.full((180, 320, 3), (i * 5) % 255, np.uint8)
            for pakiet in wideo.encode(av.VideoFrame.from_ndarray(obraz, format="rgb24")):
                wyjscie.mux(pakiet)
        czas = np.arange(CZESTOTLIWOSC * sekundy) / CZESTOTLIWOSC
        probki = (np.sin(2 * np.pi * 440 * czas) * 0.3 * 32767).astype(np.int16).reshape(1, -1)
        ramka = av.AudioFrame.from_ndarray(probki, format="s16", layout="mono")
        ramka.sample_rate = CZESTOTLIWOSC
        for pakiet in dzwiek.encode(ramka):
            wyjscie.mux(pakiet)
        for strumien in (wideo, dzwiek):
            for pakiet in strumien.encode():
                wyjscie.mux(pakiet)
    print(f"zapisano {sciezka}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyav` · danaco-id-1152 · plik `scripts/koduj-wideo-dzwiek.py`
