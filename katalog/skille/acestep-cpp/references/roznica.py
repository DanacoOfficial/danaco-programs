"""roznica.py ORYGINAL.wav NOWY.wav [a-b ...] - poziom różnicy (dB względem oryginału) w odcinkach sekund.
Różnica ok. -30 dB i niżej = fragment praktycznie niezmieniony; powyżej -15 dB = przegenerowany."""
import sys, numpy as np, soundfile as sf
s, sr = sf.read(sys.argv[1]); x, _ = sf.read(sys.argv[2]); n = min(len(s), len(x)); d = x[:n] - s[:n]
for zak in sys.argv[3:] or ['0-4', '6-9', '11-14']:
    a, b = (float(v) for v in zak.split('-')); i, j = int(a * sr), int(b * sr)
    print(f"{zak} s: {20*np.log10(np.sqrt((d[i:j]**2).mean()) / np.sqrt((s[i:j]**2).mean())):.1f} dB")
