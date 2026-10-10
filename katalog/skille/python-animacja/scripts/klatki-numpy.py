# skill: python-animacja
# danaco-id: danaco-id-1154
# program: python-animacja
# plik: scripts/klatki-numpy.py
# Wideo generowane klatka po klatce z tablic numpy i kodowane przez PyAV w procesie Pythona (bez podprocesu ffmpeg),
# potem odczyt klatek z powrotem do numpy. Szerokość i wysokość dla yuv420p muszą być parzyste, a koder trzeba opróżnić.
# Użycie: python-animacja klatki-numpy.py WYNIK.mp4 [LICZBA_KLATEK=50]
import sys

import av
import numpy as np

SZEROKOSC, WYSOKOSC, KLATKI_NA_SEKUNDE = 640, 360, 25


def zapisz(sciezka, liczba):
    with av.open(sciezka, mode="w") as wyjscie:
        strumien = wyjscie.add_stream("libx264", rate=KLATKI_NA_SEKUNDE, options={"crf": "20", "preset": "veryfast"})
        strumien.width, strumien.height, strumien.pix_fmt = SZEROKOSC, WYSOKOSC, "yuv420p"
        for i in range(liczba):
            obraz = np.zeros((WYSOKOSC, SZEROKOSC, 3), np.uint8)
            obraz[:, : (i * 13) % SZEROKOSC] = (30, 120, 220)
            for pakiet in strumien.encode(av.VideoFrame.from_ndarray(obraz, format="rgb24")):
                wyjscie.mux(pakiet)
        for pakiet in strumien.encode():
            wyjscie.mux(pakiet)


def odczytaj(sciezka):
    with av.open(sciezka) as wejscie:
        strumien = wejscie.streams.video[0]
        strumien.thread_type = "AUTO"
        klatki = [k.to_ndarray(format="rgb24") for k in wejscie.decode(strumien)]
        print(strumien.codec_context.name, strumien.width, strumien.height, strumien.average_rate,
              f"klatek odczytanych: {len(klatki)}", f"czas: {wejscie.duration / 1e6:.2f} s")


def main():
    sciezka = sys.argv[1]
    liczba = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    zapisz(sciezka, liczba)
    odczytaj(sciezka)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-animacja` · danaco-id-1154 · plik `scripts/klatki-numpy.py`
