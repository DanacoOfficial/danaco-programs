# skill: pyav
# danaco-id: danaco-id-1152
# program: pyav
# plik: scripts/info-pliku.py
# Informacje o pliku audio lub wideo przez PyAV bez wywołania ffprobe: kontener, czas, ścieżki z parametrami, liczba klatek.
# Uruchamiaj interpreterem ze środowiska z biblioteką av: python-animacja (numpy i PIL w komplecie) albo python-mowa.
# Użycie: python-animacja info-pliku.py PLIK
import sys

import av


def opisz_strumien(strumien):
    kontekst = strumien.codec_context
    if strumien.type == "video":
        return (f"wideo {kontekst.name} {strumien.width}x{strumien.height} {kontekst.pix_fmt} "
                f"{float(strumien.average_rate):.3f} kl./s klatek {strumien.frames}")
    if strumien.type == "audio":
        return f"dźwięk {kontekst.name} {strumien.rate} Hz kanałów {strumien.channels} układ {strumien.layout.name}"
    return f"{strumien.type} {kontekst.name}"


def main():
    with av.open(sys.argv[1]) as kontener:
        czas = kontener.duration / av.time_base if kontener.duration else 0.0
        print(f"kontener {kontener.format.name} czas {czas:.3f} s przepływność {kontener.bit_rate} b/s")
        for strumien in kontener.streams:
            print(f"#{strumien.index} {opisz_strumien(strumien)}")


if __name__ == "__main__":
    try:
        main()
    except av.error.FFmpegError as blad:
        print(f"nie udało się otworzyć pliku: {blad}", file=sys.stderr)
        sys.exit(1)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyav` · danaco-id-1152 · plik `scripts/info-pliku.py`
