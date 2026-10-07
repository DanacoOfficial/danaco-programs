# Ocena maski z keyingu wobec maski prawdziwej + resztkowe przelanie zieleni.
# Użycie: python ocen_maske.py wynik_RGBA.png maska_prawdziwa.png
import sys, numpy as np
from PIL import Image
w = np.asarray(Image.open(sys.argv[1]).convert('RGBA'), np.float32) / 255
a = w[..., 3]; t = np.asarray(Image.open(sys.argv[2]).convert('L'), np.float32) / 255
kr = (t > 0.02) & (t < 0.98); wn = t >= 0.98; zew = t <= 0.02
r, g, b = w[..., 0], w[..., 1], w[..., 2]
sel = a > 0.2
spill = np.clip(g - np.maximum(r, b), 0, None)[sel & ~zew]
print(f'{sys.argv[1]}: MAE alfa całość {np.abs(a-t).mean():.4f} | krawędź {np.abs(a-t)[kr].mean():.4f} | '
      f'tło resztkowe (alfa>0.05 poza postacią) {100*(a[zew]>0.05).mean():.2f}% | dziury w postaci (alfa<0.95) {100*(a[wn]<0.95).mean():.2f}% | '
      f'przelanie zieleni śr. {spill.mean():.4f}')
