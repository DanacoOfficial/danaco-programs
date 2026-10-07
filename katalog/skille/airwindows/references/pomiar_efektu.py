"""pomiar_efektu.py PRZED.wav PO.wav [sinus] - co efekt zrobił: głośność, true peak, jasność widma, zniekształcenia (dla sinusa 1 kHz)."""
import sys, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly
def wczytaj(f):
    x, sr = sf.read(f, always_2d=True); return x, sr
def miary(x, sr):
    m = pyln.Meter(sr); mono = x.mean(1)
    S = np.abs(np.fft.rfft(mono * np.hanning(len(mono)))); fr = np.fft.rfftfreq(len(mono), 1/sr)
    centr = float((S*fr).sum()/S.sum())
    tp = 20*np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max()+1e-12)
    return m.integrated_loudness(x), tp, centr, S, fr
a, sr = wczytaj(sys.argv[1]); b, _ = wczytaj(sys.argv[2])
La, ta, ca, Sa, fr = miary(a, sr); Lb, tb, cb, Sb, _ = miary(b, sr)
print(f"głośność {La:.1f} -> {Lb:.1f} LUFS ({Lb-La:+.1f}), true peak {ta:.1f} -> {tb:.1f} dBTP, środek widma {ca:.0f} -> {cb:.0f} Hz")
if len(sys.argv) > 3:   # THD dla sinusa 1 kHz
    def thd(S):
        h = lambda f: S[(fr > f-20) & (fr < f+20)].max()
        return 100*np.sqrt(sum(h(1000*k)**2 for k in range(2, 11)))/h(1000)
    print(f"THD {thd(Sa):.3f}% -> {thd(Sb):.3f}%")
cf = lambda x: 20*np.log10(np.abs(x).max()/np.sqrt(np.mean(x**2)))
print(f"współczynnik szczytu (crest) {cf(a):.1f} -> {cf(b):.1f} dB")
