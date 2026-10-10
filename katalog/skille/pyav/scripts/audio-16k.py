# skill: pyav
# danaco-id: danaco-id-1152
# program: pyav
# plik: scripts/audio-16k.py
# Dźwięk z dowolnego pliku (też z wideo) do mono 16 kHz, 16 bitów: WAV albo tablica numpy float32 gotowa dla modeli mowy.
# Resampler PyAV zastępuje wywołanie ffmpeg i nie tworzy plików pośrednich.
# Użycie: python-animacja audio-16k.py WEJSCIE WYJSCIE.wav
import sys
import wave

import av
import numpy as np


def wczytaj(sciezka, czestotliwosc=16000):
    with av.open(sciezka) as kontener:
        resampler = av.AudioResampler(format="s16", layout="mono", rate=czestotliwosc)
        kawalki = []
        for ramka in kontener.decode(audio=0):
            for przeliczona in resampler.resample(ramka):
                kawalki.append(przeliczona.to_ndarray())
        for przeliczona in resampler.resample(None):
            kawalki.append(przeliczona.to_ndarray())
    if not kawalki:
        raise SystemExit("plik nie ma dźwięku")
    return np.concatenate(kawalki, axis=1).flatten()


def main():
    probki = wczytaj(sys.argv[1])
    with wave.open(sys.argv[2], "wb") as plik:
        plik.setnchannels(1)
        plik.setsampwidth(2)
        plik.setframerate(16000)
        plik.writeframes(probki.tobytes())
    print(f"zapisano {sys.argv[2]}: {len(probki) / 16000:.2f} s, float32 dla modeli: probki.astype('float32') / 32768")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pyav` · danaco-id-1152 · plik `scripts/audio-16k.py`
