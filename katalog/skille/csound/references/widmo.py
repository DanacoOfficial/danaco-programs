# Energia aliasingu: część energii poza harmonicznymi częstotliwości podstawowej (w dB względem całości).
import sys, numpy as np, wave
def czytaj(p):
    w = wave.open(p); n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels(); bw = w.getsampwidth()
    x = np.frombuffer(w.readframes(n), dtype={2: np.int16, 4: np.int32}[bw]).astype(float)
    return x.reshape(-1, ch)[:, 0] / (2 ** (8 * bw - 1)), sr
f0 = float(sys.argv[1])
for p in sys.argv[2:]:
    x, sr = czytaj(p); x = x[sr // 10: sr // 10 + sr]            # 1 s ze środka
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / sr)
    harm = np.zeros_like(X, bool)
    for k in range(1, int(sr / 2 / f0) + 1):
        harm |= np.abs(f - k * f0) < 3
    print(f"{p}: energia poza harmonicznymi {10*np.log10(X[~harm].sum()/X.sum()):.1f} dB, szczyt {20*np.log10(np.abs(x).max()):.2f} dBFS")
