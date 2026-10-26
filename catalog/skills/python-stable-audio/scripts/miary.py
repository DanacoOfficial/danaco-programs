# skill: python-stable-audio
# danaco-id: danaco-id-0528
# program: python-stable-audio
# plik: scripts/miary.py
"""Miary techniczne wariantu muzyki lub efektu: długość, głośność, true peak, cisza na brzegach, widmo, tempo, szew pętli.

Użycie: python-dzwiek miary.py PLIK.wav [PLIK.wav ...]
Wiersze TSV: plik, dlugosc_s, lufs, true_peak_dbtp (nadpróbkowanie 4x), obciete (|x| >= 0,999), cisza_poczatku_s,
cisza_konca_s (poniżej -50 dBFS w oknach 50 ms), krawedz_hz (95% energii), gory_proc (powyżej 4 kHz),
mowa_proc (250 Hz-4 kHz, pasmo, w którym siedzi głos), tempo_bpm (librosa, 0 gdy brak wykrytego pulsu),
szew_skok (skok próbki na styku koniec-początek podzielony przez medianę skoku sąsiednich próbek; 1 = niewidoczny),
szew_poziom_db (różnica RMS 100 ms przed końcem i 100 ms po początku), korelacja_lr, dc.
Wyniki są zaokrąglone; krótsze niż 0,4 s pliki mają lufs równe -99 (miernik wymaga 0,4 s)."""
import sys
import warnings

import librosa
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly, welch

PROG_CISZY_DB = -50.0
OKNO_S = 0.05


def cisza_brzegow(mono, sr):
    okno = int(OKNO_S * sr)
    liczba = len(mono) // okno
    if liczba == 0:
        return 0.0, 0.0
    rms = np.sqrt((mono[: liczba * okno].reshape(liczba, okno) ** 2).mean(axis=1))
    glosne = np.where(20 * np.log10(np.maximum(rms, 1e-9)) > PROG_CISZY_DB)[0]
    if not len(glosne):
        return liczba * OKNO_S, liczba * OKNO_S
    return glosne[0] * OKNO_S, (liczba - 1 - glosne[-1]) * OKNO_S


def szew(x, sr):
    """Skok na styku koniec-początek względem typowego skoku oraz różnica poziomu RMS po obu stronach styku."""
    skok = np.abs(x[-1] - x[0]).max()
    typowy = np.median(np.abs(np.diff(x, axis=0))) + 1e-9
    n = min(int(0.1 * sr), len(x) // 2)
    koniec = np.sqrt((x[-n:] ** 2).mean()) + 1e-9
    poczatek = np.sqrt((x[:n] ** 2).mean()) + 1e-9
    return float(skok / typowy), float(20 * np.log10(poczatek / koniec))


def tempo(mono, sr):
    if len(mono) < sr:
        return 0.0
    krok = 512
    obwiednia = librosa.onset.onset_strength(y=mono.astype(np.float32), sr=sr, hop_length=krok)
    if obwiednia.max() <= 0:
        return 0.0
    bpm = librosa.feature.tempo(onset_envelope=obwiednia, sr=sr, hop_length=krok, start_bpm=100)
    return float(bpm[0])


def miary(sciezka):
    x, sr = sf.read(sciezka, always_2d=True)
    mono = x.mean(axis=1)
    f, p = welch(mono, fs=sr, nperseg=min(8192, len(mono)))
    suma = p.sum() + 1e-20
    krawedz = f[min(np.searchsorted(np.cumsum(p) / suma, 0.95), len(f) - 1)]
    gory = p[f >= 4000].sum() / suma
    mowa = p[(f >= 250) & (f < 4000)].sum() / suma
    cisza_p, cisza_k = cisza_brzegow(mono, sr)
    lufs = pyln.Meter(sr).integrated_loudness(x) if len(x) >= int(0.4 * sr) else -99.0
    tp = 20 * np.log10(np.max(np.abs(resample_poly(x, 4, 1, axis=0))) + 1e-12)
    obciete = int((np.abs(x) >= 0.999).sum())
    skok, poziom = szew(x, sr)
    korelacja = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]) if x.shape[1] > 1 else 1.0
    return [sciezka, f"{len(x) / sr:.2f}", f"{lufs:.1f}", f"{tp:.2f}", str(obciete), f"{cisza_p:.2f}", f"{cisza_k:.2f}",
            f"{krawedz:.0f}", f"{100 * gory:.1f}", f"{100 * mowa:.1f}", f"{tempo(mono, sr):.0f}", f"{skok:.1f}",
            f"{poziom:.1f}", f"{korelacja:.2f}", f"{x.mean():.4f}"]


def main():
    if len(sys.argv) < 2:
        sys.exit("Użycie: miary.py PLIK.wav [PLIK.wav ...]")
    warnings.filterwarnings("ignore")
    print("plik\tdlugosc_s\tlufs\ttrue_peak\tobciete\tcisza_poczatku_s\tcisza_konca_s\tkrawedz_hz\tgory_proc\t"
          "mowa_proc\ttempo_bpm\tszew_skok\tszew_poziom_db\tkorelacja_lr\tdc")
    for sciezka in sys.argv[1:]:
        print("\t".join(miary(sciezka)))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-stable-audio` · danaco-id-0528 · plik `scripts/miary.py`
