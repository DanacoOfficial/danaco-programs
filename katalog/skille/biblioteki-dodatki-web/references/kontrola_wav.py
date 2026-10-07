import sys, wave, numpy as np
for p in sys.argv[1:]:
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth(); b = w.readframes(n)
    if sw == 3:
        a = np.frombuffer(b, np.uint8).reshape(-1, 3).astype(np.int32)
        x = a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16); x[x >= 2**23] -= 2**24; x = x / 8388607
    else:
        x = np.frombuffer(b, np.int16) / 32767
    x = x.reshape(-1, ch)[:, 0]
    nz = np.nonzero(np.abs(x) > 1e-4)[0]
    print(f"{p}: obciete={(np.abs(x) >= 0.9999).sum()} max_skok={np.abs(np.diff(x)).max():.3f} "
          f"cisza_na_koncu={(n - nz[-1]) / w.getframerate() if len(nz) else 0:.2f}s")
