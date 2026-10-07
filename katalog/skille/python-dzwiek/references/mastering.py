"""mastering.py WE WY [cel_LUFS=-14] [sufit_dBTP=-1] - głośność do celu z limiterem i kontrolą true peak.
Łańcuch: HPF 30 Hz -> wzmocnienie wstępne -> Limiter (pedalboard/JUCE: sam podnosi poziom o -threshold,
wyjście dochodzi do ok. 0 dBFS) -> wzmocnienie końcowe ustawiające sufit -> pomiar; do 12 iteracji korekty."""
import sys, numpy as np, soundfile as sf, pyloudnorm as pyln
from pedalboard import Pedalboard, HighpassFilter, Gain, Limiter
from scipy.signal import resample_poly
we, wy = sys.argv[1], sys.argv[2]
cel = float(sys.argv[3]) if len(sys.argv) > 3 else -14.0
sufit = float(sys.argv[4]) if len(sys.argv) > 4 else -1.0
x, sr = sf.read(we, always_2d=True, dtype='float32'); x = x.T            # (kanały, próbki)
m = pyln.Meter(sr)
L = lambda a: m.integrated_loudness(a.T)
TP = lambda a: 20*np.log10(np.max(np.abs(resample_poly(a, 4, 1, axis=1))) + 1e-12)
x = HighpassFilter(30)(x, sr)
przed = L(x); g = cel - przed                                           # pierwsze przybliżenie
for i in range(12):
    y = Pedalboard([Gain(g), Limiter(threshold_db=0.0, release_ms=80)])(x, sr)
    y = Gain(min(0.0, sufit - 0.3 - TP(y)))(y, sr)                       # tylko ściszenie: sufit TP z zapasem 0,3 dB
    d = cel - L(y)
    if abs(d) < 0.2: break
    g += d
print(f"przed {przed:.1f} LUFS -> po {L(y):.1f} LUFS, TP {TP(y):.2f} dBTP, wzmocnienie {g:.1f} dB, iteracji {i+1}")
if TP(y) > sufit: sys.exit("BŁĄD: true peak ponad sufitem")
sf.write(wy, y.T, sr, subtype='PCM_24')
