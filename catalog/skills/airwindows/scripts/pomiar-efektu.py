# skill: airwindows
# danaco-id: danaco-id-0481
# program: airwindows
# plik: scripts/pomiar-efektu.py
"""Pokazuje, co efekt zrobił z dźwiękiem: głośność, true peak, jasność widma i crest.

Użycie: python-dzwiek pomiar-efektu.py PRZED.wav PO.wav [sinus]
Trzeci argument "sinus" dodaje pomiar zniekształceń harmonicznych (THD) dla sinusa 1 kHz.
Wymaga środowiska python-dzwiek (soundfile, pyloudnorm, scipy, numpy).
"""
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly


def wczytaj(sciezka):
    dane, czestotliwosc = sf.read(sciezka, always_2d=True)
    return dane, czestotliwosc


def miary(dane, czestotliwosc):
    miernik = pyln.Meter(czestotliwosc)
    mono = dane.mean(1)
    widmo = np.abs(np.fft.rfft(mono * np.hanning(len(mono))))
    czestotliwosci = np.fft.rfftfreq(len(mono), 1 / czestotliwosc)
    srodek_widma = float((widmo * czestotliwosci).sum() / widmo.sum())
    szczyt = np.abs(resample_poly(dane, 4, 1, axis=0)).max()
    true_peak = 20 * np.log10(szczyt + 1e-12)
    return miernik.integrated_loudness(dane), true_peak, srodek_widma, widmo, czestotliwosci


def crest(dane):
    return 20 * np.log10(np.abs(dane).max() / np.sqrt(np.mean(dane**2)))


def thd(widmo, czestotliwosci):
    def amplituda(f):
        return widmo[(czestotliwosci > f - 20) & (czestotliwosci < f + 20)].max()

    harmoniczne = sum(amplituda(1000 * k) ** 2 for k in range(2, 11))
    return 100 * np.sqrt(harmoniczne) / amplituda(1000)


przed, czestotliwosc = wczytaj(sys.argv[1])
po, _ = wczytaj(sys.argv[2])
glosnosc_przed, tp_przed, srodek_przed, widmo_przed, f = miary(przed, czestotliwosc)
glosnosc_po, tp_po, srodek_po, widmo_po, _ = miary(po, czestotliwosc)

print(
    f"głośność {glosnosc_przed:.1f} -> {glosnosc_po:.1f} LUFS ({glosnosc_po - glosnosc_przed:+.1f}), "
    f"true peak {tp_przed:.1f} -> {tp_po:.1f} dBTP, "
    f"środek widma {srodek_przed:.0f} -> {srodek_po:.0f} Hz"
)
if len(sys.argv) > 3:
    print(f"THD {thd(widmo_przed, f):.3f}% -> {thd(widmo_po, f):.3f}%")
print(f"współczynnik szczytu (crest) {crest(przed):.1f} -> {crest(po):.1f} dB")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `airwindows` · danaco-id-0481 · plik `scripts/pomiar-efektu.py`
