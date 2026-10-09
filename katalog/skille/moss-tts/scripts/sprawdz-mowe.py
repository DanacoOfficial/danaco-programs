#!/usr/bin/env python3
"""Kontrola nagrań lektora: długość, szczyt, cisze i transkrypcja (faster-whisper, CPU, offline).

Uruchom Pythonem środowiska mowa:
  /danaco-nexus/danaco-programs/dzwiek/mowa/srodowisko/bin/python sprawdz-mowe.py plik1.wav [plik2.wav ...]
Wypisuje wiersz TSV na plik: nazwa, sekundy, szczyt dBFS, najdłuższa cisza [s], transkrypcja.
Uwaga: interpreter środowiska mowa zostawia w $TMPDIR pliki .ses i mat-debug-*.log — ustaw TMPDIR na katalog roboczy.
Porównaj transkrypcję z tekstem wejściowym — to najszybszy test zrozumiałości i "halucynacji" TTS.
"""
import sys
import numpy as np
from faster_whisper import WhisperModel, decode_audio

MODEL = "/danaco-nexus/danaco-programs/modele/mowa"  # CTranslate2, wielojęzyczny (pl)


def najdluzsza_cisza(x, sr, prog_db=-40.0, okno=0.02):
    n = max(1, int(sr * okno))
    ramki = len(x) // n
    if ramki == 0:
        return 0.0
    rms = np.sqrt(np.mean(x[: ramki * n].reshape(ramki, n) ** 2, axis=1) + 1e-12)
    cicho = 20 * np.log10(rms) < prog_db
    best = cur = 0
    for c in cicho:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    return best * okno


def main(pliki):
    model = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=8)
    print("plik\tsekundy\tszczyt_dBFS\tmax_cisza_s\ttranskrypcja")
    for p in pliki:
        sr = 16000
        x = decode_audio(p, sampling_rate=sr)  # mono float32, przez PyAV (dowolny format)
        szczyt = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
        seg, _ = model.transcribe(p, language="pl", beam_size=1, vad_filter=False)
        tekst = " ".join(s.text.strip() for s in seg)
        print(f"{p.rsplit('/',1)[-1]}\t{len(x)/sr:.2f}\t{szczyt:.1f}\t{najdluzsza_cisza(x, sr):.2f}\t{tekst}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
