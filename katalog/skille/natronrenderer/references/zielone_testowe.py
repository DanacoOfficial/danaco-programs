# Syntetyczne zielone tło ze znaną maską: postać (elipsa + „włosy”), nierówne oświetlenie tła, przelanie zieleni.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = 960, 540; rng = np.random.default_rng(1)
m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
d.ellipse((330, 120, 630, 540), fill=255)
for i in range(60):   # cienkie „włosy”
    x = 330 + rng.integers(0, 300); d.line((x, 140, x + rng.integers(-60, 60), 60 + rng.integers(0, 50)), fill=255, width=1)
m = m.filter(ImageFilter.GaussianBlur(1.5))
a = np.asarray(m, np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W]
bg = np.stack([40 + 30 * xx / W, 150 + 50 * yy / H, 60 + 0 * xx], -1) + rng.normal(0, 3, (H, W, 3))
fg = np.stack([200 + 0 * xx, 150 + 0 * xx, 120 + 0 * xx], -1).astype(np.float32) + rng.normal(0, 6, (H, W, 3))
kraw = (a > 0.02) & (a < 0.98)
fg[..., 1] += 40 * kraw          # przelanie zieleni na krawędziach
img = fg * a[..., None] + bg * (1 - a[..., None])
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save('zielone.png')
Image.fromarray((a * 255).astype(np.uint8)).save('maska_prawdziwa.png')
print('piksele krawędzi:', int(kraw.sum()))
