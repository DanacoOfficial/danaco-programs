"""klik.py MUZYKA.wav ZNACZNIKI.txt WYJ.wav - nakłada krótkie kliknięcia (1 kHz, 20 ms) w podanych czasach (sekundy, jeden na linię lub pierwsza kolumna) do odsłuchowej kontroli wykrytych uderzeń."""
import sys, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1], always_2d=True)
t = [float(l.split()[0]) for l in open(sys.argv[2]) if l.strip()]
k = 0.5 * np.sin(2*np.pi*1000*np.arange(int(0.02*sr))/sr) * np.hanning(int(0.02*sr))
y = x.copy()
for s in t:
    i = int(s*sr)
    if i + len(k) < len(y): y[i:i+len(k)] += k[:, None]
sf.write(sys.argv[3], np.clip(y, -1, 1), sr)
print(f'{len(t)} kliknięć')
