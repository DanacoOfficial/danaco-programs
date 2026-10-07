# Trzask: największy skok między sąsiednimi próbkami względem skoku w ustalonej części sygnału.
import sys, numpy as np, wave
for p in sys.argv[1:]:
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    d = np.abs(np.diff(x)); nz = np.nonzero(x)[0]; a, b = nz[0], nz[-1]
    srodek = d[a + 2000: b - 2000].max()
    brzeg = max(d[max(a - 2, 0): a + 300].max(), d[b - 300: b + 2].max())
    print(f"{p}: skok na brzegu / skok w środku = {brzeg / srodek:.1f}  (≤ 1,0 = brak trzasku)")
